"""数据导入脚本：台账 CSV 去重导入 + 硕博 XLSX 补充数据导入。

用法:
    python import_data.py --csv 专家智库资源台账.csv --xlsx 硕博联合培养候选名单2026.xlsx

特点：
- 用 pandas 读取，避免 openpyxl 编码问题
- 台账按姓名+单位去重
- 硕博 Sheet3（科研项目校内导师数据）作为主补充源
- Sheet1 补充合作意愿和 TrainingInfo
- Sheet2 补充推荐理由和进展（作为沟通记录）
- 所有导入标记 data_source 来源
"""

from __future__ import annotations

import argparse
import datetime
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "prototypes" / "backend"))

from database import SessionLocal, init_db
from models import (
    Expert, CommunicationRecord, ProjectOutcome, TrainingInfo,
    ExpertStatus,
)


# -------------------------------------------------------
# CSV 导入（台账）
# -------------------------------------------------------

CSV_FIELD_MAP = {
    "姓名": "name",
    "学校/公司": "organization",
    "职级/职务": "title",
    "学院/部门": "department",
    "行业（可多个）": "industry",
    "社会兼职": "social_positions",
    "人才称号与荣誉": "honors",
    "研究领域/所属行业": "research_domain",
    "研究方向/重点方向": "research_direction",
    "语料供给/语料需求": "data_supply_demand",
    "是否有意愿参与标注项目": "annotation_willingness",
    "是否有意愿提供驻场": "onsite_willingness",
    "其他风险点": "risk_notes",
}


def _int_safe(v) -> int | None:
    try:
        return int(float(v))
    except (ValueError, TypeError):
        return None


def _import_csv(path: Path, db):
    stats = {"read": 0, "imported": 0, "skipped_empty_name": 0, "duplicates_skipped": 0}
    seen_keys: set[tuple[str, str]] = set()

    for enc in ("utf-8-sig", "gb18030", "utf-8"):
        try:
            df = pd.read_csv(path, encoding=enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise RuntimeError(f"无法读取 CSV: {path}")

    for _, row in df.iterrows():
        stats["read"] += 1
        name = str(row.get("姓名", "")).strip() if pd.notna(row.get("姓名")) else ""
        org = str(row.get("学校/公司", "")).strip() if pd.notna(row.get("学校/公司")) else ""
        if not name or name == "nan":
            stats["skipped_empty_name"] += 1
            continue

        key = (name, org)
        if key in seen_keys:
            stats["duplicates_skipped"] += 1
            continue
        seen_keys.add(key)

        expert_data: dict = {"data_source": f"台账导入: {path.name}", "status": ExpertStatus.active}

        for csv_col, model_attr in CSV_FIELD_MAP.items():
            if csv_col in df.columns:
                raw = row[csv_col]
                if pd.notna(raw):
                    val = str(raw).strip()
                    expert_data[model_attr] = val if val and val != "nan" else None

        expert_data["teacher_count"] = _int_safe(row.get("现有人力：老师人数"))
        expert_data["student_count"] = _int_safe(row.get("现有人力：学生人数"))

        expert = Expert(**expert_data)
        db.add(expert)
        stats["imported"] += 1

    db.commit()
    return stats


# -------------------------------------------------------
# XLSX 导入（硕博）
# -------------------------------------------------------

def _import_xlsx(path: Path, db):
    stats = {"sheet3_upsert": 0, "sheet1_training": 0, "sheet2_comms": 0}
    xlsx = pd.ExcelFile(path)
    sheet_names = list(xlsx.sheet_names)
    print(f"  XLSX sheets: {sheet_names}")

    # 需要知道名字列名来匹配
    csv_org_map: dict[str, str] = {}  # name -> org，只看CSV专家的单位
    for exp in db.query(Expert).filter(Expert.data_source.like("%台账%")).all():
        if exp.name:
            csv_org_map[exp.name] = exp.organization or ""

    # ---- Sheet3: 科研项目校内导师数据（主补充源，356行52列） ----
    s3_name = [s for s in sheet_names if "导师" in s or (len(s) > 4 and "科研" in s)]
    s3_name = s3_name[0] if s3_name else None
    if s3_name is None:
        for s in sheet_names:
            df_tmp = pd.read_excel(xlsx, sheet_name=s)
            if len(df_tmp) > 100 and any("高校导师姓名" in str(c) for c in df_tmp.columns):
                s3_name = s
                break

    if s3_name:
        df3 = pd.read_excel(xlsx, sheet_name=s3_name)
        print(f"  Sheet3 '{s3_name}': {len(df3)} rows, cols={list(df3.columns)[:8]}...")

        name_col = next((c for c in df3.columns if "导师姓名" in str(c)), df3.columns[0])
        org_col = next((c for c in df3.columns if "所属高校" in str(c)), df3.columns[1])
        print(f"    name_col={name_col}, org_col={org_col}")

        for _, row in df3.iterrows():
            name = str(row[name_col]).strip() if pd.notna(row[name_col]) else ""
            org = str(row[org_col]).strip() if pd.notna(row[org_col]) else ""
            if not name or name == "nan":
                continue

            # 优先按姓名找已有专家（台账导入的），其次按姓名+单位
            existing = db.query(Expert).filter(Expert.name == name).first()
            if existing:
                _fill_expert_from_sheet3(existing, row)
                stats["sheet3_upsert"] += 1
            else:
                expert = _new_expert_from_sheet3(row)
                db.add(expert)
                stats["sheet3_upsert"] += 1

        db.commit()

    # ---- Sheet1: 硕博沟通更新（候选），38行15列 ----
    s1_names = [s for s in sheet_names if "候选" in s or "沟通更新" in s]
    s1_name = s1_names[0] if s1_names else None

    if s1_name:
        df1 = pd.read_excel(xlsx, sheet_name=s1_name)
        print(f"  Sheet1 '{s1_name}': {len(df1)} rows")

        name_col = next((c for c in df1.columns if "姓名" in str(c)), None)
        if name_col:
            for _, row in df1.iterrows():
                name = str(row[name_col]).strip() if pd.notna(row[name_col]) else ""
                if not name or name == "nan":
                    continue

                experts = db.query(Expert).filter(Expert.name == name).all()
                for expert in experts:
                    _fill_expert_from_sheet1(expert, row)
                    ti = TrainingInfo(
                        expert_id=expert.id,
                        candidate_name=name,
                        school=str(row.get("学校/公司", "")) if pd.notna(row.get("学校/公司")) else None,
                        research_topic=_safe_str(row, "拟合作课题方向"),
                        communication_status=_safe_str(row, "合作意愿"),
                        cooperation_willingness=_safe_str(row, "合作意愿"),
                        recommendation_reason=_safe_str(row, "推荐理由"),
                        blocker_issues=_safe_str(row, "卡点问题"),
                        internship_days=_int_safe(row.get("实习天数")),
                        paper_published=_safe_str(row, "论文发表"),
                        eco_support=_safe_str(row, "生态支持"),
                        shanghai_member=_safe_str(row, "学校是否上海卓越工程师培养联合体成员"),
                        data_source="硕博候选名单-Sheet1",
                    )
                    db.add(ti)
                    stats["sheet1_training"] += 1
            db.commit()

    # ---- Sheet2: 初选信息，49行25列 ----
    s2_names = [s for s in sheet_names if "初选" in s]
    s2_name = s2_names[0] if s2_names else None

    if s2_name:
        df2 = pd.read_excel(xlsx, sheet_name=s2_name)
        print(f"  Sheet2 '{s2_name}': {len(df2)} rows")
        name_col = next((c for c in df2.columns if "导师姓名" in str(c)), None)
        if name_col:
            for _, row in df2.iterrows():
                name = str(row[name_col]).strip() if pd.notna(row[name_col]) else ""
                if not name or name == "nan":
                    continue

                experts = db.query(Expert).filter(Expert.name == name).all()
                for expert in experts:
                    _fill_expert_from_sheet2(expert, row)
                    reason = _safe_str(row, "推荐理由")
                    progress = _safe_str(row, "进展")
                    if reason or progress:
                        rec = CommunicationRecord(
                            expert_id=expert.id,
                            record_type="survey",
                            occurred_at=datetime.date.today(),
                            summary=f"初选: 推荐理由={reason or ''}, 进展={progress or ''}",
                            related_project="硕博候选名单-Sheet2",
                        )
                        db.add(rec)
                    stats["sheet2_comms"] += 1
            db.commit()

    xlsx.close()
    return stats


def _safe_str(row, col_name) -> str | None:
    """安全提取字符串，None 返回 None。"""
    raw = row.get(col_name)
    if pd.isna(raw):
        return None
    val = str(raw).strip()
    return val if val and val != "nan" else None


def _fill_expert_from_sheet3(expert: Expert, row):
    """用 Sheet3 的52列数据补全 Expert 缺失字段。"""
    _set_if_empty(expert, "gender", _safe_str(row, "性别"))
    _set_if_empty(expert, "political_status", _safe_str(row, "政治面貌"))
    _set_if_empty(expert, "highest_education", _safe_str(row, "最高学历"))
    _set_if_empty(expert, "highest_degree", _safe_str(row, "最高学位"))
    _set_if_empty(expert, "discipline", _safe_str(row, "所属学科专业名称"))
    _set_if_empty(expert, "student_degree_level", _safe_str(row, "指导学生最高学位层次"))
    _set_if_empty(expert, "industry_title", _safe_str(row, "其他行业技术职称"))
    _set_if_empty(expert, "academic_duties", _safe_str(row, "国内外学术兼职"))
    _set_if_empty(expert, "is_retired", _safe_str(row, "是否为离退休人员"))
    _set_if_empty(expert, "contact_phone", _safe_str(row, "联系电话"))
    _set_if_empty(expert, "contact_email", _safe_str(row, "邮件"))
    _set_if_empty(expert, "employee_id", _safe_str(row, "高校导师工号"))
    _set_if_empty(expert, "nationality", _safe_str(row, "国籍"))
    _set_if_empty(expert, "ethnicity", _safe_str(row, "民族"))
    _set_if_empty(expert, "research_domain", _safe_str(row, "行业/产业领域"))
    _set_if_empty(expert, "title", _safe_str(row, "职称"))
    _set_if_empty(expert, "department", _safe_str(row, "所属学院"))
    _set_if_empty(expert, "honors", _safe_str(row, "入选人才项目名称"))

    intro = _safe_str(row, "其他简介（研究方向、科研成果、项目成果等）") or _safe_str(row, "研究领域及代表性成果")
    if intro and not expert.other_intro:
        expert.other_intro = intro

    # 标记来源
    if "Sheet3" not in (expert.data_source or ""):
        expert.data_source = (expert.data_source or "") + ", 硕博Sheet3"


def _fill_expert_from_sheet1(expert: Expert, row):
    """用 Sheet1 补充研究领域和行业。"""
    _set_if_empty(expert, "research_domain", _safe_str(row, "研究领域/所属行业"))
    _set_if_empty(expert, "industry", _safe_str(row, "行业"))
    _set_if_empty(expert, "title", _safe_str(row, "职级/职务"))
    _set_if_empty(expert, "department", _safe_str(row, "学院/部门"))
    if "Sheet1" not in (expert.data_source or ""):
        expert.data_source = (expert.data_source or "") + ", 硕博Sheet1"


def _fill_expert_from_sheet2(expert: Expert, row):
    """用 Sheet2 补充职称、学位、学科等。"""
    _set_if_empty(expert, "title", _safe_str(row, "职称"))
    _set_if_empty(expert, "department", _safe_str(row, "所属学院"))
    _set_if_empty(expert, "gender", _safe_str(row, "性别"))
    _set_if_empty(expert, "highest_education", _safe_str(row, "最高学历"))
    _set_if_empty(expert, "highest_degree", _safe_str(row, "最高学位"))
    _set_if_empty(expert, "discipline", _safe_str(row, "所属学科专业名称"))
    _set_if_empty(expert, "student_degree_level", _safe_str(row, "指导学生最高学位层次"))
    _set_if_empty(expert, "industry_title", _safe_str(row, "其他行业技术职称"))
    _set_if_empty(expert, "academic_duties", _safe_str(row, "国内外学术兼职"))
    _set_if_empty(expert, "is_retired", _safe_str(row, "是否为离退休人员"))
    _set_if_empty(expert, "political_status", _safe_str(row, "政治面貌"))
    _set_if_empty(expert, "honors", _safe_str(row, "入选人才项目名称"))
    if "Sheet2" not in (expert.data_source or ""):
        expert.data_source = (expert.data_source or "") + ", 硕博Sheet2"


def _new_expert_from_sheet3(row) -> Expert:
    """从 Sheet3 一行构建全新 Expert（台账中没有的）。"""
    def _d(val):
        try:
            parts = str(val).strip().split("-")
            if len(parts) == 3:
                return datetime.date(int(parts[0]), int(parts[1]), int(parts[2]))
        except Exception:
            pass
        return None

    return Expert(
        name=_safe_str(row, "高校导师姓名") or "",
        organization=_safe_str(row, "所属高校") or _safe_str(row, "企业名称"),
        department=_safe_str(row, "所属学院"),
        title=_safe_str(row, "职称"),
        gender=_safe_str(row, "性别"),
        birth_date=_d(row.get("出生日期")) if pd.notna(row.get("出生日期")) else None,
        political_status=_safe_str(row, "政治面貌"),
        highest_education=_safe_str(row, "最高学历"),
        highest_degree=_safe_str(row, "最高学位"),
        discipline=_safe_str(row, "所属学科专业名称"),
        student_degree_level=_safe_str(row, "指导学生最高学位层次"),
        industry_title=_safe_str(row, "其他行业技术职称"),
        academic_duties=_safe_str(row, "国内外学术兼职"),
        is_retired=_safe_str(row, "是否为离退休人员"),
        other_intro=_safe_str(row, "其他简介（研究方向、科研成果、项目成果等）") or _safe_str(row, "研究领域及代表性成果"),
        contact_phone=_safe_str(row, "联系电话"),
        contact_email=_safe_str(row, "邮件"),
        employee_id=_safe_str(row, "高校导师工号"),
        nationality=_safe_str(row, "国籍"),
        ethnicity=_safe_str(row, "民族"),
        honors=_safe_str(row, "入选人才项目名称"),
        research_domain=_safe_str(row, "行业/产业领域"),
        industry=_safe_str(row, "行业/产业领域"),
        data_source="硕博候选名单-Sheet3",
        status=ExpertStatus.active,
    )


def _set_if_empty(expert: Expert, attr: str, val):
    """只在字段为空时设置。"""
    if val and not getattr(expert, attr):
        setattr(expert, attr, val)


# -------------------------------------------------------
# 主流程
# -------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="导入台账和硕博数据到专家库")
    parser.add_argument("--csv", type=Path, help="专家智库资源台账 CSV 路径")
    parser.add_argument("--xlsx", type=Path, help="硕博联合培养候选名单 XLSX 路径")
    args = parser.parse_args()

    init_db()
    db = SessionLocal()

    try:
        # Step 1: 导入台账 CSV
        if args.csv and args.csv.exists():
            csv_stats = _import_csv(args.csv, db)
            print(f"[台账CSV] 读取 {csv_stats['read']} 行, 导入 {csv_stats['imported']} 条, "
                  f"跳过空名 {csv_stats['skipped_empty_name']}, 去重跳过 {csv_stats['duplicates_skipped']}")
        else:
            print("[台账CSV] 未提供或文件不存在，跳过")

        # Step 2: 导入硕博 XLSX
        if args.xlsx and args.xlsx.exists():
            xlsx_stats = _import_xlsx(args.xlsx, db)
            print(f"[硕博XLSX] Sheet3补充/新增 {xlsx_stats['sheet3_upsert']} 条, "
                  f"Sheet1培养信息 {xlsx_stats['sheet1_training']} 条, "
                  f"Sheet2沟通记录 {xlsx_stats['sheet2_comms']} 条")
        else:
            print("[硕博XLSX] 未提供或文件不存在，跳过")

        total = db.query(Expert).count()
        tag_count = db.query(TrainingInfo).count()
        comm_count = db.query(CommunicationRecord).count()
        print(f"\n数据库统计: 专家 {total} 条, 培养信息 {tag_count} 条, 沟通记录 {comm_count} 条")

    finally:
        db.close()


if __name__ == "__main__":
    main()

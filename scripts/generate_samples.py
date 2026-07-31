"""生成脱敏样例数据，用于开发和测试。

从已导入的数据库中抽取指定数量的专家记录，生成脱敏 JSON 样例文件。
不输出真实姓名、手机、邮箱等敏感信息。
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "prototypes" / "backend"))

from database import SessionLocal, init_db
from models import Expert, CommunicationRecord, ProjectOutcome, TrainingInfo


# 脱敏替换词库
FAKE_SURNAMES = ["张", "李", "王", "刘", "陈", "杨", "赵", "黄", "周", "吴",
                 "林", "何", "郭", "马", "罗", "梁", "宋", "郑", "谢", "韩"]
FAKE_ORGS = [
    "XX大学", "YY工业大学", "ZZ科技大学", "AA理工大学", "BB师范大学",
    "CC信息工程大学", "DD海洋大学", "EE交通大学", "FF航空航天大学", "GG电子科技大学",
]
FAKE_DEPTS = ["计算机学院", "电子信息学院", "自动化学院", "机械工程学院",
              "人工智能研究院", "网络空间安全学院", "软件学院", "大数据研究院"]
FAKE_TITLES = ["教授", "副教授", "研究员", "副研究员", "高级工程师", "教授级高工",
               "博导", "硕导", "系主任", "学科带头人"]
FAKE_DOMAINS = ["人工智能", "大数据", "云计算", "物联网", "区块链",
                "5G通信", "网络安全", "计算机视觉", "自然语言处理", "机器人"]


def mask_name(seed: int) -> str:
    rng = random.Random(seed)
    return rng.choice(FAKE_SURNAMES) + ("教授" if rng.random() > 0.3 else "博士")


def mask_org(seed: int) -> str:
    rng = random.Random(seed)
    return rng.choice(FAKE_ORGS)


def mask_domain(seed: int) -> str:
    rng = random.Random(seed)
    return rng.choice(FAKE_DOMAINS)


def generate_samples(count: int = 20, output_dir: Path | None = None) -> Path:
    """从数据库抽取并脱敏，输出 JSON 样例文件。"""
    if output_dir is None:
        output_dir = Path(__file__).resolve().parent.parent / "data" / "samples"
    output_dir.mkdir(parents=True, exist_ok=True)

    init_db()
    db = SessionLocal()

    try:
        experts = db.query(Expert).limit(count * 2).all()
        if not experts:
            print("[samples] 数据库为空，跳过脱敏生成")
            return output_dir / "sample_experts.json"

        # 随机抽取
        rng = random.Random(42)
        chosen = rng.sample(experts, min(count, len(experts)))

        records = []
        for idx, exp in enumerate(chosen):
            # 用确定性种子保证同一专家的脱敏名稳定
            seed = hash(exp.name) % 2**31 if exp.name else idx

            rec = {
                "id": idx + 1,
                "name": mask_name(seed),
                "organization": mask_org(seed),
                "department": FAKE_DEPTS[idx % len(FAKE_DEPTS)] if exp.department else None,
                "title": FAKE_TITLES[idx % len(FAKE_TITLES)] if exp.title else None,
                "industry": mask_domain(seed + 1),
                "social_positions": f"XXX学会第{seed % 10}届理事" if exp.social_positions else None,
                "honors": "国家杰出青年基金获得者（脱敏示例）" if exp.honors else None,
                "research_domain": mask_domain(seed + 2),
                "research_direction": None,  # 方向过于具体需完全脱敏
                "expertise_summary": f"研究方向为{mask_domain(seed + 2)}，在{mask_domain(seed + 3)}领域有丰富经验",
                "cooperation_points": None,  # 合作点与具体专家绑定，样例需替换
                "gender": "男" if idx % 2 == 0 else "女",
                "birth_date": None,  # 出生日期属于个人信息
                "political_status": None,
                "highest_degree": "博士" if idx % 3 != 0 else "硕士",
                "discipline": f"计算机科学与技术（{mask_domain(seed + 1)}方向）",
                "student_degree_level": "博士" if idx % 3 == 0 else "硕士",
                "other_intro": f"长期从事{mask_domain(seed + 2)}研究，发表高水平论文多篇",
                "data_source": exp.data_source,
                "status": exp.status.value if exp.status else "active",
                "tag_examples": [
                    {"name": mask_domain(seed + idx), "category": "domain"},
                    {"name": "硕博联培", "category": "cooperation"},
                ],
                "comm_record_count": len(exp.communications) if exp.communications else 0,
                "outcome_count": len(exp.outcomes) if exp.outcomes else 0,
                "training_info_count": len(exp.training_infos) if exp.training_infos else 0,
            }
            records.append(rec)

        # 写入 JSON
        out_path = output_dir / "sample_experts.json"
        out_path.write_text(
            json.dumps({"count": len(records), "experts": records}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"[samples] 已生成 {len(records)} 条脱敏样例 → {out_path}")
        return out_path

    finally:
        db.close()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="生成脱敏样例数据")
    parser.add_argument("--count", type=int, default=20, help="样例数量")
    args = parser.parse_args()
    generate_samples(args.count)

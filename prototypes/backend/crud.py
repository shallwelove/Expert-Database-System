"""数据库 CRUD 操作封装。"""

from __future__ import annotations

import datetime
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import or_

from models import (
    Expert, Tag, CommunicationRecord, ProjectOutcome,
    TrainingInfo, AuditLog, ExpertStatus, TagCategory, TagSource,
)
from schemas import (
    ExpertCreate, ExpertUpdate, TagCreate,
    CommunicationCreate, OutcomeCreate, TrainingInfoCreate,
)


# -------------------------------------------------------
# 专家 CRUD
# -------------------------------------------------------

def create_expert(db: Session, data: ExpertCreate) -> Expert:
    expert = Expert(**data.model_dump())
    db.add(expert)
    db.commit()
    db.refresh(expert)
    _log(db, "create", "expert", expert.id)
    return expert


def get_expert(db: Session, expert_id: int) -> Optional[Expert]:
    return db.query(Expert).filter(Expert.id == expert_id).first()


def list_experts(
    db: Session,
    keyword: Optional[str] = None,
    organization: Optional[str] = None,
    industry: Optional[list[str]] = None,
    research_domain: Optional[str] = None,
    status: Optional[ExpertStatus] = None,
    tag_ids: Optional[list[int]] = None,
    offset: int = 0,
    limit: int = 50,
) -> list[Expert]:
    q = db.query(Expert)
    if keyword:
        pattern = f"%{keyword}%"
        q = q.filter(or_(
            Expert.name.ilike(pattern),
            Expert.organization.ilike(pattern),
            Expert.research_domain.ilike(pattern),
            Expert.research_direction.ilike(pattern),
            Expert.expertise_summary.ilike(pattern),
            Expert.cooperation_points.ilike(pattern),
        ))
    if organization:
        q = q.filter(Expert.organization.ilike(f"%{organization}%"))
    if industry:
        for ind in industry:
            q = q.filter(Expert.industry.ilike(f"%{ind}%"))
    if research_domain:
        q = q.filter(Expert.research_domain.ilike(f"%{research_domain}%"))
    if status:
        q = q.filter(Expert.status == status)
    if tag_ids:
        q = q.filter(Expert.tags.any(Tag.id.in_(tag_ids)))
    return q.order_by(Expert.updated_at.desc()).offset(offset).limit(limit).all()


def update_expert(db: Session, expert_id: int, data: ExpertUpdate) -> Optional[Expert]:
    expert = get_expert(db, expert_id)
    if not expert:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(expert, key, value)
    expert.updated_at = datetime.datetime.utcnow()
    db.commit()
    db.refresh(expert)
    _log(db, "update", "expert", expert.id)
    return expert


def delete_expert(db: Session, expert_id: int) -> bool:
    expert = get_expert(db, expert_id)
    if not expert:
        return False
    db.delete(expert)
    db.commit()
    _log(db, "delete", "expert", expert_id)
    return True


# -------------------------------------------------------
# 标签 CRUD
# -------------------------------------------------------

def create_tag(db: Session, data: TagCreate) -> Tag:
    tag = Tag(**data.model_dump())
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


def update_tag(db: Session, tag_id: int, data: TagCreate) -> Optional[Tag]:
    tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if not tag:
        return None
    for key, value in data.model_dump().items():
        setattr(tag, key, value)
    db.commit()
    db.refresh(tag)
    return tag


def delete_tag(db: Session, tag_id: int) -> bool:
    tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if not tag:
        return False
    db.delete(tag)
    db.commit()
    return True


def list_tags(db: Session, category: Optional[TagCategory] = None) -> list[Tag]:
    q = db.query(Tag)
    if category:
        q = q.filter(Tag.category == category)
    return q.order_by(Tag.name).all()


def assign_tags(db: Session, expert_id: int, tag_ids: list[int]) -> Optional[Expert]:
    expert = get_expert(db, expert_id)
    if not expert:
        return None
    tags = db.query(Tag).filter(Tag.id.in_(tag_ids)).all()
    expert.tags = tags
    db.commit()
    db.refresh(expert)
    return expert


def remove_tag(db: Session, expert_id: int, tag_id: int) -> Optional[Expert]:
    expert = get_expert(db, expert_id)
    if not expert:
        return None
    tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if tag and tag in expert.tags:
        expert.tags.remove(tag)
        db.commit()
        db.refresh(expert)
    return expert


# -------------------------------------------------------
# 沟通记录 CRUD
# -------------------------------------------------------

def create_communication(db: Session, expert_id: int, data: CommunicationCreate) -> Optional[CommunicationRecord]:
    expert = get_expert(db, expert_id)
    if not expert:
        return None
    record = CommunicationRecord(expert_id=expert_id, **data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    _log(db, "create", "communication", record.id)
    return record


def list_communications(db: Session, expert_id: int) -> list[CommunicationRecord]:
    return (
        db.query(CommunicationRecord)
        .filter(CommunicationRecord.expert_id == expert_id)
        .order_by(CommunicationRecord.occurred_at.desc())
        .all()
    )


def update_communication(db: Session, record_id: int, data: CommunicationCreate) -> Optional[CommunicationRecord]:
    record = db.query(CommunicationRecord).filter(CommunicationRecord.id == record_id).first()
    if not record:
        return None
    for key, value in data.model_dump().items():
        setattr(record, key, value)
    db.commit()
    db.refresh(record)
    return record


# -------------------------------------------------------
# 项目成果 CRUD
# -------------------------------------------------------

def create_outcome(db: Session, expert_id: int, data: OutcomeCreate) -> Optional[ProjectOutcome]:
    expert = get_expert(db, expert_id)
    if not expert:
        return None
    outcome = ProjectOutcome(expert_id=expert_id, **data.model_dump())
    db.add(outcome)
    db.commit()
    db.refresh(outcome)
    _log(db, "create", "outcome", outcome.id)
    return outcome


def list_outcomes(db: Session, expert_id: int) -> list[ProjectOutcome]:
    return (
        db.query(ProjectOutcome)
        .filter(ProjectOutcome.expert_id == expert_id)
        .order_by(ProjectOutcome.occurred_date.desc())
        .all()
    )


def update_outcome(db: Session, outcome_id: int, data: OutcomeCreate) -> Optional[ProjectOutcome]:
    outcome = db.query(ProjectOutcome).filter(ProjectOutcome.id == outcome_id).first()
    if not outcome:
        return None
    for key, value in data.model_dump().items():
        setattr(outcome, key, value)
    db.commit()
    db.refresh(outcome)
    return outcome


# -------------------------------------------------------
# 硕博联合培养 CRUD
# -------------------------------------------------------

def create_training_info(db: Session, expert_id: int, data: TrainingInfoCreate) -> Optional[TrainingInfo]:
    expert = get_expert(db, expert_id)
    if not expert:
        return None
    info = TrainingInfo(expert_id=expert_id, **data.model_dump())
    db.add(info)
    db.commit()
    db.refresh(info)
    _log(db, "create", "training_info", info.id)
    return info


def update_training_info(db: Session, training_id: int, data: TrainingInfoCreate) -> Optional[TrainingInfo]:
    info = db.query(TrainingInfo).filter(TrainingInfo.id == training_id).first()
    if not info:
        return None
    for key, value in data.model_dump().items():
        setattr(info, key, value)
    db.commit()
    db.refresh(info)
    return info


def delete_training_info(db: Session, training_id: int) -> bool:
    info = db.query(TrainingInfo).filter(TrainingInfo.id == training_id).first()
    if not info:
        return False
    db.delete(info)
    db.commit()
    _log(db, "delete", "training_info", training_id)
    return True


def list_training_infos(db: Session, expert_id: int) -> list[TrainingInfo]:
    return (
        db.query(TrainingInfo)
        .filter(TrainingInfo.expert_id == expert_id)
        .order_by(TrainingInfo.created_at.desc())
        .all()
    )


def list_all_training(db: Session, status: Optional[str] = None) -> list[TrainingInfo]:
    q = db.query(TrainingInfo)
    if status:
        q = q.filter(TrainingInfo.communication_status == status)
    return q.order_by(TrainingInfo.created_at.desc()).all()


# -------------------------------------------------------
# 数据质量
# -------------------------------------------------------

def get_data_quality_report(db: Session) -> dict:
    experts = db.query(Expert).all()
    total = len(experts)
    if total == 0:
        return {
            "total_count": 0,
            "missing_name_count": 0,
            "missing_organization_count": 0,
            "missing_research_count": 0,
            "duplicate_candidates": [],
            "completeness_pct": 0.0,
        }

    missing_name = sum(1 for e in experts if not e.name)
    missing_org = sum(1 for e in experts if not e.organization)
    missing_research = sum(1 for e in experts if not e.research_domain and not e.research_direction)

    # 简单重复检测：同名同单位
    dup_map: dict[tuple, list[int]] = {}
    for e in experts:
        key = (e.name.strip() if e.name else "", (e.organization or "").strip())
        dup_map.setdefault(key, []).append(e.id)
    dup_candidates = [
        {"key": f"{k[0]} @ {k[1]}", "ids": v}
        for k, v in dup_map.items() if len(v) > 1 and k[0]
    ]

    core_fields = ["name", "organization", "title", "research_domain", "research_direction"]
    filled = sum(
        sum(1 for f in core_fields if getattr(e, f)) / len(core_fields)
        for e in experts
    )
    completeness = round(filled / total * 100, 1)

    return {
        "total_count": total,
        "missing_name_count": missing_name,
        "missing_organization_count": missing_org,
        "missing_research_count": missing_research,
        "duplicate_candidates": dup_candidates[:50],
        "completeness_pct": completeness,
    }


def get_field_stats(db: Session) -> dict:
    """各字段填充率统计"""
    experts = db.query(Expert).all()
    total = len(experts)
    if total == 0:
        return {"total": 0, "fields": {}}

    fields = [
        ("姓名", "name"),
        ("单位", "organization"),
        ("院系", "department"),
        ("职务", "title"),
        ("行业", "industry"),
        ("研究领域", "research_domain"),
        ("研究方向", "research_direction"),
        ("社会兼职", "social_positions"),
        ("人才称号", "honors"),
        ("标注意愿", "annotation_willingness"),
        ("驻场意愿", "onsite_willingness"),
        ("可合作点", "cooperation_points"),
    ]

    stats = []
    for label, attr in fields:
        filled = sum(1 for e in experts if getattr(e, attr))
        stats.append({"label": label, "field": attr, "filled": filled, "total": total, "pct": round(filled / total * 100, 1)})

    return {"total": total, "fields": stats}


# -------------------------------------------------------
# 审计日志
# -------------------------------------------------------

def _log(db: Session, action: str, entity_type: str, entity_id: int, detail: str = ""):
    log = AuditLog(action=action, entity_type=entity_type, entity_id=entity_id, detail=detail)
    db.add(log)
    db.commit()

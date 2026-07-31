"""FastAPI 路由定义。

所有路由按业务实体分组。涉及专家、标签、沟通记录、项目成果、硕博培养信息、数据质量、导入导出。
"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
import crud
from schemas import (
    ExpertCreate, ExpertUpdate, ExpertOut, ExpertListOut,
    TagCreate, TagOut, ExpertTagAssign,
    CommunicationCreate, CommunicationOut,
    OutcomeCreate, OutcomeOut,
    TrainingInfoCreate, TrainingInfoOut,
    DataQualityReport,
)

router = APIRouter()


# ================================================================
# 专家
# ================================================================

@router.get("/experts", response_model=list[ExpertListOut], tags=["专家"])
def list_experts(
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    organization: Optional[str] = Query(None, description="单位筛选"),
    industry: Optional[str] = Query(None, description="行业筛选，多个用逗号分隔"),
    research_domain: Optional[str] = Query(None, description="研究领域筛选"),
    status: Optional[str] = Query(None, description="状态"),
    tag_ids: Optional[str] = Query(None, description="标签ID列表，逗号分隔"),
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    from models import ExpertStatus as ES
    status_enum = ES(status) if status else None
    tids = [int(x.strip()) for x in tag_ids.split(",") if x.strip()] if tag_ids else None
    industries = [x.strip() for x in industry.split(",") if x.strip()] if industry else None
    return crud.list_experts(db, keyword=keyword, organization=organization,
                             industry=industries, research_domain=research_domain,
                             status=status_enum, tag_ids=tids, offset=offset, limit=limit)


@router.post("/experts", response_model=ExpertOut, status_code=201, tags=["专家"])
def create_expert(data: ExpertCreate, db: Session = Depends(get_db)):
    return crud.create_expert(db, data)


@router.get("/experts/{expert_id}", response_model=ExpertOut, tags=["专家"])
def get_expert(expert_id: int, db: Session = Depends(get_db)):
    expert = crud.get_expert(db, expert_id)
    if not expert:
        raise HTTPException(status_code=404, detail="专家不存在")
    return expert


@router.put("/experts/{expert_id}", response_model=ExpertOut, tags=["专家"])
def update_expert(expert_id: int, data: ExpertUpdate, db: Session = Depends(get_db)):
    expert = crud.update_expert(db, expert_id, data)
    if not expert:
        raise HTTPException(status_code=404, detail="专家不存在")
    return expert


@router.delete("/experts/{expert_id}", status_code=204, tags=["专家"])
def delete_expert(expert_id: int, db: Session = Depends(get_db)):
    if not crud.delete_expert(db, expert_id):
        raise HTTPException(status_code=404, detail="专家不存在")


# ================================================================
# 标签
# ================================================================

@router.get("/tags", response_model=list[TagOut], tags=["标签"])
def list_tags(
    category: Optional[str] = Query(None, description="标签分类"),
    db: Session = Depends(get_db),
):
    from models import TagCategory
    cat = TagCategory(category) if category else None
    return crud.list_tags(db, category=cat)


@router.post("/tags", response_model=TagOut, status_code=201, tags=["标签"])
def create_tag(data: TagCreate, db: Session = Depends(get_db)):
    return crud.create_tag(db, data)


@router.put("/tags/{tag_id}", response_model=TagOut, tags=["标签"])
def update_tag(tag_id: int, data: TagCreate, db: Session = Depends(get_db)):
    tag = crud.update_tag(db, tag_id, data)
    if not tag:
        raise HTTPException(status_code=404, detail="标签不存在")
    return tag


@router.delete("/tags/{tag_id}", status_code=204, tags=["标签"])
def delete_tag(tag_id: int, db: Session = Depends(get_db)):
    if not crud.delete_tag(db, tag_id):
        raise HTTPException(status_code=404, detail="标签不存在")


@router.post("/experts/{expert_id}/tags", response_model=ExpertOut, tags=["标签"])
def assign_tags(expert_id: int, data: ExpertTagAssign, db: Session = Depends(get_db)):
    expert = crud.assign_tags(db, expert_id, data.tag_ids)
    if not expert:
        raise HTTPException(status_code=404, detail="专家不存在")
    return expert


@router.delete("/experts/{expert_id}/tags/{tag_id}", response_model=ExpertOut, tags=["标签"])
def remove_tag(expert_id: int, tag_id: int, db: Session = Depends(get_db)):
    expert = crud.remove_tag(db, expert_id, tag_id)
    if not expert:
        raise HTTPException(status_code=404, detail="专家或标签不存在")
    return expert


# ================================================================
# 联合培养（全局列表）
# ================================================================

@router.get("/training", response_model=list[TrainingInfoOut], tags=["联合培养"])
def list_all_training(
    status: Optional[str] = Query(None, description="沟通状态筛选"),
    db: Session = Depends(get_db),
):
    return crud.list_all_training(db, status=status)


# ================================================================
# 沟通记录
# ================================================================

@router.get("/experts/{expert_id}/communications", response_model=list[CommunicationOut], tags=["沟通记录"])
def list_communications(expert_id: int, db: Session = Depends(get_db)):
    if not crud.get_expert(db, expert_id):
        raise HTTPException(status_code=404, detail="专家不存在")
    return crud.list_communications(db, expert_id)


@router.post("/experts/{expert_id}/communications", response_model=CommunicationOut, status_code=201, tags=["沟通记录"])
def create_communication(expert_id: int, data: CommunicationCreate, db: Session = Depends(get_db)):
    record = crud.create_communication(db, expert_id, data)
    if not record:
        raise HTTPException(status_code=404, detail="专家不存在")
    return record


@router.put("/communications/{record_id}", response_model=CommunicationOut, tags=["沟通记录"])
def update_communication(record_id: int, data: CommunicationCreate, db: Session = Depends(get_db)):
    record = crud.update_communication(db, record_id, data)
    if not record:
        raise HTTPException(status_code=404, detail="沟通记录不存在")
    return record


# ================================================================
# 项目成果
# ================================================================

@router.get("/experts/{expert_id}/outcomes", response_model=list[OutcomeOut], tags=["项目成果"])
def list_outcomes(expert_id: int, db: Session = Depends(get_db)):
    if not crud.get_expert(db, expert_id):
        raise HTTPException(status_code=404, detail="专家不存在")
    return crud.list_outcomes(db, expert_id)


@router.post("/experts/{expert_id}/outcomes", response_model=OutcomeOut, status_code=201, tags=["项目成果"])
def create_outcome(expert_id: int, data: OutcomeCreate, db: Session = Depends(get_db)):
    outcome = crud.create_outcome(db, expert_id, data)
    if not outcome:
        raise HTTPException(status_code=404, detail="专家不存在")
    return outcome


@router.put("/outcomes/{outcome_id}", response_model=OutcomeOut, tags=["项目成果"])
def update_outcome(outcome_id: int, data: OutcomeCreate, db: Session = Depends(get_db)):
    outcome = crud.update_outcome(db, outcome_id, data)
    if not outcome:
        raise HTTPException(status_code=404, detail="成果记录不存在")
    return outcome


# ================================================================
# 硕博联合培养信息
# ================================================================

@router.get("/experts/{expert_id}/training", response_model=list[TrainingInfoOut], tags=["联合培养"])
def list_training_infos(expert_id: int, db: Session = Depends(get_db)):
    if not crud.get_expert(db, expert_id):
        raise HTTPException(status_code=404, detail="专家不存在")
    return crud.list_training_infos(db, expert_id)


@router.get("/training", response_model=list[TrainingInfoOut], tags=["联合培养"])
def list_all_training(
    status: Optional[str] = Query(None, description="沟通状态筛选"),
    db: Session = Depends(get_db),
):
    return crud.list_all_training(db, status=status)


@router.post("/experts/{expert_id}/training", response_model=TrainingInfoOut, status_code=201, tags=["联合培养"])
def create_training_info(expert_id: int, data: TrainingInfoCreate, db: Session = Depends(get_db)):
    info = crud.create_training_info(db, expert_id, data)
    if not info:
        raise HTTPException(status_code=404, detail="专家不存在")
    return info


@router.put("/training/{training_id}", response_model=TrainingInfoOut, tags=["联合培养"])
def update_training_info(training_id: int, data: TrainingInfoCreate, db: Session = Depends(get_db)):
    info = crud.update_training_info(db, training_id, data)
    if not info:
        raise HTTPException(status_code=404, detail="培养信息不存在")
    return info


@router.delete("/training/{training_id}", status_code=204, tags=["联合培养"])
def delete_training_info(training_id: int, db: Session = Depends(get_db)):
    if not crud.delete_training_info(db, training_id):
        raise HTTPException(status_code=404, detail="培养信息不存在")


# ================================================================
# 数据质量
# ================================================================

@router.get("/data-quality/experts", response_model=DataQualityReport, tags=["数据质量"])
def data_quality_report(db: Session = Depends(get_db)):
    return crud.get_data_quality_report(db)


@router.get("/data-quality/field-stats", response_model=dict, tags=["数据质量"])
def field_stats(db: Session = Depends(get_db)):
    return crud.get_field_stats(db)

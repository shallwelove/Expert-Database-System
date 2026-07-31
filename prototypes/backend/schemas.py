"""Pydantic 请求/响应模型。"""

from __future__ import annotations

import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


# -------------------------------------------------------
# 枚举
# -------------------------------------------------------

class ExpertStatusEnum(str, Enum):
    active = "active"
    inactive = "inactive"
    pending_review = "pending_review"


class TagCategoryEnum(str, Enum):
    domain = "domain"
    ability = "ability"
    cooperation = "cooperation"
    activity = "activity"
    custom = "custom"


class TagSourceEnum(str, Enum):
    manual = "manual"
    rule = "rule"
    agent_suggested = "agent_suggested"


class RecordTypeEnum(str, Enum):
    meeting = "meeting"
    visit = "visit"
    survey = "survey"
    call = "call"
    email = "email"
    other = "other"


class OutcomeTypeEnum(str, Enum):
    project = "project"
    standard = "standard"
    paper = "paper"
    patent = "patent"
    activity = "activity"
    other = "other"


class OutcomeStatusEnum(str, Enum):
    planned = "planned"
    ongoing = "ongoing"
    completed = "completed"


# -------------------------------------------------------
# 专家
# -------------------------------------------------------

class ExpertBase(BaseModel):
    """专家基础字段（台账 + 硕博补充）。"""
    name: str
    classification: Optional[str] = None
    field: Optional[str] = None
    organization: Optional[str] = None
    department: Optional[str] = None
    title: Optional[str] = None
    industry: Optional[str] = None
    social_positions: Optional[str] = None
    honors: Optional[str] = None
    research_domain: Optional[str] = None
    research_direction: Optional[str] = None
    research_project: Optional[str] = None
    data_supply_demand: Optional[str] = None
    annotation_willingness: Optional[str] = None
    risk_notes: Optional[str] = None
    onsite_willingness: Optional[str] = None
    teacher_count: Optional[int] = None
    student_count: Optional[int] = None
    expertise_summary: Optional[str] = None
    cooperation_points: Optional[str] = None

    # 硕博补充字段
    gender: Optional[str] = None
    birth_date: Optional[datetime.date] = None
    political_status: Optional[str] = None
    highest_degree: Optional[str] = None
    highest_education: Optional[str] = None
    discipline: Optional[str] = None
    student_degree_level: Optional[str] = None
    industry_title: Optional[str] = None
    academic_duties: Optional[str] = None
    is_retired: Optional[str] = None
    other_intro: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    employee_id: Optional[str] = None
    nationality: Optional[str] = None
    ethnicity: Optional[str] = None

    data_source: Optional[str] = None
    owner: Optional[str] = None
    status: ExpertStatusEnum = ExpertStatusEnum.active


class ExpertCreate(ExpertBase):
    """创建专家，name 必填。"""
    pass


class ExpertUpdate(BaseModel):
    """更新专家，所有字段可选。"""
    name: Optional[str] = None
    classification: Optional[str] = None
    field: Optional[str] = None
    organization: Optional[str] = None
    department: Optional[str] = None
    title: Optional[str] = None
    industry: Optional[str] = None
    social_positions: Optional[str] = None
    honors: Optional[str] = None
    research_domain: Optional[str] = None
    research_direction: Optional[str] = None
    research_project: Optional[str] = None
    data_supply_demand: Optional[str] = None
    annotation_willingness: Optional[str] = None
    risk_notes: Optional[str] = None
    onsite_willingness: Optional[str] = None
    teacher_count: Optional[int] = None
    student_count: Optional[int] = None
    expertise_summary: Optional[str] = None
    cooperation_points: Optional[str] = None
    gender: Optional[str] = None
    birth_date: Optional[datetime.date] = None
    political_status: Optional[str] = None
    highest_degree: Optional[str] = None
    highest_education: Optional[str] = None
    discipline: Optional[str] = None
    student_degree_level: Optional[str] = None
    industry_title: Optional[str] = None
    academic_duties: Optional[str] = None
    is_retired: Optional[str] = None
    other_intro: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    employee_id: Optional[str] = None
    nationality: Optional[str] = None
    ethnicity: Optional[str] = None
    data_source: Optional[str] = None
    owner: Optional[str] = None
    status: Optional[ExpertStatusEnum] = None


class TagBrief(BaseModel):
    id: int
    name: str
    category: TagCategoryEnum

    class Config:
        from_attributes = True


class ExpertOut(ExpertBase):
    id: int
    tags: list[TagBrief] = []
    created_at: Optional[datetime.datetime] = None
    updated_at: Optional[datetime.datetime] = None

    class Config:
        from_attributes = True


class ExpertListOut(BaseModel):
    """列表视图，只返回摘要字段，不含联系方式。"""
    id: int
    name: str
    classification: Optional[str] = None
    field: Optional[str] = None
    organization: Optional[str] = None
    department: Optional[str] = None
    title: Optional[str] = None
    industry: Optional[str] = None
    social_positions: Optional[str] = None
    honors: Optional[str] = None
    research_domain: Optional[str] = None
    research_direction: Optional[str] = None
    research_project: Optional[str] = None
    data_supply_demand: Optional[str] = None
    annotation_willingness: Optional[str] = None
    risk_notes: Optional[str] = None
    cooperation_points: Optional[str] = None
    tags: list[TagBrief] = []
    status: ExpertStatusEnum
    updated_at: Optional[datetime.datetime] = None

    class Config:
        from_attributes = True


# -------------------------------------------------------
# 标签
# -------------------------------------------------------

class TagCreate(BaseModel):
    name: str
    category: TagCategoryEnum = TagCategoryEnum.custom
    description: Optional[str] = None
    source: TagSourceEnum = TagSourceEnum.manual
    confirmed: int = 1


class TagOut(BaseModel):
    id: int
    name: str
    category: TagCategoryEnum
    description: Optional[str] = None
    source: TagSourceEnum
    confirmed: int

    class Config:
        from_attributes = True


class ExpertTagAssign(BaseModel):
    """给专家绑定标签。"""
    tag_ids: list[int]


# -------------------------------------------------------
# 沟通记录
# -------------------------------------------------------

class CommunicationCreate(BaseModel):
    record_type: RecordTypeEnum = RecordTypeEnum.meeting
    occurred_at: datetime.date
    summary: str
    next_action: Optional[str] = None
    related_project: Optional[str] = None
    owner: Optional[str] = None


class CommunicationOut(BaseModel):
    id: int
    expert_id: int
    record_type: RecordTypeEnum
    occurred_at: datetime.date
    summary: str
    next_action: Optional[str] = None
    related_project: Optional[str] = None
    owner: Optional[str] = None
    created_at: Optional[datetime.datetime] = None

    class Config:
        from_attributes = True


# -------------------------------------------------------
# 项目成果
# -------------------------------------------------------

class OutcomeCreate(BaseModel):
    outcome_type: OutcomeTypeEnum = OutcomeTypeEnum.project
    title: str
    expert_role: Optional[str] = None
    occurred_date: Optional[datetime.date] = None
    status: OutcomeStatusEnum = OutcomeStatusEnum.ongoing
    evidence: Optional[str] = None


class OutcomeOut(BaseModel):
    id: int
    expert_id: int
    outcome_type: OutcomeTypeEnum
    title: str
    expert_role: Optional[str] = None
    occurred_date: Optional[datetime.date] = None
    status: OutcomeStatusEnum
    evidence: Optional[str] = None
    created_at: Optional[datetime.datetime] = None

    class Config:
        from_attributes = True


# -------------------------------------------------------
# 硕博联合培养信息
# -------------------------------------------------------

class TrainingInfoCreate(BaseModel):
    candidate_name: Optional[str] = None
    school: Optional[str] = None
    college: Optional[str] = None
    major: Optional[str] = None
    research_topic: Optional[str] = None
    communication_status: Optional[str] = None
    recommendation_reason: Optional[str] = None
    blocker_issues: Optional[str] = None
    cooperation_willingness: Optional[str] = None
    internship_days: Optional[str] = None
    paper_published: Optional[str] = None
    eco_support: Optional[str] = None
    shanghai_member: Optional[str] = None
    project_year: Optional[int] = None
    project_name: Optional[str] = None
    sub_project_name: Optional[str] = None
    project_secrecy: Optional[str] = None
    project_scale: Optional[str] = None
    project_period: Optional[str] = None
    enterprise_name: Optional[str] = None
    enterprise_tutor: Optional[str] = None
    industry_domain: Optional[str] = None
    intended_university: Optional[str] = None
    intended_major: Optional[str] = None
    keywords: Optional[str] = None
    funding_amount: Optional[str] = None
    student_subsidy: Optional[str] = None
    contact_person: Optional[str] = None
    contact_phone: Optional[str] = None
    location_province: Optional[str] = None
    location_city: Optional[str] = None
    location_district: Optional[str] = None
    notes: Optional[str] = None
    progress: Optional[str] = None
    recommend_level: Optional[str] = None
    attachment: Optional[str] = None
    data_source: Optional[str] = None


class TrainingInfoOut(BaseModel):
    id: int
    expert_id: int
    candidate_name: Optional[str] = None
    school: Optional[str] = None
    college: Optional[str] = None
    major: Optional[str] = None
    research_topic: Optional[str] = None
    communication_status: Optional[str] = None
    recommendation_reason: Optional[str] = None
    blocker_issues: Optional[str] = None
    cooperation_willingness: Optional[str] = None
    internship_days: Optional[str] = None
    paper_published: Optional[str] = None
    eco_support: Optional[str] = None
    shanghai_member: Optional[str] = None
    project_year: Optional[int] = None
    project_name: Optional[str] = None
    sub_project_name: Optional[str] = None
    project_secrecy: Optional[str] = None
    project_scale: Optional[str] = None
    project_period: Optional[str] = None
    enterprise_name: Optional[str] = None
    enterprise_tutor: Optional[str] = None
    industry_domain: Optional[str] = None
    intended_university: Optional[str] = None
    intended_major: Optional[str] = None
    keywords: Optional[str] = None
    funding_amount: Optional[str] = None
    student_subsidy: Optional[str] = None
    contact_person: Optional[str] = None
    contact_phone: Optional[str] = None
    location_province: Optional[str] = None
    location_city: Optional[str] = None
    location_district: Optional[str] = None
    notes: Optional[str] = None
    progress: Optional[str] = None
    recommend_level: Optional[str] = None
    attachment: Optional[str] = None
    data_source: Optional[str] = None
    created_at: Optional[datetime.datetime] = None

    class Config:
        from_attributes = True


# -------------------------------------------------------
# 数据质量
# -------------------------------------------------------

class DataQualityReport(BaseModel):
    total_count: int
    missing_name_count: int
    missing_organization_count: int
    missing_research_count: int
    duplicate_candidates: list[dict] = []
    completeness_pct: float = 0.0

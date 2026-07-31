"""SQLAlchemy 数据模型。

实体关系：
- Expert ←→ Tag (多对多)
- Expert ← CommunicationRecord (一对多)
- Expert ← ProjectOutcome (一对多)
- Expert ← TrainingInfo (一对多)
- Expert ← DataSource (多对一，来源追踪)
"""

import datetime
from typing import Optional

from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Date, ForeignKey, Table, Enum as SAEnum,
)
from sqlalchemy.orm import relationship
import enum

from database import Base


# -------------------------------------------------------
# 枚举定义
# -------------------------------------------------------

class ExpertStatus(str, enum.Enum):
    active = "active"
    inactive = "inactive"
    pending_review = "pending_review"


class TagCategory(str, enum.Enum):
    domain = "domain"              # 领域/研究方向
    ability = "ability"            # 语匠标注等能力
    cooperation = "cooperation"    # 合作意愿/方式
    activity = "activity"          # 生态活动
    custom = "custom"              # 自定义


class TagSource(str, enum.Enum):
    manual = "manual"
    rule = "rule"
    agent_suggested = "agent_suggested"


class RecordType(str, enum.Enum):
    meeting = "meeting"
    visit = "visit"
    survey = "survey"
    call = "call"
    email = "email"
    other = "other"


class OutcomeType(str, enum.Enum):
    project = "project"
    standard = "standard"
    paper = "paper"
    patent = "patent"
    activity = "activity"
    other = "other"


class OutcomeStatus(str, enum.Enum):
    planned = "planned"
    ongoing = "ongoing"
    completed = "completed"


# -------------------------------------------------------
# 关联表：Expert ↔ Tag 多对多
# -------------------------------------------------------

expert_tag = Table(
    "expert_tag",
    Base.metadata,
    Column("expert_id", Integer, ForeignKey("experts.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)


# -------------------------------------------------------
# 专家主数据模型
# -------------------------------------------------------

class Expert(Base):
    __tablename__ = "experts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(120), nullable=False, index=True, comment="专家姓名（台账字段：姓名）")
    classification = Column(String(64), comment="单位性质")
    field = Column(String(256), comment="行业（可多个）")
    organization = Column(String(256), comment="学校/公司")
    department = Column(String(256), comment="学院/部门")
    title = Column(String(256), comment="职级/职务")
    industry = Column(String(256), comment="行业（可多个）")
    social_positions = Column(Text, comment="社会兼职")
    honors = Column(Text, comment="人才称号与荣誉")
    research_domain = Column(String(256), comment="研究领域/所属行业")
    research_direction = Column(Text, comment="研究方向/重点方向")
    research_project = Column(Text, comment="代表项目")
    data_supply_demand = Column(Text, comment="语料供给/语料需求")
    annotation_willingness = Column(String(64), comment="标注能力")
    risk_notes = Column(Text, comment="风险点")
    onsite_willingness = Column(String(64), comment="是否有意愿提供驻场")
    teacher_count = Column(Integer, comment="现有人力：老师人数")
    student_count = Column(Integer, comment="现有人力：学生人数")
    expertise_summary = Column(Text, comment="专长摘要（综合画像）")
    cooperation_points = Column(Text, comment="可合作点（一期核心目标：清晰知道每个专家可合作的点）")

    # 硕博补充字段（来自硕博联合培养候选名单2026.xlsx）
    gender = Column(String(10), comment="性别")
    birth_date = Column(Date, comment="出生日期")
    political_status = Column(String(64), comment="政治面貌")
    highest_degree = Column(String(64), comment="最高学位")
    highest_education = Column(String(64), comment="最高学历")
    discipline = Column(String(256), comment="所属学科专业名称")
    student_degree_level = Column(String(64), comment="指导学生最高学位层次")
    industry_title = Column(String(256), comment="其他行业技术职称")
    academic_duties = Column(Text, comment="国内外学术兼职")
    is_retired = Column(String(10), comment="是否为离退休人员")
    other_intro = Column(Text, comment="其他简介（研究方向、科研成果、项目成果等）")
    contact_phone = Column(String(32), comment="联系电话")
    contact_email = Column(String(256), comment="邮件")
    employee_id = Column(String(64), comment="高校导师工号")
    nationality = Column(String(64), comment="国籍")
    ethnicity = Column(String(64), comment="民族")

    # 元数据
    data_source = Column(String(256), comment="数据来源标注")
    owner = Column(String(120), comment="维护责任人")
    status = Column(SAEnum(ExpertStatus), default=ExpertStatus.active, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # 关联
    tags = relationship("Tag", secondary=expert_tag, back_populates="experts", lazy="selectin")
    communications = relationship("CommunicationRecord", back_populates="expert", lazy="selectin", cascade="all, delete-orphan")
    outcomes = relationship("ProjectOutcome", back_populates="expert", lazy="selectin", cascade="all, delete-orphan")
    training_infos = relationship("TrainingInfo", back_populates="expert", lazy="selectin", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Expert id={self.id} name={self.name}>"


# -------------------------------------------------------
# 标签模型
# -------------------------------------------------------

class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(120), nullable=False, index=True, comment="标签名称")
    category = Column(SAEnum(TagCategory), nullable=False, default=TagCategory.custom)
    description = Column(Text, comment="标签说明")
    source = Column(SAEnum(TagSource), default=TagSource.manual, nullable=False)
    confirmed = Column(Integer, default=1, comment="是否已人工确认 1=是 0=否")

    experts = relationship("Expert", secondary=expert_tag, back_populates="tags", lazy="selectin")

    def __repr__(self):
        return f"<Tag id={self.id} name={self.name} category={self.category}>"


# -------------------------------------------------------
# 沟通记录模型
# -------------------------------------------------------

class CommunicationRecord(Base):
    __tablename__ = "communication_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    expert_id = Column(Integer, ForeignKey("experts.id", ondelete="CASCADE"), nullable=False)
    record_type = Column(SAEnum(RecordType), nullable=False, default=RecordType.meeting)
    occurred_at = Column(Date, nullable=False, comment="发生日期")
    summary = Column(Text, nullable=False, comment="沟通摘要")
    next_action = Column(Text, comment="下一步动作")
    related_project = Column(String(256), comment="关联项目/活动")
    owner = Column(String(120), comment="记录人")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    expert = relationship("Expert", back_populates="communications")

    def __repr__(self):
        return f"<CommunicationRecord id={self.id} type={self.record_type}>"


# -------------------------------------------------------
# 项目成果模型
# -------------------------------------------------------

class ProjectOutcome(Base):
    __tablename__ = "project_outcomes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    expert_id = Column(Integer, ForeignKey("experts.id", ondelete="CASCADE"), nullable=False, index=True)
    outcome_type = Column(SAEnum(OutcomeType), nullable=False, default=OutcomeType.project)
    title = Column(String(512), nullable=False, comment="成果名称")
    expert_role = Column(String(256), comment="专家角色")
    occurred_date = Column(Date, comment="申报/发布/参与日期")
    status = Column(SAEnum(OutcomeStatus), default=OutcomeStatus.ongoing)
    evidence = Column(Text, comment="来源/附件索引")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    expert = relationship("Expert", back_populates="outcomes")

    def __repr__(self):
        return f"<ProjectOutcome id={self.id} type={self.outcome_type}>"


# -------------------------------------------------------
# 硕博联合培养信息（从硕博候选名单补充）
# -------------------------------------------------------

class TrainingInfo(Base):
    __tablename__ = "training_infos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    expert_id = Column(Integer, ForeignKey("experts.id", ondelete="CASCADE"), nullable=False, index=True)
    candidate_name = Column(String(120), comment="候选人姓名")
    school = Column(String(256), comment="学校/培养单位")
    college = Column(String(256), comment="所在学院")
    major = Column(String(256), comment="专业方向")
    research_topic = Column(Text, comment="研究主题/课题名称")
    communication_status = Column(String(128), comment="沟通状态")
    recommendation_reason = Column(Text, comment="推荐理由")
    blocker_issues = Column(Text, comment="卡点问题")
    cooperation_willingness = Column(String(128), comment="合作意愿")
    internship_days = Column(String(64), comment="实习天数")
    paper_published = Column(String(256), comment="论文发表")
    eco_support = Column(Text, comment="生态支持")
    shanghai_member = Column(String(64), comment="学校是否上海卓越工程师培养联合体成员")
    project_year = Column(Integer, comment="课题所属年份")
    project_name = Column(String(512), comment="所属一级项目名称")
    sub_project_name = Column(String(512), comment="二级课题名称")
    project_secrecy = Column(String(64), comment="项目密级")
    project_scale = Column(String(128), comment="项目规模大小")
    project_period = Column(String(128), comment="课题周期")
    enterprise_name = Column(String(256), comment="企业名称")
    enterprise_tutor = Column(String(120), comment="企业导师")
    industry_domain = Column(String(256), comment="行业/产业领域")
    intended_university = Column(String(256), comment="意向联培高校名称")
    intended_major = Column(String(256), comment="意向招生专业方向")
    keywords = Column(String(512), comment="关键词")
    funding_amount = Column(String(128), comment="联培经费（万元/项）")
    student_subsidy = Column(String(128), comment="学生补贴（元/人/年）")
    contact_person = Column(String(120), comment="企业课题联系人")
    contact_phone = Column(String(32), comment="企业课题联系人电话")
    location_province = Column(String(64), comment="联培地址省份")
    location_city = Column(String(64), comment="联培地址市")
    location_district = Column(String(64), comment="联培地址区")
    notes = Column(Text, comment="备注")
    progress = Column(String(128), comment="进展")
    recommend_level = Column(String(64), comment="推荐程度")
    attachment = Column(String(512), comment="附件路径")
    data_source = Column(String(256), comment="数据来源（sheet名）")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    expert = relationship("Expert", back_populates="training_infos")

    def __repr__(self):
        return f"<TrainingInfo id={self.id} candidate={self.candidate_name}>"


# -------------------------------------------------------
# 操作日志（预留）
# -------------------------------------------------------

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    action = Column(String(64), nullable=False, comment="操作类型: create/update/delete/import/export")
    entity_type = Column(String(64), nullable=False, comment="实体类型")
    entity_id = Column(Integer, comment="实体 ID")
    operator = Column(String(120), comment="操作人")
    detail = Column(Text, comment="操作详情")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

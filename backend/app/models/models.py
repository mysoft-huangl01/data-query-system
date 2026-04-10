"""
SQLAlchemy ORM Models
"""
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.database import Base


class BusinessType(Base):
    """
    业态基础信息表
    """
    __tablename__ = "business_types"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_name = Column(String(150), nullable=False, comment="项目名称")
    business_name = Column(String(100), nullable=False, comment="业态/核算对象")
    area = Column(Float, nullable=True, comment="建筑面积")
    structure_type = Column(String(50), nullable=True, comment="结构形式")
    foundation_type = Column(String(50), nullable=True, comment="基础类型")
    floor_height = Column(Float, nullable=True, comment="层高")
    floor_count = Column(Integer, nullable=True, comment="层数")
    planning_height = Column(Float, nullable=True, comment="规划高度")
    load = Column(String(50), nullable=True, comment="荷载")
    column_grid = Column(String(50), nullable=True, comment="柱网")
    has_basement = Column(String(10), nullable=True, comment="有无地下室")
    # 新增字段
    total_area = Column(Float, nullable=True, comment="总建筑面积")
    saleable_area = Column(Float, nullable=True, comment="可售面积")
    total_cost = Column(Float, nullable=True, comment="总费用（元）")
    cost_index = Column(Float, nullable=True, comment="造价指标（元/㎡）")
    project_version = Column(String(20), nullable=True, comment="项目版本")
    project_status = Column(String(20), nullable=True, comment="项目状态")
    created_at = Column(DateTime, default=func.now(), comment="创建时间")

    # Relationship with cost indicators
    indicators = relationship("CostIndicator", back_populates="business", cascade="all, delete-orphan")

    # Index for faster queries
    __table_args__ = (
        Index('idx_project_name', 'project_name'),
        Index('idx_business_name', 'business_name'),
    )

    def __repr__(self):
        return f"<BusinessType(id={self.id}, project_name='{self.project_name}', business_name='{self.business_name}', area={self.area})>"


class CostIndicator(Base):
    """
    造价指标表
    """
    __tablename__ = "cost_indicators"

    id = Column(Integer, primary_key=True, autoincrement=True)
    business_id = Column(Integer, ForeignKey("business_types.id"), nullable=False, comment="关联业态ID")
    professional_type = Column(String(50), nullable=False, comment="专业工程")
    indicator_name = Column(String(100), nullable=False, comment="指标名称")
    indicator_type = Column(String(20), nullable=False, comment="指标类型")
    indicator_value = Column(Float, nullable=True, comment="指标值")
    created_at = Column(DateTime, default=func.now(), comment="创建时间")

    # Relationship with business type
    business = relationship("BusinessType", back_populates="indicators")

    # Indexes for faster queries
    __table_args__ = (
        Index('idx_professional_type', 'professional_type'),
        Index('idx_indicator_type', 'indicator_type'),
        Index('idx_business_id', 'business_id'),
    )

    def __repr__(self):
        return f"<CostIndicator(id={self.id}, professional_type='{self.professional_type}', indicator_name='{self.indicator_name}', indicator_type='{self.indicator_type}', value={self.indicator_value})>"

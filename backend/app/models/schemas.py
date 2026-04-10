"""
Pydantic Schemas for data validation and serialization
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Union
from datetime import datetime


# Business Type Schemas
class BusinessTypeBase(BaseModel):
    """业态基础信息基础模型"""
    project_name: str = Field(..., description="项目名称", min_length=1, max_length=150)
    business_name: str = Field(..., description="业态/核算对象", min_length=1, max_length=100)
    area: Optional[float] = Field(None, description="建筑面积", ge=0)
    structure_type: Optional[str] = Field(None, description="结构形式", max_length=50)
    foundation_type: Optional[str] = Field(None, description="基础类型", max_length=50)
    floor_height: Optional[float] = Field(None, description="层高", ge=0)
    floor_count: Optional[int] = Field(None, description="层数", ge=0)
    planning_height: Optional[float] = Field(None, description="规划高度", ge=0)
    load: Optional[str] = Field(None, description="荷载", max_length=50)
    column_grid: Optional[str] = Field(None, description="柱网", max_length=50)
    has_basement: Optional[str] = Field(None, description="有无地下室", max_length=10)
    # 新增字段
    total_area: Optional[float] = Field(None, description="总建筑面积", ge=0)
    saleable_area: Optional[float] = Field(None, description="可售面积", ge=0)
    total_cost: Optional[float] = Field(None, description="总费用")
    cost_index: Optional[float] = Field(None, description="造价指标")
    project_version: Optional[str] = Field(None, description="项目版本", max_length=20)
    project_status: Optional[str] = Field(None, description="项目状态", max_length=20)


class BusinessTypeCreate(BusinessTypeBase):
    """业态创建模型"""
    pass


class BusinessTypeResponse(BusinessTypeBase):
    """业态响应模型"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Cost Indicator Schemas
class CostIndicatorBase(BaseModel):
    """造价指标基础模型"""
    business_id: int = Field(..., description="关联业态ID", ge=1)
    professional_type: str = Field(..., description="专业工程", min_length=1, max_length=50)
    indicator_name: str = Field(..., description="指标名称", min_length=1, max_length=100)
    indicator_type: str = Field(..., description="指标类型", min_length=1, max_length=20)
    indicator_value: Optional[float] = Field(None, description="指标值", ge=0)


class CostIndicatorCreate(CostIndicatorBase):
    """造价指标创建模型"""
    pass


class CostIndicatorResponse(CostIndicatorBase):
    """造价指标响应模型"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Combined Models
class BusinessTypeWithIndicators(BusinessTypeResponse):
    """业态及其指标响应模型"""
    indicators: List[CostIndicatorResponse] = []


class QueryFilter(BaseModel):
    """查询筛选条件"""
    professional_type: Optional[str] = Field(None, description="专业工程类型")
    business_name: Optional[str] = Field(None, description="业态名称")
    indicator_type: Optional[str] = Field(None, description="指标类型")
    area_min: Optional[float] = Field(None, description="最小建筑面积", ge=0)
    area_max: Optional[float] = Field(None, description="最大建筑面积", ge=0)
    structure_type: Optional[str] = Field(None, description="结构形式")
    foundation_type: Optional[str] = Field(None, description="基础类型")
    floor_height_min: Optional[float] = Field(None, description="最小层高", ge=0)
    floor_height_max: Optional[float] = Field(None, description="最大层高", ge=0)
    floor_count_min: Optional[int] = Field(None, description="最小层数", ge=0)
    floor_count_max: Optional[int] = Field(None, description="最大层数", ge=0)
    planning_height_min: Optional[float] = Field(None, description="最小规划高度", ge=0)
    planning_height_max: Optional[float] = Field(None, description="最大规划高度", ge=0)
    load: Optional[str] = Field(None, description="荷载")
    column_grid: Optional[str] = Field(None, description="柱网")
    has_basement: Optional[str] = Field(None, description="有无地下室")
    # 新增字段
    project_name: Optional[str] = Field(None, description="项目名称（模糊搜索）")
    total_area_min: Optional[float] = Field(None, description="总建筑面积最小值", ge=0)
    total_area_max: Optional[float] = Field(None, description="总建筑面积最大值", ge=0)
    total_cost_min: Optional[float] = Field(None, description="总费用最小值", ge=0)
    total_cost_max: Optional[float] = Field(None, description="总费用最大值", ge=0)
    cost_index_min: Optional[float] = Field(None, description="造价指标最小值", ge=0)
    cost_index_max: Optional[float] = Field(None, description="造价指标最大值", ge=0)


class UploadResponse(BaseModel):
    """文件上传响应"""
    message: str
    business_count: int = Field(..., description="业态数量", ge=0)
    indicator_count: int = Field(..., description="指标数量", ge=0)


class CacheStatsResponse(BaseModel):
    """缓存统计响应"""
    business_count: int = Field(..., description="业态数量", ge=0)
    indicator_count: int = Field(..., description="指标数量", ge=0)


# List responses
class ProfessionalTypesResponse(BaseModel):
    """专业工程类型列表响应"""
    types: List[str] = []


class BusinessTypesResponse(BaseModel):
    """业态类型列表响应"""
    types: List[str] = []


class IndicatorTypesResponse(BaseModel):
    """指标类型列表响应"""
    types: List[str] = []


class IndicatorNamesResponse(BaseModel):
    """指标名称列表响应"""
    names: List[str] = []


# Cost Summary Schemas
class CostSummaryRow(BaseModel):
    """成本汇总行"""
    subject_code: Optional[str] = None  # 科目编码（如 A0401）
    subject_name: str  # 科目名称（如 地下工程）
    level: int = 1  # 层级（用于缩进）
    parent_code: Optional[str] = None  # 父科目编码


class CostSummaryMode1Data(BaseModel):
    """模式一数据：按业态分列"""
    business_types: List[str]  # 业态列表
    area_info: Dict[str, Dict[str, float]]  # {业态: {total_area, saleable_area}}
    data: Dict[str, Dict[str, Dict[str, float]]]  # {科目: {业态: {含税金额, 建筑单方, 可售单方}}}


class CostSummaryMode2Data(BaseModel):
    """模式二数据：按指标分组"""
    business_types: List[str]  # 业态列表
    data: Dict[str, Dict[str, Dict[str, float]]]  # {科目: {造价成本/建筑单方/可售单方: {业态: 值}}}


class CostSummaryResponse(BaseModel):
    """成本汇总响应"""
    display_mode: str  # "mode1" 或 "mode2"
    summary: Union[CostSummaryMode1Data, CostSummaryMode2Data]
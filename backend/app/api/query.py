"""
Query API
Handles data query requests
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.models import BusinessType
from app.models.schemas import (
    BusinessTypeWithIndicators,
    QueryFilter,
    ProfessionalTypesResponse,
    BusinessTypesResponse,
    IndicatorTypesResponse,
    IndicatorNamesResponse
)
from app.services.data_service import DataService
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/query", tags=["查询"])


@router.post("/business", response_model=list[BusinessTypeWithIndicators])
async def query_business_with_indicators(
    filters: QueryFilter,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    查询业态及其指标数据

    Args:
        filters: 查询筛选条件
        skip: 跳过记录数（分页）
        limit: 返回记录数（分页）
        db: 数据库会话

    Returns:
        业态及指标列表
    """
    try:
        service = DataService(db)
        results = service.query_business_with_indicators(filters, skip, limit)
        return results

    except Exception as e:
        logger.error(f"查询失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


@router.post("/pivot")
async def query_indicators_pivot(
    filters: QueryFilter,
    db: Session = Depends(get_db)
):
    """
    查询指标数据并返回透视表格式

    Args:
        filters: 查询筛选条件
        db: 数据库会话

    Returns:
        透视表数据 {业态: {指标名: 值}}
    """
    try:
        service = DataService(db)
        results = service.query_indicators_pivot(filters)

        # 同时返回业态基础信息
        business_query = db.query(
            BusinessType.project_name,
            BusinessType.business_name,
            BusinessType.area,
            BusinessType.structure_type,
            BusinessType.foundation_type,
            BusinessType.floor_height,
            BusinessType.floor_count,
            BusinessType.planning_height,
            BusinessType.load,
            BusinessType.column_grid,
            BusinessType.has_basement,
            BusinessType.total_area,
            BusinessType.saleable_area,
            BusinessType.total_cost,
            BusinessType.cost_index,
            BusinessType.project_version,
            BusinessType.project_status
        )

        business_info = {}
        for row in business_query.all():
            # 使用项目名称作为key
            business_info[row.project_name] = {
                'business_name': row.business_name,
                'area': row.area,
                'structure_type': row.structure_type,
                'foundation_type': row.foundation_type,
                'floor_height': row.floor_height,
                'floor_count': row.floor_count,
                'planning_height': row.planning_height,
                'load': row.load,
                'column_grid': row.column_grid,
                'has_basement': row.has_basement,
                # 新增字段
                'total_area': row.total_area,
                'saleable_area': row.saleable_area,
                'total_cost': row.total_cost,
                'cost_index': row.cost_index,
                'project_version': row.project_version,
                'project_status': row.project_status
            }

        return {
            'pivot_data': results,
            'business_info': business_info
        }

    except Exception as e:
        logger.error(f"查询透视表失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"查询透视表失败: {str(e)}")


@router.get("/professional-types", response_model=ProfessionalTypesResponse)
async def get_professional_types(db: Session = Depends(get_db)):
    """
    获取所有专业工程类型

    Returns:
        专业工程类型列表
    """
    try:
        service = DataService(db)
        types = service.get_professional_types()
        return ProfessionalTypesResponse(types=types)

    except Exception as e:
        logger.error(f"获取专业工程类型失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取专业工程类型失败: {str(e)}")


@router.get("/business-types", response_model=BusinessTypesResponse)
async def get_business_types(db: Session = Depends(get_db)):
    """
    获取所有业态类型

    Returns:
        业态类型列表
    """
    try:
        service = DataService(db)
        types = service.get_business_types()
        return BusinessTypesResponse(types=types)

    except Exception as e:
        logger.error(f"获取业态类型失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取业态类型失败: {str(e)}")


@router.get("/indicator-types", response_model=IndicatorTypesResponse)
async def get_indicator_types(
    professional_type: str = None,
    db: Session = Depends(get_db)
):
    """
    获取所有指标类型

    Returns:
        指标类型列表（含量、单价、单方、建筑单方）
    """
    try:
        service = DataService(db)
        types = service.get_indicator_types(professional_type)
        return IndicatorTypesResponse(types=types)

    except Exception as e:
        logger.error(f"获取指标类型失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取指标类型失败: {str(e)}")


@router.get("/indicator-names", response_model=IndicatorNamesResponse)
async def get_indicator_names(
    professional_type: str = None,
    db: Session = Depends(get_db)
):
    """
    获取指标名称列表

    Args:
        professional_type: 专业工程类型（可选）

    Returns:
        指标名称列表
    """
    try:
        service = DataService(db)
        names = service.get_indicator_names(professional_type)
        return IndicatorNamesResponse(names=names)

    except Exception as e:
        logger.error(f"获取指标名称失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取指标名称失败: {str(e)}")


@router.post("/count")
async def get_total_count(
    filters: QueryFilter,
    db: Session = Depends(get_db)
):
    """
    获取符合条件的记录总数

    Args:
        filters: 查询筛选条件
        db: 数据库会话

    Returns:
        记录总数
    """
    try:
        service = DataService(db)
        count = service.get_total_count(filters)
        return {"count": count}

    except Exception as e:
        logger.error(f"获取记录总数失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取记录总数失败: {str(e)}")


@router.post("/cost-summary")
async def get_cost_summary(
    filters: QueryFilter,
    display_mode: str = "mode1",
    db: Session = Depends(get_db)
):
    """
    获取成本汇总数据

    Args:
        filters: 查询筛选条件
        display_mode: 展示模式 ("mode1" 按业态分列, "mode2" 按指标分组)
        db: 数据库会话

    Returns:
        成本汇总数据
    """
    try:
        service = DataService(db)
        return service.get_cost_summary(filters, display_mode)

    except Exception as e:
        logger.error(f"获取成本汇总失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取成本汇总失败: {str(e)}")

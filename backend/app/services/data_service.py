"""
Data Query Service
Handles data queries with multiple dimensions
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional, Dict, Union
from app.models.models import BusinessType, CostIndicator
from app.models.schemas import (
    BusinessTypeWithIndicators,
    QueryFilter,
    CostIndicatorResponse,
    CostSummaryResponse,
    CostSummaryMode1Data,
    CostSummaryMode2Data
)
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataService:
    """
    数据查询服务
    """

    def __init__(self, db: Session):
        """
        初始化数据服务

        Args:
            db: 数据库会话
        """
        self.db = db

    def query_business_with_indicators(
        self,
        filters: QueryFilter,
        skip: int = 0,
        limit: int = 100
    ) -> List[BusinessTypeWithIndicators]:
        """
        查询业态及其指标数据

        Args:
            filters: 查询筛选条件
            skip: 跳过记录数
            limit: 返回记录数

        Returns:
            业态及指标列表
        """
        # 构建基础查询
        query = self.db.query(BusinessType)

        # 应用筛选条件
        if filters.business_name:
            query = query.filter(BusinessType.business_name == filters.business_name)

        if filters.area_min is not None:
            query = query.filter(BusinessType.area >= filters.area_min)

        if filters.area_max is not None:
            query = query.filter(BusinessType.area <= filters.area_max)

        # 新增筛选条件
        if filters.project_name:
            query = query.filter(BusinessType.project_name.like(f"%{filters.project_name}%"))

        if filters.total_area_min is not None:
            query = query.filter(BusinessType.total_area >= filters.total_area_min)

        if filters.total_area_max is not None:
            query = query.filter(BusinessType.total_area <= filters.total_area_max)

        if filters.total_cost_min is not None:
            query = query.filter(BusinessType.total_cost >= filters.total_cost_min)

        if filters.total_cost_max is not None:
            query = query.filter(BusinessType.total_cost <= filters.total_cost_max)

        if filters.cost_index_min is not None:
            query = query.filter(BusinessType.cost_index >= filters.cost_index_min)

        if filters.cost_index_max is not None:
            query = query.filter(BusinessType.cost_index <= filters.cost_index_max)

        # 现有字段筛选
        if filters.structure_type:
            query = query.filter(BusinessType.structure_type == filters.structure_type)

        if filters.foundation_type:
            query = query.filter(BusinessType.foundation_type == filters.foundation_type)

        if filters.floor_height_min is not None:
            query = query.filter(BusinessType.floor_height >= filters.floor_height_min)

        if filters.floor_height_max is not None:
            query = query.filter(BusinessType.floor_height <= filters.floor_height_max)

        if filters.floor_count_min is not None:
            query = query.filter(BusinessType.floor_count >= filters.floor_count_min)

        if filters.floor_count_max is not None:
            query = query.filter(BusinessType.floor_count <= filters.floor_count_max)

        if filters.planning_height_min is not None:
            query = query.filter(BusinessType.planning_height >= filters.planning_height_min)

        if filters.planning_height_max is not None:
            query = query.filter(BusinessType.planning_height <= filters.planning_height_max)

        if filters.load:
            query = query.filter(BusinessType.load == filters.load)

        if filters.column_grid:
            query = query.filter(BusinessType.column_grid == filters.column_grid)

        if filters.has_basement:
            query = query.filter(BusinessType.has_basement == filters.has_basement)

        # 如果指定了专业工程，需要关联指标表
        if filters.professional_type:
            query = query.join(CostIndicator).filter(
                CostIndicator.professional_type == filters.professional_type
            ).distinct()

        # 分页查询
        business_types = query.offset(skip).limit(limit).all()

        # 构建结果
        result = []
        for business in business_types:
            # 查询该业态的指标
            indicators_query = self.db.query(CostIndicator).filter(
                CostIndicator.business_id == business.id
            )

            # 应用指标筛选条件
            if filters.professional_type:
                indicators_query = indicators_query.filter(
                    CostIndicator.professional_type == filters.professional_type
                )

            if filters.indicator_type:
                indicators_query = indicators_query.filter(
                    CostIndicator.indicator_type == filters.indicator_type
                )

            indicators = indicators_query.all()

            # 转换为响应模型
            result.append(BusinessTypeWithIndicators(
                id=business.id,
                business_name=business.business_name,
                area=business.area,
                structure_type=business.structure_type,
                foundation_type=business.foundation_type,
                floor_height=business.floor_height,
                created_at=business.created_at,
                indicators=[
                    CostIndicatorResponse(
                        id=ind.id,
                        business_id=ind.business_id,
                        professional_type=ind.professional_type,
                        indicator_name=ind.indicator_name,
                        indicator_type=ind.indicator_type,
                        indicator_value=ind.indicator_value,
                        created_at=ind.created_at
                    )
                    for ind in indicators
                ]
            ))

        return result

    def query_indicators_pivot(
        self,
        filters: QueryFilter
    ) -> Dict[str, Dict[str, float]]:
        """
        查询指标数据并转换为透视表格式

        Args:
            filters: 查询筛选条件

        Returns:
            透视表数据 {项目名称: {业务名称, 指标名: 值}}
        """
        # 构建查询 - 先查业务信息，再关联指标
        business_query = self.db.query(BusinessType)

        # 应用业务筛选条件
        if filters.business_name:
            business_query = business_query.filter(BusinessType.business_name == filters.business_name)

        if filters.area_min is not None:
            business_query = business_query.filter(BusinessType.area >= filters.area_min)

        if filters.area_max is not None:
            business_query = business_query.filter(BusinessType.area <= filters.area_max)

        # 新增筛选条件
        if filters.project_name:
            business_query = business_query.filter(BusinessType.project_name.like(f"%{filters.project_name}%"))

        if filters.total_area_min is not None:
            business_query = business_query.filter(BusinessType.total_area >= filters.total_area_min)

        if filters.total_area_max is not None:
            business_query = business_query.filter(BusinessType.total_area <= filters.total_area_max)

        if filters.total_cost_min is not None:
            business_query = business_query.filter(BusinessType.total_cost >= filters.total_cost_min)

        if filters.total_cost_max is not None:
            business_query = business_query.filter(BusinessType.total_cost <= filters.total_cost_max)

        if filters.cost_index_min is not None:
            business_query = business_query.filter(BusinessType.cost_index >= filters.cost_index_min)

        if filters.cost_index_max is not None:
            business_query = business_query.filter(BusinessType.cost_index <= filters.cost_index_max)

        # 获取业务信息
        businesses = business_query.all()

        # 构建结果
        pivot_data = {}

        for business in businesses:
            # 为每个业务查询指标
            indicator_query = self.db.query(CostIndicator).filter(
                CostIndicator.business_id == business.id
            )

            # 应用指标筛选条件
            if filters.professional_type:
                indicator_query = indicator_query.filter(
                    CostIndicator.professional_type == filters.professional_type
                )

            if filters.indicator_type:
                indicator_query = indicator_query.filter(
                    CostIndicator.indicator_type == filters.indicator_type
                )

            # 获取指标
            indicators = indicator_query.all()

            # 如果没有指标，跳过
            if not indicators:
                continue

            # 构建该项目的指标数据
            pivot_data[business.project_name] = {
                'business_name': business.business_name,
                'indicators': {},
                # 新增字段
                'total_area': business.total_area,
                'total_cost': business.total_cost,
                'cost_index': business.cost_index
            }

            for indicator in indicators:
                pivot_data[business.project_name]['indicators'][indicator.indicator_name] = indicator.indicator_value

        return pivot_data

    def get_professional_types(self) -> List[str]:
        """
        获取所有专业工程类型

        Returns:
            专业工程类型列表
        """
        types = self.db.query(CostIndicator.professional_type).distinct().all()
        return [t[0] for t in types if t[0]]

    def get_business_types(self) -> List[str]:
        """
        获取所有业态类型

        Returns:
            业态类型列表
        """
        types = self.db.query(BusinessType.business_name).distinct().all()
        return [t[0] for t in types if t[0]]

    def get_indicator_types(self, professional_type: Optional[str] = None) -> List[str]:
        """
        获取所有指标类型

        Returns:
            指标类型列表
        """
        query = self.db.query(CostIndicator.indicator_type)

        if professional_type:
            query = query.filter(CostIndicator.professional_type == professional_type)

        types = query.distinct().all()
        return [t[0] for t in types if t[0]]

    def get_indicator_names(self, professional_type: Optional[str] = None) -> List[str]:
        """
        获取指标名称列表

        Args:
            professional_type: 专业工程类型（可选）

        Returns:
            指标名称列表
        """
        query = self.db.query(CostIndicator.indicator_name)

        if professional_type:
            query = query.filter(CostIndicator.professional_type == professional_type)

        names = query.distinct().all()
        return [n[0] for n in names if n[0]]

    def get_total_count(self, filters: QueryFilter) -> int:
        """
        获取符合条件的记录总数

        Args:
            filters: 查询筛选条件

        Returns:
            记录总数
        """
        query = self.db.query(BusinessType)

        if filters.business_name:
            query = query.filter(BusinessType.business_name == filters.business_name)

        if filters.area_min is not None:
            query = query.filter(BusinessType.area >= filters.area_min)

        if filters.area_max is not None:
            query = query.filter(BusinessType.area <= filters.area_max)

        if filters.professional_type:
            query = query.join(CostIndicator).filter(
                CostIndicator.professional_type == filters.professional_type
            ).distinct()

        # 新增筛选条件
        if filters.project_name:
            query = query.filter(BusinessType.project_name.like(f"%{filters.project_name}%"))

        if filters.total_area_min is not None:
            query = query.filter(BusinessType.total_area >= filters.total_area_min)

        if filters.total_area_max is not None:
            query = query.filter(BusinessType.total_area <= filters.total_area_max)

        if filters.total_cost_min is not None:
            query = query.filter(BusinessType.total_cost >= filters.total_cost_min)

        if filters.total_cost_max is not None:
            query = query.filter(BusinessType.total_cost <= filters.total_cost_max)

        if filters.cost_index_min is not None:
            query = query.filter(BusinessType.cost_index >= filters.cost_index_min)

        if filters.cost_index_max is not None:
            query = query.filter(BusinessType.cost_index <= filters.cost_index_max)

        return query.count()

    def get_cost_summary(self, filters: QueryFilter, display_mode: str) -> Dict:
        """
        获取成本汇总数据

        模式一（mode1）：按业态分列
        - 表头：汇总、高层、小高层、多层
        - 子列：含税金额、建筑单方、可售单方

        模式二（mode2）：按指标分组
        - 列组：造价成本、建筑单方、可售单方
        - 每组子列：高层、小高层、多层、汇总/平均值

        Args:
            filters: 查询筛选条件
            display_mode: 展示模式 ("mode1" 或 "mode2")

        Returns:
            成本汇总数据
        """
        # 查询业态数据
        query = self.db.query(BusinessType)

        if filters.business_name:
            query = query.filter(BusinessType.business_name == filters.business_name)

        businesses = query.all()

        # 按业态分组计算汇总数据
        business_types = list(set(b.business_name for b in businesses if b.business_name))
        business_types.sort()  # 保持顺序

        # 计算各业态的总建筑面积、可售面积、总费用
        area_info = {}
        business_costs = {}  # {业态: {科目: {指标类型: 值}}}

        for business_type in business_types:
            type_businesses = [b for b in businesses if b.business_name == business_type]
            total_area = sum(b.total_area or 0 for b in type_businesses)
            saleable_area = sum(b.saleable_area or 0 for b in type_businesses)
            total_cost = sum(b.total_cost or 0 for b in type_businesses)

            area_info[business_type] = {
                'total_area': total_area,
                'saleable_area': saleable_area
            }
            business_costs[business_type] = total_cost

        # 计算汇总数据
        summary_area = sum(v['total_area'] for v in area_info.values())
        summary_saleable = sum(v['saleable_area'] for v in area_info.values())
        summary_cost = sum(business_costs.values())
        area_info['汇总'] = {
            'total_area': summary_area,
            'saleable_area': summary_saleable
        }
        business_costs['汇总'] = summary_cost

        # 按科目层级聚合指标数据
        # 科目映射：专业工程 -> 科目
        subject_mapping = {
            '土石方及基础工程': {'code': 'A0401', 'name': '地下工程', 'sub': {
                '基坑围护': {'code': 'A040101'},
                '桩基工程': {'code': 'A040102'},
                '土石方工程': {'code': 'A040104'},
                '其他': {'code': 'A040197'}
            }},
            '结构工程': {'code': 'A0402', 'name': '结构工程', 'sub': {
                '混凝土结构': {'code': 'A040201'},
                '钢筋': {'code': 'A04020101'},
                '混凝土': {'code': 'A04020102'},
                '模板': {'code': 'A04020103'},
                '钢结构': {'code': 'A040202'}
            }},
            '建筑工程': {'code': 'A0403', 'name': '建筑工程', 'sub': {
                '屋面及防水': {'code': 'A040301'},
                '外墙面': {'code': 'A040302'},
                '地坪': {'code': 'A040303'},
                '砌筑工程': {'code': 'A040304'},
                '内墙面': {'code': 'A040305'},
                '天棚': {'code': 'A040306'},
                '门窗工程': {'code': 'A040307'},
                '栏杆': {'code': 'A040308'}
            }}
        }

        # 科目层级结构
        subject_hierarchy = [
            {'code': 'A', 'name': '项目成本', 'level': 0},
            {'code': 'A04', 'name': '建筑安装工程费', 'level': 1},
            {'code': 'A0401', 'name': '地下工程', 'level': 2},
            {'code': 'A040101', 'name': '基坑围护', 'level': 3},
            {'code': 'A040102', 'name': '桩基工程', 'level': 3},
            {'code': 'A040104', 'name': '土石方工程', 'level': 3},
            {'code': 'A040197', 'name': '其他', 'level': 3},
            {'code': 'A0402', 'name': '结构工程', 'level': 2},
            {'code': 'A040201', 'name': '混凝土结构', 'level': 3},
            {'code': 'A04020101', 'name': '钢筋', 'level': 4},
            {'code': 'A04020102', 'name': '混凝土', 'level': 4},
            {'code': 'A04020103', 'name': '模板', 'level': 4},
            {'code': 'A040202', 'name': '钢结构', 'level': 3},
            {'code': 'A0403', 'name': '建筑工程', 'level': 2},
            {'code': 'A040301', 'name': '屋面及防水', 'level': 3},
            {'code': 'A040302', 'name': '外墙面', 'level': 3},
            {'code': 'A040303', 'name': '地坪', 'level': 3},
            {'code': 'A040304', 'name': '砌筑工程', 'level': 3},
            {'code': 'A040305', 'name': '内墙面', 'level': 3},
            {'code': 'A040306', 'name': '天棚', 'level': 3},
            {'code': 'A040307', 'name': '门窗工程', 'level': 3},
            {'code': 'A040308', 'name': '栏杆', 'level': 3}
        ]

        # 计算各科目的数据（按业态）
        subject_data = {}

        # 查询指标数据，按专业工程聚合
        for business in businesses:
            indicators = self.db.query(CostIndicator).filter(
                CostIndicator.business_id == business.id
            ).all()

            for indicator in indicators:
                # 映射到科目
                subject_info = None
                for prof_type, info in subject_mapping.items():
                    if indicator.professional_type == prof_type:
                        for sub_name, sub_info in info.get('sub', {}).items():
                            if sub_name in indicator.indicator_name:
                                subject_info = {
                                    'code': sub_info['code'],
                                    'parent': info['code']
                                }
                                break
                        if not subject_info:
                            subject_info = {'code': info['code'], 'parent': 'A04'}
                        break

                if not subject_info:
                    continue

                subject_code = subject_info['code']
                if subject_code not in subject_data:
                    subject_data[subject_code] = {}

                business_type = business.business_name
                if business_type not in subject_data[subject_code]:
                    subject_data[subject_code][business_type] = {}

                # 存储指标值
                if indicator.indicator_type in ['单方', '建筑单方']:
                    # 计算实际金额 = 单方造价 * 建筑面积
                    amount = (indicator.indicator_value or 0) * (business.total_area or 0)
                    if 'amount' not in subject_data[subject_code][business_type]:
                        subject_data[subject_code][business_type]['amount'] = 0
                    subject_data[subject_code][business_type]['amount'] += amount

                    if 'area' not in subject_data[subject_code][business_type]:
                        subject_data[subject_code][business_type]['area'] = 0
                    subject_data[subject_code][business_type]['area'] += business.total_area or 0

        # 计算汇总行的数据
        for business_type in business_types + ['汇总']:
            if business_type == '汇总':
                # 汇总所有业态
                total_amount = 0
                total_area = summary_area
                for bt in business_types:
                    for code in subject_data:
                        if bt in subject_data[code]:
                            total_amount += subject_data[code][bt].get('amount', 0)
                amount = total_amount
            else:
                total_amount = sum(
                    subject_data[code].get(business_type, {}).get('amount', 0)
                    for code in subject_data
                )
                amount = total_amount

            area = summary_area if business_type == '汇总' else area_info.get(business_type, {}).get('total_area', 0)
            saleable = summary_saleable if business_type == '汇总' else area_info.get(business_type, {}).get('saleable_area', 0)

            for code in ['A', 'A04']:
                if code not in subject_data:
                    subject_data[code] = {}
                if business_type not in subject_data[code]:
                    subject_data[code][business_type] = {}
                subject_data[code][business_type]['amount'] = amount
                subject_data[code][business_type]['area'] = area
                subject_data[code][business_type]['saleable'] = saleable

        # 构建模式一数据
        all_business_types = business_types + ['汇总']
        mode1_data = {}

        for subject in subject_hierarchy:
            code = subject['code']
            if code not in subject_data:
                continue

            mode1_data[code] = {}
            for bt in all_business_types:
                if bt in subject_data[code]:
                    amount = subject_data[code][bt].get('amount', 0)
                    area = subject_data[code][bt].get('area', 0) or area_info.get(bt, {}).get('total_area', 1)
                    saleable = subject_data[code][bt].get('saleable', 0) or area_info.get(bt, {}).get('saleable_area', 1)

                    cost_per_area = amount / area if area > 0 else 0
                    cost_per_saleable = amount / saleable if saleable > 0 else 0

                    mode1_data[code][bt] = {
                        '含税金额': round(amount, 2),
                        '建筑单方': round(cost_per_area, 2),
                        '可售单方': round(cost_per_saleable, 2) if saleable > 0 else 0
                    }

        # 构建模式二数据
        mode2_data = {}

        for subject in subject_hierarchy:
            code = subject['code']
            if code not in subject_data:
                continue

            mode2_data[code] = {
                '造价成本': {},
                '建筑单方': {},
                '可售单方': {}
            }

            for bt in all_business_types:
                if bt in subject_data[code]:
                    amount = subject_data[code][bt].get('amount', 0)
                    area = subject_data[code][bt].get('area', 0) or area_info.get(bt, {}).get('total_area', 1)
                    saleable = subject_data[code][bt].get('saleable', 0) or area_info.get(bt, {}).get('saleable_area', 1)

                    cost_per_area = amount / area if area > 0 else 0
                    cost_per_saleable = amount / saleable if saleable > 0 else 0

                    mode2_data[code]['造价成本'][bt] = round(amount, 2)
                    mode2_data[code]['建筑单方'][bt] = round(cost_per_area, 2)
                    mode2_data[code]['可售单方'][bt] = round(cost_per_saleable, 2) if saleable > 0 else 0

            # 计算平均值（仅模式二）
            if len(business_types) > 0:
                avg_area_cost = sum(mode2_data[code]['建筑单方'].get(bt, 0) for bt in business_types) / len(business_types)
                avg_saleable_cost = sum(mode2_data[code]['可售单方'].get(bt, 0) for bt in business_types if mode2_data[code]['可售单方'].get(bt, 0) > 0) / max(len([bt for bt in business_types if mode2_data[code]['可售单方'].get(bt, 0) > 0]), 1)

                mode2_data[code]['建筑单方']['平均值'] = round(avg_area_cost, 2)
                mode2_data[code]['可售单方']['平均值'] = round(avg_saleable_cost, 2)

        if display_mode == 'mode1':
            return CostSummaryResponse(
                display_mode='mode1',
                summary=CostSummaryMode1Data(
                    business_types=all_business_types,
                    area_info=area_info,
                    data=mode1_data
                )
            ).model_dump()
        else:
            return CostSummaryResponse(
                display_mode='mode2',
                summary=CostSummaryMode2Data(
                    business_types=all_business_types,
                    data=mode2_data
                )
            ).model_dump()

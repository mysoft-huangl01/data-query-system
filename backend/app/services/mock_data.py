"""
Mock Data Service
自动生成模拟造价指标数据
"""
import logging
import random
from datetime import datetime

logger = logging.getLogger(__name__)


class MockDataService:
    """
    模拟数据服务
    用于自动初始化系统数据
    """

    # 项目名称前缀
    PROJECT_PREFIXES = ['锦绣', '龙湖', '万科', '碧桂园', '保利', '恒大', '中海', '华润', '绿城', '融创',
                        '东航', '南航', '国航', '中建', '中铁', '绿地', '金地', '招商', '远洋', '金茂']
    PROJECT_SUFFIXES = ['花园', '公馆', '湾', '府', '苑', '里', '壹号院', '广场', '中心', '国际', '大厦', '城']

    # 业态类型
    BUSINESS_TYPES = ['高层', '别墅', '商业', '办公', '洋房', '小高层']

    # 结构形式
    STRUCTURE_TYPES = ['框架结构', '框剪结构', '剪力墙结构', '钢结构', '框架-核心筒']

    # 基础类型
    FOUNDATION_TYPES = ['筏板基础', '独立基础', '桩基础', '条形基础', '箱形基础']

    # 荷载选项
    LOAD_OPTIONS = ['2.0kPa', '2.5kPa', '3.0kPa', '3.5kPa', '4.0kPa']

    # 柱网选项
    COLUMN_GRID_OPTIONS = ['6m×6m', '7.2m×7.2m', '8m×8m', '8.4m×8.4m', '9m×9m']

    # 有无地下室选项
    HAS_BASEMENT_OPTIONS = ['有地下室', '无地下室']

    # 项目状态选项
    PROJECT_STATUS_OPTIONS = ['未锁定', '已锁定']

    @staticmethod
    def generate_projects():
        """
        生成项目数据（包含项目名称和业态）

        Returns:
            项目列表
        """
        projects = []

        configs = [
            {
                'business_type': '高层',
                'count': 6,  # 每个业态生成6个项目
                'area_range': (30000, 80000),
                'floor_height_range': (2.9, 3.2),
                'structure_types': ['框架结构', '框剪结构', '剪力墙结构'],
                'foundation_types': ['筏板基础', '桩基础'],
                'floor_count_range': (18, 33),
                'planning_height_range': (54, 99),
                'basement_ratio': 0.7  # 70%有地下室
            },
            {
                'business_type': '别墅',
                'count': 5,
                'area_range': (5000, 15000),
                'floor_height_range': (3.0, 3.6),
                'structure_types': ['框架结构', '剪力墙结构'],
                'foundation_types': ['独立基础', '条形基础'],
                'floor_count_range': (3, 5),
                'planning_height_range': (9, 18),
                'basement_ratio': 0.3  # 30%有地下室
            },
            {
                'business_type': '商业',
                'count': 6,
                'area_range': (20000, 60000),
                'floor_height_range': (4.5, 5.5),
                'structure_types': ['框架结构', '钢结构', '框架-核心筒'],
                'foundation_types': ['筏板基础', '桩基础'],
                'floor_count_range': (4, 12),
                'planning_height_range': (18, 66),
                'basement_ratio': 0.8  # 80%有地下室
            },
            {
                'business_type': '办公',
                'count': 5,
                'area_range': (25000, 70000),
                'floor_height_range': (3.8, 4.5),
                'structure_types': ['框架结构', '框剪结构', '框架-核心筒'],
                'foundation_types': ['筏板基础', '桩基础'],
                'floor_count_range': (15, 35),
                'planning_height_range': (57, 157),
                'basement_ratio': 0.75  # 75%有地下室
            },
            {
                'business_type': '洋房',
                'count': 5,
                'area_range': (8000, 20000),
                'floor_height_range': (3.0, 3.3),
                'structure_types': ['框架结构', '框剪结构'],
                'foundation_types': ['筏板基础', '独立基础'],
                'floor_count_range': (6, 11),
                'planning_height_range': (18, 36),
                'basement_ratio': 0.4  # 40%有地下室
            },
            {
                'business_type': '小高层',
                'count': 6,
                'area_range': (15000, 40000),
                'floor_height_range': (2.8, 3.0),
                'structure_types': ['框架结构', '框剪结构', '剪力墙结构'],
                'foundation_types': ['筏板基础', '桩基础'],
                'floor_count_range': (11, 18),
                'planning_height_range': (33, 54),
                'basement_ratio': 0.6  # 60%有地下室
            }
        ]

        project_id = 0
        for config in configs:
            for i in range(config['count']):
                # 生成项目名称
                prefix = random.choice(MockDataService.PROJECT_PREFIXES)
                suffix = random.choice(MockDataService.PROJECT_SUFFIXES)
                project_number = random.randint(1, 9)

                # 生成完整项目名称
                project_name = f"{prefix}{config['business_type']}{suffix}{project_number}期"

                # 生成总建筑面积
                total_area = random.randint(*config['area_range'])
                # 生成可售面积（总建筑面积的80-90%）
                saleable_area = round(total_area * random.uniform(0.80, 0.90), 2)

                # 生成项目版本
                project_version = f"V{datetime.now().strftime('%Y%m%d')}"

                projects.append({
                    'project_name': project_name,
                    'business_name': config['business_type'],
                    'area': random.randint(*config['area_range']),
                    'structure_type': random.choice(config['structure_types']),
                    'foundation_type': random.choice(config['foundation_types']),
                    'floor_height': round(random.uniform(*config['floor_height_range']), 1),
                    'floor_count': random.randint(*config['floor_count_range']),
                    'planning_height': round(random.uniform(*config['planning_height_range']), 1),
                    'load': random.choice(MockDataService.LOAD_OPTIONS),
                    'column_grid': random.choice(MockDataService.COLUMN_GRID_OPTIONS),
                    'has_basement': random.choice(MockDataService.HAS_BASEMENT_OPTIONS) if random.random() < config['basement_ratio'] else '无地下室',
                    # 新增字段
                    'total_area': total_area,
                    'saleable_area': saleable_area,
                    'project_version': project_version,
                    'project_status': random.choice(MockDataService.PROJECT_STATUS_OPTIONS)
                })
                project_id += 1

        return projects

    @staticmethod
    def generate_indicators(projects):
        """
        生成指标数据

        Args:
            projects: 项目列表

        Returns:
            (指标列表, 包含新字段的项目列表)
        """
        indicators = []

        # 用于存储每个项目的成本汇总
        project_costs = {}  # {project_name: total_cost}

        # 土石方及基础工程指标配置
        earthwork_indicators = [
            {
                'name': '基坑围护',
                'type': '建筑单方',
                'value_range': (80, 250),
                'unit': '元/m²'
            },
            {
                'name': '桩基工程',
                'type': '建筑单方',
                'value_range': (100, 350),
                'unit': '元/m²'
            },
            {
                'name': '土石方工程',
                'type': '建筑单方',
                'value_range': (30, 120),
                'unit': '元/m²'
            }
        ]

        # 结构工程指标配置
        structure_indicators = [
            {
                'name': '钢筋',
                'types': [
                    {'type': '含量', 'value_range': (40, 75), 'unit': 'kg/m²'},
                    {'type': '单价', 'value_range': (3800, 5200), 'unit': '元/t'},
                    {'type': '单方', 'value_range': (180, 350), 'unit': '元/m²'}
                ]
            },
            {
                'name': '混凝土',
                'types': [
                    {'type': '含量', 'value_range': (0.30, 0.65), 'unit': 'm³/m²'},
                    {'type': '单价', 'value_range': (350, 520), 'unit': '元/m³'},
                    {'type': '单方', 'value_range': (130, 280), 'unit': '元/m²'}
                ]
            },
            {
                'name': '模板',
                'types': [
                    {'type': '含量', 'value_range': (2.5, 4.5), 'unit': 'm²/m²'},
                    {'type': '单价', 'value_range': (65, 95), 'unit': '元/m²'},
                    {'type': '单方', 'value_range': (180, 380), 'unit': '元/m²'}
                ]
            },
            {
                'name': '钢结构',
                'types': [
                    {'type': '含量', 'value_range': (5, 30), 'unit': 'kg/m²'},
                    {'type': '单价', 'value_range': (5800, 8200), 'unit': '元/t'},
                    {'type': '单方', 'value_range': (35, 220), 'unit': '元/m²'}
                ]
            }
        ]

        # 建筑工程指标配置
        building_indicators = [
            {'name': '屋面及防水', 'type': '单方', 'value_range': (80, 180), 'unit': '元/m²'},
            {'name': '外墙面', 'type': '单方', 'value_range': (60, 200), 'unit': '元/m²'},
            {'name': '地坪', 'type': '单方', 'value_range': (35, 120), 'unit': '元/m²'},
            {'name': '砌筑工程', 'type': '单方', 'value_range': (80, 180), 'unit': '元/m²'},
            {'name': '大门', 'type': '单方', 'value_range': (8, 35), 'unit': '元/m²'},
            {'name': '内墙面', 'type': '单方', 'value_range': (45, 150), 'unit': '元/m²'},
            {'name': '天棚', 'type': '单方', 'value_range': (35, 120), 'unit': '元/m²'},
            {'name': '门窗工程', 'type': '单方', 'value_range': (120, 350), 'unit': '元/m²'},
            {'name': '雨棚', 'type': '单方', 'value_range': (5, 25), 'unit': '元/m²'},
            {'name': '栏杆', 'type': '单方', 'value_range': (15, 60), 'unit': '元/m²'}
        ]

        # 为每个项目生成指标
        for project in projects:
            business_id = project['business_name']  # 使用业态名称作为临时business_id
            business_type = project['business_name']

            # 根据业态类型调整数值
            base_multiplier = 1.0
            if business_type == '别墅':
                base_multiplier = 1.3
            elif business_type == '高层':
                base_multiplier = 0.95
            elif business_type == '商业':
                base_multiplier = 1.15
            elif business_type == '办公':
                base_multiplier = 0.9

            # 土石方及基础工程
            for indicator in earthwork_indicators:
                value = random.uniform(*indicator['value_range']) * base_multiplier

                indicators.append({
                    'business_id': business_id,
                    'professional_type': '土石方及基础工程',
                    'indicator_name': indicator['name'],
                    'indicator_type': indicator['type'],
                    'indicator_value': round(value, 2)
                })

            # 结构工程
            for indicator in structure_indicators:
                for type_config in indicator['types']:
                    # 不同项目的微小差异
                    project_variation = random.uniform(0.9, 1.1)
                    value = random.uniform(*type_config['value_range']) * base_multiplier * project_variation

                    indicators.append({
                        'business_id': business_id,
                        'professional_type': '结构工程',
                        'indicator_name': indicator['name'],
                        'indicator_type': type_config['type'],
                        'indicator_value': round(value, 2)
                    })

            # 建筑工程
            for indicator in building_indicators:
                # 不同项目的微小差异
                project_variation = random.uniform(0.85, 1.15)
                value = random.uniform(*indicator['value_range']) * base_multiplier * project_variation

                indicators.append({
                    'business_id': business_id,
                    'professional_type': '建筑工程',
                    'indicator_name': indicator['name'],
                    'indicator_type': indicator['type'],
                    'indicator_value': round(value, 2)
                })

            # 计算该项目的总费用（汇总所有单方和建筑单方类型的指标 × 建筑面积）
            total_cost = 0
            project_area = project.get('total_area', 0) or project.get('area', 0)

            for ind in indicators:
                if ind['business_id'] == business_id and ind['indicator_type'] in ['单方', '建筑单方']:
                    total_cost += (ind['indicator_value'] or 0) * project_area

            project_costs[project['project_name']] = total_cost

        # 更新项目数据中的总费用和造价指标
        for project in projects:
            project_name = project['project_name']
            if project_name in project_costs:
                project['total_cost'] = round(project_costs[project_name], 2)
                # 造价指标 = 总费用 / 总建筑面积
                if project.get('total_area') and project['total_area'] > 0:
                    project['cost_index'] = round(project_costs[project_name] / project['total_area'], 2)
                else:
                    project['cost_index'] = 0

        return indicators, projects

    @classmethod
    def generate_all_data(cls):
        """
        生成所有模拟数据

        Returns:
            (项目列表, 指标列表)
        """
        logger.info("开始生成模拟数据...")

        # 生成项目数据（包含项目名称和业态）
        projects = cls.generate_projects()
        logger.info(f"生成 {len(projects)} 个项目")

        # 生成指标数据，同时更新项目中的总费用和造价指标
        indicators, projects = cls.generate_indicators(projects)
        logger.info(f"生成 {len(indicators)} 个指标")

        return projects, indicators

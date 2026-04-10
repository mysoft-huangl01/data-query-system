"""
Excel Parser Service
Handles Excel file validation and data parsing
"""
import pandas as pd
from typing import Dict, List, Tuple, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ExcelParser:
    """
    Excel 文件解析器
    """

    # 必需的列名
    REQUIRED_COLUMNS = [
        '专业工程', '业态/核算对象', '建筑面积', '结构形式',
        '基础类型', '层高', '指标名称', '指标类型', '指标值'
    ]

    # 专业工程配置（基于实际数据）
    PROFESSIONAL_ENGINEERING = {
        "土石方及基础工程": {
            "indicators": ["基坑围护", "桩基工程", "土石方工程"],
            "indicator_types": ["建筑单方"]
        },
        "结构工程": {
            "indicators": ["钢筋", "混凝土", "模板", "钢结构"],
            "indicator_types": ["含量", "单价", "单方"]
        },
        "建筑工程": {
            "indicators": [
                "屋面及防水", "外墙面", "地坪", "砌筑工程",
                "大门", "内墙面", "天棚", "门窗工程", "雨棚", "栏杆"
            ],
            "indicator_types": ["含量", "单价", "单方"]
        }
    }

    # 所有指标类型
    INDICATOR_TYPES = ["建筑单方", "含量", "单价", "单方"]

    def __init__(self):
        """初始化解析器"""
        self.required_columns = self.REQUIRED_COLUMNS

    def validate_file(self, file_path: str) -> Tuple[bool, Optional[str]]:
        """
        验证 Excel 文件格式

        Args:
            file_path: Excel 文件路径

        Returns:
            (是否有效, 错误信息)
        """
        try:
            # 读取第一行验证列名
            df = pd.read_excel(file_path, nrows=1)

            # 检查必需的列是否存在
            missing_columns = [
                col for col in self.required_columns
                if col not in df.columns
            ]

            if missing_columns:
                error_msg = f"Excel 文件缺少必需的列: {', '.join(missing_columns)}"
                logger.warning(error_msg)
                return False, error_msg

            logger.info(f"文件 {file_path} 验证通过")
            return True, None

        except Exception as e:
            error_msg = f"读取 Excel 文件失败: {str(e)}"
            logger.error(error_msg)
            return False, error_msg

    def parse_excel(self, file_path: str) -> Tuple[List[Dict], List[Dict], Dict]:
        """
        解析 Excel 文件

        Args:
            file_path: Excel 文件路径

        Returns:
            (业态列表, 指标列表, 统计信息)
        """
        try:
            # 读取 Excel 文件
            df = pd.read_excel(file_path)

            logger.info(f"读取到 {len(df)} 行数据")

            # 提取业态基础信息（按业态分组）
            business_types = self._extract_business_types(df)

            # 提取指标数据
            indicators = self._extract_indicators(df, business_types)

            # 生成统计信息
            stats = self._generate_stats(df, business_types, indicators)

            logger.info(f"解析完成: {stats['business_count']} 个业态, {stats['indicator_count']} 个指标")

            return business_types, indicators, stats

        except Exception as e:
            logger.error(f"解析 Excel 文件失败: {str(e)}")
            raise

    def _extract_business_types(self, df: pd.DataFrame) -> List[Dict]:
        """
        提取业态基础信息

        Args:
            df: DataFrame

        Returns:
            业态列表
        """
        business_types = []

        # 按业态分组
        business_groups = df.groupby('业态/核算对象')

        for business_name, group in business_groups:
            # 获取该业态的第一行数据
            first_row = group.iloc[0]

            business = {
                'business_name': str(business_name),
                'area': float(first_row.get('建筑面积', 0)) if pd.notna(first_row.get('建筑面积')) else None,
                'structure_type': str(first_row.get('结构形式', '')) if pd.notna(first_row.get('结构形式')) else None,
                'foundation_type': str(first_row.get('基础类型', '')) if pd.notna(first_row.get('基础类型')) else None,
                'floor_height': float(first_row.get('层高', 0)) if pd.notna(first_row.get('层高')) else None,
            }
            business_types.append(business)

        return business_types

    def _extract_indicators(
        self,
        df: pd.DataFrame,
        business_types: List[Dict]
    ) -> List[Dict]:
        """
        提取指标数据

        Args:
            df: DataFrame
            business_types: 业态列表

        Returns:
            指标列表
        """
        indicators = []

        # 创建业态名称集合（用于验证）
        business_names = {bt['business_name'] for bt in business_types}

        # 遍历每一行数据
        for _, row in df.iterrows():
            business_name = str(row['业态/核算对象'])

            # 验证业态是否存在
            if business_name not in business_names:
                logger.warning(f"未找到业态: {business_name}")
                continue

            # 提取指标值
            indicator_value = None
            if pd.notna(row.get('指标值')):
                try:
                    indicator_value = float(row['指标值'])
                except (ValueError, TypeError):
                    indicator_value = None

            # 使用业态名称作为临时 business_id（后续会在 cache_service 中转换为实际ID）
            indicator = {
                'business_id': business_name,  # 临时使用业态名称
                'professional_type': str(row['专业工程']),
                'indicator_name': str(row['指标名称']),
                'indicator_type': str(row['指标类型']),
                'indicator_value': indicator_value,
            }
            indicators.append(indicator)

        return indicators

    def _generate_stats(
        self,
        df: pd.DataFrame,
        business_types: List[Dict],
        indicators: List[Dict]
    ) -> Dict:
        """
        生成统计信息

        Args:
            df: DataFrame
            business_types: 业态列表
            indicators: 指标列表

        Returns:
            统计信息字典
        """
        # 统计专业工程类型
        professional_types = df['专业工程'].unique().tolist()

        # 统计指标类型
        indicator_types = df['指标类型'].unique().tolist()

        # 统计指标名称
        indicator_names = df['指标名称'].unique().tolist()

        stats = {
            'business_count': len(business_types),
            'indicator_count': len(indicators),
            'professional_types': professional_types,
            'indicator_types': indicator_types,
            'indicator_names': indicator_names,
            'total_rows': len(df)
        }

        return stats

    def get_professional_indicators(self, professional_type: str) -> List[str]:
        """
        获取指定专业工程的指标列表

        Args:
            professional_type: 专业工程类型

        Returns:
            指标名称列表
        """
        if professional_type in self.PROFESSIONAL_ENGINEERING:
            return self.PROFESSIONAL_ENGINEERING[professional_type]["indicators"]
        return []

    def get_professional_types(self) -> List[str]:
        """
        获取所有专业工程类型

        Returns:
            专业工程类型列表
        """
        return list(self.PROFESSIONAL_ENGINEERING.keys())

    def validate_indicator_type(self, professional_type: str, indicator_type: str) -> bool:
        """
        验证指标类型是否属于指定专业工程

        Args:
            professional_type: 专业工程类型
            indicator_type: 指标类型

        Returns:
            是否有效
        """
        if professional_type in self.PROFESSIONAL_ENGINEERING:
            valid_types = self.PROFESSIONAL_ENGINEERING[professional_type]["indicator_types"]
            return indicator_type in valid_types
        return False

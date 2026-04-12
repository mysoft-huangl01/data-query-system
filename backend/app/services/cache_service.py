"""
SQLite Cache Service
Handles database operations for caching imported data
"""
from sqlalchemy.orm import Session
from typing import List, Dict
from app.models.database import SessionLocal
from app.models.models import BusinessType, CostIndicator
from app.models.schemas import BusinessTypeCreate, CostIndicatorCreate
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CacheService:
    """
    SQLite 缓存服务
    """

    def __init__(self):
        """初始化缓存服务"""
        self.get_session = SessionLocal

    def get_db_session(self) -> Session:
        """
        获取数据库会话

        Returns:
            数据库会话
        """
        return self.get_session()

    def clear_cache(self) -> Dict[str, int]:
        """
        清空缓存

        Returns:
            删除的记录数
        """
        session = self.get_db_session()
        try:
            # 删除所有指标（会级联删除）
            indicator_count = session.query(CostIndicator).count()
            session.query(CostIndicator).delete()

            # 删除所有业态
            business_count = session.query(BusinessType).count()
            session.query(BusinessType).delete()

            session.commit()

            logger.info(f"清空缓存: {business_count} 个业态, {indicator_count} 个指标")

            return {
                'business_count': business_count,
                'indicator_count': indicator_count
            }

        except Exception as e:
            session.rollback()
            logger.error(f"清空缓存失败: {str(e)}")
            raise
        finally:
            session.close()

    def bulk_insert_business_types(self, business_data: List[Dict]) -> int:
        """
        批量插入业态数据

        Args:
            business_data: 业态数据列表

        Returns:
            插入的记录数
        """
        if not business_data:
            return 0

        session = self.get_db_session()
        try:
            # 创建业态对象
            business_objects = [
                BusinessType(**data) for data in business_data
            ]

            # 批量插入
            session.bulk_save_objects(business_objects, return_defaults=True)
            session.commit()

            # 获取插入的记录数和生成的ID
            inserted_count = len(business_objects)

            # 更新原始数据中的ID（用于后续关联指标）
            for idx, obj in enumerate(business_objects):
                business_data[idx]['id'] = obj.id

            logger.info(f"批量插入业态数据: {inserted_count} 条")

            return inserted_count

        except Exception as e:
            session.rollback()
            logger.error(f"批量插入业态数据失败: {str(e)}")
            raise
        finally:
            session.close()

    def bulk_insert_indicators(self, indicator_data: List[Dict]) -> int:
        """
        批量插入指标数据

        Args:
            indicator_data: 指标数据列表

        Returns:
            插入的记录数
        """
        if not indicator_data:
            return 0

        session = self.get_db_session()
        try:
            # 创建指标对象
            indicator_objects = [
                CostIndicator(**data) for data in indicator_data
            ]

            # 批量插入
            session.bulk_save_objects(indicator_objects)
            session.commit()

            inserted_count = len(indicator_objects)

            logger.info(f"批量插入指标数据: {inserted_count} 条")

            return inserted_count

        except Exception as e:
            session.rollback()
            logger.error(f"批量插入指标数据失败: {str(e)}")
            raise
        finally:
            session.close()

    def import_data(
        self,
        business_data: List[Dict],
        indicator_data: List[Dict]
    ) -> Dict[str, int]:
        """
        导入数据（清空旧数据并插入新数据）

        Args:
            business_data: 业态数据列表
            indicator_data: 指标数据列表（使用业态名称作为临时 business_id）

        Returns:
            导入统计信息
        """
        # 清空旧数据
        self.clear_cache()

        # 插入业态数据（会更新 business_data 中的 ID）
        business_count = self.bulk_insert_business_types(business_data)

        # 创建业态名称到数据库ID的映射
        business_name_to_id = {
            bt['business_name']: bt['id']
            for bt in business_data
        }

        # 更新指标数据中的 business_id（从业态名称转换为数据库ID）
        for indicator in indicator_data:
            business_name = indicator.get('business_id')  # 这里存储的是业态名称
            if isinstance(business_name, str):
                actual_id = business_name_to_id.get(business_name)
                if actual_id is not None:
                    indicator['business_id'] = actual_id

        # 插入指标数据
        indicator_count = self.bulk_insert_indicators(indicator_data)

        return {
            'business_count': business_count,
            'indicator_count': indicator_count
        }

    def get_cache_stats(self) -> Dict[str, int]:
        """
        获取缓存统计信息

        Returns:
            统计信息
        """
        session = self.get_db_session()
        try:
            business_count = session.query(BusinessType).count()
            indicator_count = session.query(CostIndicator).count()

            return {
                'business_count': business_count,
                'indicator_count': indicator_count
            }

        finally:
            session.close()

    def is_empty(self) -> bool:
        """
        检查缓存是否为空

        Returns:
            是否为空
        """
        stats = self.get_cache_stats()
        return stats['business_count'] == 0 or stats['indicator_count'] == 0

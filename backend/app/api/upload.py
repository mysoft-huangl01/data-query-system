"""
Upload API
Handles Excel file upload and data import
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import os
import shutil
from pathlib import Path
from app.services.excel_parser import ExcelParser
from app.services.cache_service import CacheService
from app.models.schemas import UploadResponse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/upload", tags=["上传"])

# 上传目录
UPLOAD_DIR = Path(__file__).parent.parent.parent / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/excel", response_model=UploadResponse)
async def upload_excel(file: UploadFile = File(...)):
    """
    上传并解析 Excel 文件

    Args:
        file: 上传的 Excel 文件

    Returns:
        上传响应（包含导入统计信息）

    Raises:
        HTTPException: 文件格式错误或解析失败
    """
    # 验证文件扩展名
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="只支持 .xlsx 或 .xls 格式的 Excel 文件")

    # 保存文件
    file_path = UPLOAD_DIR / file.filename
    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        logger.info(f"文件已保存: {file_path}")

    except Exception as e:
        logger.error(f"保存文件失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"保存文件失败: {str(e)}")

    # 解析 Excel 文件
    parser = ExcelParser()

    # 验证文件格式
    is_valid, error_msg = parser.validate_file(str(file_path))
    if not is_valid:
        # 删除无效文件
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=error_msg)

    # 解析数据
    try:
        business_data, indicator_data, stats = parser.parse_excel(str(file_path))

        logger.info(f"解析成功: {stats}")

    except Exception as e:
        logger.error(f"解析 Excel 文件失败: {str(e)}")
        # 删除无效文件
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"解析 Excel 文件失败: {str(e)}")

    # 导入数据库
    try:
        cache_service = CacheService()
        import_stats = cache_service.import_data(business_data, indicator_data)

        logger.info(f"导入成功: {import_stats}")

    except Exception as e:
        logger.error(f"导入数据库失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"导入数据库失败: {str(e)}")

    # 返回成功响应
    return UploadResponse(
        message="数据导入成功",
        business_count=import_stats['business_count'],
        indicator_count=import_stats['indicator_count']
    )


@router.delete("/cache")
async def clear_cache():
    """
    清空缓存数据

    Returns:
        清空统计信息
    """
    try:
        cache_service = CacheService()
        stats = cache_service.clear_cache()

        return {
            "message": "缓存已清空",
            "business_count": stats['business_count'],
            "indicator_count": stats['indicator_count']
        }

    except Exception as e:
        logger.error(f"清空缓存失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"清空缓存失败: {str(e)}")


@router.get("/stats")
async def get_cache_stats():
    """
    获取缓存统计信息

    Returns:
        缓存统计信息
    """
    try:
        cache_service = CacheService()
        stats = cache_service.get_cache_stats()

        return stats

    except Exception as e:
        logger.error(f"获取缓存统计失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取缓存统计失败: {str(e)}")


@router.post("/mock-data", response_model=UploadResponse)
async def generate_mock_data():
    """
    生成模拟数据

    自动生成模拟造价指标数据并导入数据库。

    Returns:
        生成数据统计信息
    """
    from app.services.mock_data import MockDataService

    try:
        logger.info("开始生成模拟数据...")

        # 生成模拟数据
        business_data, indicator_data = MockDataService.generate_all_data()

        # 导入数据库
        cache_service = CacheService()
        stats = cache_service.import_data(business_data, indicator_data)

        logger.info(f"模拟数据生成完成: {stats}")

        return UploadResponse(
            message="模拟数据生成成功",
            business_count=stats['business_count'],
            indicator_count=stats['indicator_count']
        )

    except Exception as e:
        logger.error(f"生成模拟数据失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"生成模拟数据失败: {str(e)}")

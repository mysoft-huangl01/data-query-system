"""
FastAPI Application Entry Point
"""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.models.database import init_db
import uvicorn

# Create FastAPI application
app = FastAPI(
    title="造价指标数据台账 API",
    description="提供造价指标数据的查询、导入和导出功能",
    version="1.0.0"
)

API_ROUTE_PREFIX = "" if os.getenv("VERCEL") else "/api"
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3000",
    "https://data-query-system.vercel.app",
]


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Startup event - Initialize database
@app.on_event("startup")
async def startup_event():
    """Initialize database and load mock data on startup"""
    # Initialize database tables
    init_db()

    # Check if database is empty and initialize mock data
    from app.services.cache_service import CacheService
    from app.services.mock_data import MockDataService
    import logging

    logger = logging.getLogger(__name__)
    cache_service = CacheService()

    # Check if database is empty
    if cache_service.is_empty():
        logger.info("数据库为空，正在自动初始化模拟数据...")

        # Generate mock data
        business_data, indicator_data = MockDataService.generate_all_data()

        # Import to database
        try:
            stats = cache_service.import_data(business_data, indicator_data)
            logger.info(f"模拟数据初始化完成: {stats['business_count']} 个业态, {stats['indicator_count']} 个指标")
        except Exception as e:
            logger.error(f"模拟数据初始化失败: {str(e)}")
    else:
        stats = cache_service.get_cache_stats()
        logger.info(f"数据库已存在数据: {stats['business_count']} 个业态, {stats['indicator_count']} 个指标")


# Health check endpoint
@app.get("/", tags=["Health"])
async def root():
    """根路径 - API 信息"""
    return {
        "message": "造价指标数据台账 API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "service": "cost-indicator-ledger"
    }


# Include API routers
from app.api import upload, query

app.include_router(upload.router, prefix=API_ROUTE_PREFIX)
app.include_router(query.router, prefix=API_ROUTE_PREFIX)


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

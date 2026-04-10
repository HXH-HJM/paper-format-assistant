"""
FastAPI 主应用
原文档保护机制演示
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import UPLOADS_DIR, OUTPUTS_DIR
from app.routers import upload, download
from app.routers import format as format_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    print("应用启动中...")
    
    # 确保存储目录存在
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    
    print("存储目录初始化完成")
    
    yield
    
    # 关闭时执行
    print("应用关闭")


# 创建 FastAPI 应用
app = FastAPI(
    title="论文格式助手 API",
    description="""
    ## 核心功能
    
    - 📤 上传原文档（绝对不修改）
    - 🎨 论文格式规范化
    - 📥 下载格式化后的文档
    
    ## 原文档保护机制
    
    所有上传的原文档都会被保存在 `uploads/` 目录中，
    格式化操作仅在内存中进行，不会修改或覆盖原文件。
    """,
    version="1.0.0",
    lifespan=lifespan
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(upload.router, prefix="/api", tags=["文件上传"])
app.include_router(format_router.router, prefix="/api", tags=["文档格式化"])
app.include_router(download.router, prefix="/api", tags=["文件下载"])


@app.get("/", tags=["首页"])
async def root():
    """首页"""
    return {
        "message": "论文格式助手 API",
        "version": "1.0.0",
        "docs": "/docs",
        "原理说明": "原文档上传后保存在 uploads/ 目录，格式化后文档保存到 outputs/ 目录"
    }


@app.get("/health", tags=["健康检查"])
async def health_check():
    """健康检查"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

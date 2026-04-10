"""
文件上传路由
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Header
from typing import Optional

from app.services.file_storage import file_storage
from app.models import DocumentInfo

router = APIRouter()


@router.post("/upload", response_model=DocumentInfo)
async def upload_document(
    file: UploadFile = File(...),
    user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """
    上传原文档
    
    ⚠️ 原文档上传后将被保存在 uploads/ 目录，绝对不会修改
    
    Returns:
        DocumentInfo: 包含文件ID和存储路径的信息
    """
    try:
        # 保存原文档
        file_id, file_path = await file_storage.save_original_document(
            file=file,
            user_id=user_id
        )
        
        # 获取文件大小
        file_size = file_storage.get_file_size(file_path)
        
        return DocumentInfo(
            file_id=file_id,
            original_filename=file.filename,
            file_path=file_path,
            file_size=file_size
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件上传失败: {str(e)}")


@router.get("/original/{file_id}")
async def get_original_document(
    file_id: str,
    user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """
    获取原文档信息
    
    ⚠️ 注意：原文档只提供读取，不提供修改或删除
    """
    file_path = file_storage.get_original_path(file_id, user_id)
    
    if not file_path:
        raise HTTPException(status_code=404, detail="原文档不存在")
    
    file_size = file_storage.get_file_size(file_path)
    
    return {
        "file_id": file_id,
        "file_path": file_path,
        "file_size": file_size,
        "note": "原文档已保存，格式化操作不会影响此文件"
    }

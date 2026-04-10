"""
文件下载路由
"""

from fastapi import APIRouter, HTTPException, Header
from fastapi.responses import FileResponse
from typing import Optional

from app.services.file_storage import file_storage

router = APIRouter()


@router.get("/download/original/{file_id}")
async def download_original_document(
    file_id: str,
    user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """
    下载原文档
    
    ⚠️ 原文档只能下载，不能修改或删除
    """
    file_path = file_storage.get_original_path(file_id, user_id)
    
    if not file_path:
        raise HTTPException(status_code=404, detail="原文档不存在")
    
    return FileResponse(
        path=file_path,
        filename=f"原文档_{file_id}.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )


@router.get("/download/formatted/{output_id}")
async def download_formatted_document(
    output_id: str,
    user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """
    下载格式化后的文档
    """
    file_path = file_storage.get_formatted_path(output_id, user_id)
    
    if not file_path:
        raise HTTPException(status_code=404, detail="格式化文档不存在")
    
    return FileResponse(
        path=file_path,
        filename=f"格式化文档_{output_id}.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )


@router.get("/preview/original/{file_id}")
async def preview_original_document(
    file_id: str,
    user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """
    预览原文档
    
    返回文档信息用于前端预览
    ⚠️ 不会修改任何文件
    """
    file_path = file_storage.get_original_path(file_id, user_id)
    
    if not file_path:
        raise HTTPException(status_code=404, detail="原文档不存在")
    
    file_size = file_storage.get_file_size(file_path)
    
    return {
        "file_id": file_id,
        "file_path": file_path,
        "file_size": file_size,
        "type": "original",
        "note": "原文档预览"
    }


@router.get("/preview/formatted/{output_id}")
async def preview_formatted_document(
    output_id: str,
    user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """
    预览格式化后的文档
    """
    file_path = file_storage.get_formatted_path(output_id, user_id)
    
    if not file_path:
        raise HTTPException(status_code=404, detail="格式化文档不存在")
    
    file_size = file_storage.get_file_size(file_path)
    
    return {
        "file_id": output_id,
        "file_path": file_path,
        "file_size": file_size,
        "type": "formatted",
        "note": "格式化文档预览"
    }

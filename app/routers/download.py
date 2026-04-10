"""
文件下载 & 预览路由
"""

from fastapi import APIRouter, HTTPException, Header
from fastapi.responses import FileResponse, Response
from typing import Optional
from pathlib import Path

from app.services.file_storage import file_storage

router = APIRouter()

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


# ────────────────────────────────────────────────
#  下载接口
# ────────────────────────────────────────────────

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

    original_name = Path(file_path).name
    return FileResponse(
        path=file_path,
        filename=f"原文档_{original_name}",
        media_type=DOCX_MIME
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
        media_type=DOCX_MIME
    )


# ────────────────────────────────────────────────
#  预览接口（返回文件二进制流，供前端 docx-preview 渲染）
# ────────────────────────────────────────────────

@router.get("/preview/original/{file_id}")
async def preview_original_document(
    file_id: str,
    user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """
    返回原文档二进制内容，供前端 docx-preview 渲染

    ⚠️ 只读，不修改任何文件
    """
    file_path = file_storage.get_original_path(file_id, user_id)

    if not file_path:
        raise HTTPException(status_code=404, detail="原文档不存在")

    content = Path(file_path).read_bytes()
    return Response(
        content=content,
        media_type=DOCX_MIME,
        headers={
            "Content-Disposition": f"inline; filename=original_{file_id}.docx",
            "X-File-Type": "original",
            "X-File-Id": file_id,
        }
    )


@router.get("/preview/formatted/{output_id}")
async def preview_formatted_document(
    output_id: str,
    user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """
    返回格式化后文档二进制内容，供前端 docx-preview 渲染
    """
    file_path = file_storage.get_formatted_path(output_id, user_id)

    if not file_path:
        raise HTTPException(status_code=404, detail="格式化文档不存在")

    content = Path(file_path).read_bytes()
    return Response(
        content=content,
        media_type=DOCX_MIME,
        headers={
            "Content-Disposition": f"inline; filename=formatted_{output_id}.docx",
            "X-File-Type": "formatted",
            "X-File-Id": output_id,
        }
    )

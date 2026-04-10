"""
文件存储服务
核心原则：原文档只保存不修改，格式化结果保存到独立目录
"""

import uuid
import shutil
from pathlib import Path
from typing import Optional, Tuple
from fastapi import UploadFile

from app.config import UPLOADS_DIR, OUTPUTS_DIR, ALLOWED_EXTENSIONS, MAX_FILE_SIZE


class FileStorageService:
    """
    文件存储服务
    
    设计原则：
    1. 原文档保存到 uploads/ 目录，文件名使用 UUID 避免冲突
    2. 原文档内容绝对不修改、不覆盖
    3. 格式化结果保存到 outputs/ 目录
    4. 所有文件路径通过数据库/内存映射管理，不直接暴露给用户
    """
    
    @staticmethod
    def generate_file_id() -> str:
        """生成唯一文件ID"""
        return str(uuid.uuid4())
    
    @staticmethod
    def validate_extension(filename: str) -> bool:
        """验证文件扩展名"""
        return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS
    
    @staticmethod
    def get_extension(filename: str) -> str:
        """获取文件扩展名"""
        return Path(filename).suffix.lower()
    
    @classmethod
    async def save_original_document(
        cls,
        file: UploadFile,
        user_id: Optional[str] = None
    ) -> Tuple[str, str]:
        """
        保存原文档
        
        ⚠️ 核心功能：只保存，不修改任何内容
        
        Args:
            file: 上传的文件对象
            user_id: 用户ID（可选，用于子目录隔离）
        
        Returns:
            Tuple[file_id, file_path]  # 返回文件ID和保存路径
        """
        # 验证文件类型
        if not cls.validate_extension(file.filename):
            raise ValueError(f"不支持的文件类型，仅支持: {ALLOWED_EXTENSIONS}")
        
        # 生成唯一ID
        file_id = cls.generate_file_id()
        
        # 确定保存目录
        if user_id:
            save_dir = UPLOADS_DIR / user_id / "original"
        else:
            save_dir = UPLOADS_DIR / "anonymous"
        
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # 构建保存路径（原文档保留原扩展名）
        extension = cls.get_extension(file.filename)
        save_path = save_dir / f"{file_id}{extension}"
        
        # 读取文件内容并保存（绝对不修改）
        content = await file.read()
        
        # 检查文件大小
        if len(content) > MAX_FILE_SIZE:
            raise ValueError(f"文件大小超过限制({MAX_FILE_SIZE / 1024 / 1024}MB)")
        
        # 写入磁盘
        with open(save_path, "wb") as f:
            f.write(content)
        
        return file_id, str(save_path)
    
    @classmethod
    def get_original_path(cls, file_id: str, user_id: Optional[str] = None) -> Optional[str]:
        """
        获取原文档路径
        
        Args:
            file_id: 文件ID
            user_id: 用户ID
        
        Returns:
            文件路径，如果不存在返回 None
        """
        # 搜索所有可能的路径
        search_dirs = []
        if user_id:
            search_dirs.append(UPLOADS_DIR / user_id / "original")
            search_dirs.append(UPLOADS_DIR / user_id)
        search_dirs.append(UPLOADS_DIR / "anonymous")
        search_dirs.append(UPLOADS_DIR)
        
        for search_dir in search_dirs:
            if not search_dir.exists():
                continue
            
            # 查找匹配的文件
            for ext in ALLOWED_EXTENSIONS:
                test_path = search_dir / f"{file_id}{ext}"
                if test_path.exists():
                    return str(test_path)
        
        return None
    
    @classmethod
    def save_formatted_document(
        cls,
        file_id: str,
        content: bytes,
        user_id: Optional[str] = None
    ) -> str:
        """
        保存格式化后的文档
        
        ⚠️ 核心功能：保存到独立的 outputs 目录
        
        Args:
            file_id: 原始文件的ID（用于关联）
            content: 格式化后的文档内容（bytes）
            user_id: 用户ID
        
        Returns:
            输出文件的ID
        """
        # 生成新的输出文件ID
        output_id = cls.generate_file_id()
        
        # 确定保存目录
        if user_id:
            save_dir = OUTPUTS_DIR / user_id / "formatted"
        else:
            save_dir = OUTPUTS_DIR / "anonymous"
        
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # 保存到新文件
        save_path = save_dir / f"{output_id}.docx"
        with open(save_path, "wb") as f:
            f.write(content)
        
        return output_id
    
    @classmethod
    def get_formatted_path(cls, output_id: str, user_id: Optional[str] = None) -> Optional[str]:
        """
        获取格式化后文档的路径
        """
        search_dirs = []
        if user_id:
            search_dirs.append(OUTPUTS_DIR / user_id / "formatted")
            search_dirs.append(OUTPUTS_DIR / user_id)
        search_dirs.append(OUTPUTS_DIR / "anonymous")
        search_dirs.append(OUTPUTS_DIR)
        
        for search_dir in search_dirs:
            if not search_dir.exists():
                continue
            
            test_path = search_dir / f"{output_id}.docx"
            if test_path.exists():
                return str(test_path)
        
        return None
    
    @classmethod
    def get_file_size(cls, file_path: str) -> int:
        """获取文件大小"""
        return Path(file_path).stat().st_size
    
    @classmethod
    def delete_file(cls, file_path: str) -> bool:
        """
        删除文件
        
        ⚠️ 注意：原文档不应该提供删除功能，此方法仅用于清理格式化结果
        """
        try:
            path = Path(file_path)
            if path.exists():
                path.unlink()
                return True
        except Exception:
            pass
        return False


# 全局实例
file_storage = FileStorageService()

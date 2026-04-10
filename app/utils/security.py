"""
安全工具函数
"""

import hashlib
import secrets
from typing import Tuple


def generate_secure_token(length: int = 32) -> str:
    """生成安全的随机令牌"""
    return secrets.token_urlsafe(length)


def calculate_file_hash(file_path: str) -> str:
    """计算文件的 MD5 哈希值（用于验证原文档完整性）"""
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def verify_file_integrity(file_path: str, expected_hash: str) -> bool:
    """验证文件完整性"""
    current_hash = calculate_file_hash(file_path)
    return current_hash == expected_hash


class DocumentProtection:
    """
    原文档保护器
    
    负责记录和验证原文档的完整性状态
    """
    
    def __init__(self):
        # 存储原文档的哈希值（用于验证未被修改）
        self._document_hashes: dict = {}
    
    def register_original(self, file_id: str, file_path: str):
        """注册原文档并记录哈希"""
        self._document_hashes[file_id] = {
            "path": file_path,
            "hash": calculate_file_hash(file_path)
        }
    
    def verify(self, file_id: str) -> bool:
        """验证原文档是否被修改"""
        if file_id not in self._document_hashes:
            return False
        info = self._document_hashes[file_id]
        return verify_file_integrity(info["path"], info["hash"])
    
    def get_original_path(self, file_id: str) -> str:
        """获取原文档路径"""
        return self._document_hashes.get(file_id, {}).get("path")


# 全局实例
document_protection = DocumentProtection()

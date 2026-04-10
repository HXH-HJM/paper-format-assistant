"""
配置文件
"""

import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

# 存储目录
UPLOADS_DIR = BASE_DIR / "uploads"      # 原文档存储目录
OUTPUTS_DIR = BASE_DIR / "outputs"       # 格式化结果存储目录

# 确保目录存在
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

# 文件大小限制 (50MB)
MAX_FILE_SIZE = 50 * 1024 * 1024

# 允许的文件类型
ALLOWED_EXTENSIONS = {".docx"}

# 格式化任务配置
TASK_TIMEOUT = 300  # 5分钟超时

# 用户存储配额 (MB)
USER_STORAGE_QUOTA = 500

"""
数据模型
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime


class TaskStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class FontRule(BaseModel):
    """字体规则"""
    font_name: str = "宋体"           # 字体名称
    font_size: float = 12.0           # 字号（小四=12磅）
    is_bold: bool = False
    is_italic: bool = False


class ParagraphRule(BaseModel):
    """段落规则"""
    line_spacing: float = 1.5         # 行距倍数
    first_line_indent: float = 2.0    # 首行缩进（字符数，0表示不缩进）
    alignment: str = "justify"        # 对齐方式: left/center/right/justify


class HeadingRule(BaseModel):
    """标题规则"""
    level: int = Field(ge=1, le=9)    # 标题级别 1-9
    font_name: str = "黑体"
    font_size: float = 16.0
    is_bold: bool = True
    alignment: Optional[str] = "left"   # 标题对齐方式
    space_before: Optional[float] = None  # 段前间距（磅）
    space_after: Optional[float] = None   # 段后间距（磅）


class FormatRules(BaseModel):
    """完整格式化规则"""
    font: FontRule = FontRule()
    paragraph: ParagraphRule = ParagraphRule()
    headings: List[HeadingRule] = Field(
        default_factory=lambda: [
            HeadingRule(level=1, font_name="黑体", font_size=16.0, is_bold=True,
                        alignment="center", space_before=24.0, space_after=12.0),
            HeadingRule(level=2, font_name="黑体", font_size=14.0, is_bold=True,
                        alignment="left", space_before=18.0, space_after=9.0),
            HeadingRule(level=3, font_name="黑体", font_size=12.0, is_bold=True,
                        alignment="left", space_before=12.0, space_after=6.0),
        ]
    )
    paper_size: str = "A4"
    margin_top: float = 2.54           # 上边距(cm)
    margin_bottom: float = 2.54
    margin_left: float = 3.17
    margin_right: float = 3.17


class DocumentInfo(BaseModel):
    """文档信息"""
    file_id: str                      # 唯一标识符
    original_filename: str             # 原文件名
    file_path: str                    # 文件路径
    file_size: int                    # 文件大小(bytes)
    uploaded_at: datetime = Field(default_factory=datetime.now)
    format_rules: Optional[FormatRules] = None


class TaskInfo(BaseModel):
    """任务信息"""
    task_id: str
    status: TaskStatus
    original_file_id: str              # 原文档ID
    output_file_id: Optional[str] = None  # 格式化后文件ID
    progress: int = 0                 # 进度 0-100
    created_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None

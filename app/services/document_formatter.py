"""
文档格式化服务
核心原则：在内存中处理文档，保存到新文件，不影响原文档
"""

from docx import Document
from docx.shared import Pt, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from typing import Dict, Any, List
import io

from app.models import FormatRules, FontRule, ParagraphRule, HeadingRule
from app.services.file_storage import file_storage


class DocumentFormatter:
    """
    文档格式化处理器
    
    ⚠️ 核心设计原则：
    1. 读取原文档（只读）
    2. 在内存中处理所有格式化操作
    3. 保存到新文件（outputs/ 目录）
    4. 原文档保持不变
    """
    
    def __init__(self, format_rules: FormatRules):
        self.rules = format_rules
        self.progress_callback = None
    
    def set_progress_callback(self, callback):
        """设置进度回调函数"""
        self.progress_callback = callback
    
    def _update_progress(self, progress: int):
        """更新进度"""
        if self.progress_callback:
            self.progress_callback(progress)
    
    def format_document(self, original_file_path: str) -> bytes:
        """
        格式化文档
        
        ⚠️ 关键点：
        - 原文档文件路径保持不变，读取后不修改原文件
        - 返回的是格式化后的 bytes 数据，需要调用方保存
        
        Args:
            original_file_path: 原文档路径（绝对不会被修改）
        
        Returns:
            格式化后的文档内容（bytes），可保存到新文件
        """
        # Step 1: 读取原文档到内存（只读操作，原文件不变）
        self._update_progress(10)
        doc = Document(original_file_path)
        
        # Step 2: 设置页面格式
        self._update_progress(20)
        self._apply_page_settings(doc)
        
        # Step 3: 应用字体规则
        self._update_progress(30)
        self._apply_font_rules(doc)
        
        # Step 4: 应用段落规则
        self._update_progress(50)
        self._apply_paragraph_rules(doc)
        
        # Step 5: 应用标题规则
        self._update_progress(70)
        self._apply_heading_rules(doc)
        
        # Step 6: 保存到内存缓冲区（不涉及磁盘操作）
        self._update_progress(90)
        output_buffer = io.BytesIO()
        doc.save(output_buffer)
        output_buffer.seek(0)
        
        self._update_progress(100)
        
        # 返回 bytes 数据（可以保存到任意位置）
        return output_buffer.getvalue()
    
    def _apply_page_settings(self, doc: Document):
        """设置页面格式"""
        # 获取文档的默认节（section）
        section = doc.sections[0]
        
        # 设置纸张大小（A4）
        if self.rules.paper_size.upper() == "A4":
            section.page_width = Cm(21)
            section.page_height = Cm(29.7)
        
        # 设置页边距
        section.top_margin = Cm(self.rules.margin_top)
        section.bottom_margin = Cm(self.rules.margin_bottom)
        section.left_margin = Cm(self.rules.margin_left)
        section.right_margin = Cm(self.rules.margin_right)
    
    def _apply_font_rules(self, doc: Document):
        """应用字体规则到所有段落"""
        font_rules = self.rules.font
        
        for paragraph in doc.paragraphs:
            for run in paragraph.runs:
                # 设置字体（针对中英文分别设置）
                run.font.name = font_rules.font_name
                run._element.rPr.rFonts.set(
                    qn('w:eastAsia'), 
                    font_rules.font_name
                )
                
                # 设置字号
                run.font.size = Pt(font_rules.font_size)
                
                # 设置粗体/斜体
                run.font.bold = font_rules.is_bold
                run.font.italic = font_rules.is_italic
    
    def _apply_paragraph_rules(self, doc: Document):
        """应用段落规则"""
        para_rules = self.rules.paragraph
        
        for paragraph in doc.paragraphs:
            # 设置行距
            paragraph.paragraph_format.line_spacing = para_rules.line_spacing
            
            # 设置首行缩进
            paragraph.paragraph_format.first_line_indent = Pt(
                para_rules.first_line_indent * font_rules.font_size / 2
            ) if para_rules.first_line_indent else None
            
            # 设置对齐方式
            alignment_map = {
                "left": WD_ALIGN_PARAGRAPH.LEFT,
                "center": WD_ALIGN_PARAGRAPH.CENTER,
                "right": WD_ALIGN_PARAGRAPH.RIGHT,
                "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
            }
            paragraph.alignment = alignment_map.get(para_rules.alignment, WD_ALIGN_PARAGRAPH.LEFT)
    
    def _apply_heading_rules(self, doc: Document):
        """应用标题规则"""
        # 创建标题样式映射
        heading_styles = {}
        for heading_rule in self.rules.headings:
            style_name = f"Heading {heading_rule.level}"
            heading_styles[style_name] = heading_rule
        
        # 应用标题规则
        for paragraph in doc.paragraphs:
            style_name = paragraph.style.name
            
            if style_name in heading_styles:
                rule = heading_styles[style_name]
                
                for run in paragraph.runs:
                    run.font.name = rule.font_name
                    run._element.rPr.rFonts.set(qn('w:eastAsia'), rule.font_name)
                    run.font.size = Pt(rule.font_size)
                    run.font.bold = rule.is_bold


class FormatTask:
    """
    格式化任务处理器
    
    这个类负责完整的格式化流程：
    1. 读取原文档路径（不修改）
    2. 执行格式化
    3. 保存到新文件
    """
    
    def __init__(self, format_rules: FormatRules):
        self.formatter = DocumentFormatter(format_rules)
    
    def execute(
        self, 
        original_file_path: str, 
        user_id: str = None
    ) -> str:
        """
        执行格式化任务
        
        Args:
            original_file_path: 原文档路径（绝对不会被修改）
            user_id: 用户ID
        
        Returns:
            输出文件的ID
        """
        # 调用格式化服务（在内存中处理）
        formatted_content = self.formatter.format_document(original_file_path)
        
        # 提取原文件的ID作为关联
        from pathlib import Path
        original_file_id = Path(original_file_path).stem
        
        # 保存格式化结果到 outputs/ 目录
        output_id = file_storage.save_formatted_document(
            file_id=original_file_id,
            content=formatted_content,
            user_id=user_id
        )
        
        return output_id


# 便捷函数
def quick_format(
    original_file_path: str,
    format_rules: FormatRules,
    output_path: str = None
) -> str:
    """
    快速格式化函数
    
    ⚠️ 原文档绝对不会被影响
    
    Args:
        original_file_path: 原文档路径
        format_rules: 格式化规则
        output_path: 输出路径（可选，默认保存到 outputs/）
    
    Returns:
        格式化后文件的路径
    """
    # 创建格式化任务
    task = FormatTask(format_rules)
    
    # 执行格式化并保存
    output_id = task.execute(original_file_path)
    
    # 获取保存后的路径
    output_file_path = file_storage.get_formatted_path(output_id)
    
    return output_file_path

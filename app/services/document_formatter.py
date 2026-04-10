"""
文档格式化服务
核心原则：在内存中处理文档，保存到新文件，不影响原文档
"""

from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from lxml import etree
from typing import Dict, Any, List, Optional
import io
import copy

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
        section = doc.sections[0]

        # 设置纸张大小（A4）
        if self.rules.paper_size.upper() == "A4":
            section.page_width = Cm(21)
            section.page_height = Cm(29.7)
        elif self.rules.paper_size.upper() == "LETTER":
            section.page_width = Cm(21.59)
            section.page_height = Cm(27.94)

        # 设置页边距
        section.top_margin = Cm(self.rules.margin_top)
        section.bottom_margin = Cm(self.rules.margin_bottom)
        section.left_margin = Cm(self.rules.margin_left)
        section.right_margin = Cm(self.rules.margin_right)

    def _apply_font_rules(self, doc: Document):
        """应用字体规则到所有非标题段落"""
        font_rules = self.rules.font

        # 构建标题样式集合，标题段落跳过（由 _apply_heading_rules 处理）
        heading_style_names = {f"Heading {i}" for i in range(1, 10)}
        heading_style_names.update({f"标题 {i}" for i in range(1, 10)})

        for paragraph in doc.paragraphs:
            style_name = paragraph.style.name
            if style_name in heading_style_names:
                continue

            for run in paragraph.runs:
                try:
                    # 设置英文字体
                    run.font.name = font_rules.font_name
                    # 设置中文字体（东亚字体）
                    rPr = run._element.get_or_add_rPr()
                    rFonts = rPr.find(qn('w:rFonts'))
                    if rFonts is None:
                        rFonts = OxmlElement('w:rFonts')
                        rPr.insert(0, rFonts)
                    rFonts.set(qn('w:eastAsia'), font_rules.font_name)
                    rFonts.set(qn('w:ascii'), font_rules.font_name)
                    rFonts.set(qn('w:hAnsi'), font_rules.font_name)

                    # 设置字号
                    run.font.size = Pt(font_rules.font_size)

                    # 设置粗体/斜体
                    run.font.bold = font_rules.is_bold
                    run.font.italic = font_rules.is_italic
                except Exception:
                    # 跳过无法处理的 run，不影响整体格式化
                    continue

    def _apply_paragraph_rules(self, doc: Document):
        """应用段落规则"""
        para_rules = self.rules.paragraph
        font_size = self.rules.font.font_size

        # 对齐方式映射
        alignment_map = {
            "left": WD_ALIGN_PARAGRAPH.LEFT,
            "center": WD_ALIGN_PARAGRAPH.CENTER,
            "right": WD_ALIGN_PARAGRAPH.RIGHT,
            "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
        }

        # 标题样式不应用段落缩进
        heading_style_names = {f"Heading {i}" for i in range(1, 10)}
        heading_style_names.update({f"标题 {i}" for i in range(1, 10)})

        for paragraph in doc.paragraphs:
            try:
                style_name = paragraph.style.name
                is_heading = style_name in heading_style_names

                # 设置行距
                paragraph.paragraph_format.line_spacing = para_rules.line_spacing

                # 设置首行缩进（标题不缩进）
                if not is_heading and para_rules.first_line_indent > 0:
                    # 首行缩进 = 字符数 × 字号（磅），1磅 = 1/72英寸
                    indent_pt = para_rules.first_line_indent * font_size
                    paragraph.paragraph_format.first_line_indent = Pt(indent_pt)
                elif is_heading:
                    # 标题取消首行缩进
                    paragraph.paragraph_format.first_line_indent = Pt(0)

                # 设置对齐方式
                target_alignment = alignment_map.get(
                    para_rules.alignment, WD_ALIGN_PARAGRAPH.LEFT
                )
                paragraph.alignment = target_alignment

            except Exception:
                continue

    def _apply_heading_rules(self, doc: Document):
        """应用标题规则"""
        if not self.rules.headings:
            return

        # 构建标题样式映射（同时支持中英文样式名）
        heading_styles: Dict[str, HeadingRule] = {}
        for heading_rule in self.rules.headings:
            level = heading_rule.level
            heading_styles[f"Heading {level}"] = heading_rule
            heading_styles[f"标题 {level}"] = heading_rule

        # 应用标题规则
        for paragraph in doc.paragraphs:
            style_name = paragraph.style.name

            if style_name not in heading_styles:
                continue

            rule = heading_styles[style_name]

            # 处理标题对齐
            alignment_map = {
                "left": WD_ALIGN_PARAGRAPH.LEFT,
                "center": WD_ALIGN_PARAGRAPH.CENTER,
                "right": WD_ALIGN_PARAGRAPH.RIGHT,
                "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
            }
            if rule.alignment:
                paragraph.alignment = alignment_map.get(
                    rule.alignment, WD_ALIGN_PARAGRAPH.LEFT
                )

            # 修改段前段后间距
            if rule.space_before is not None:
                paragraph.paragraph_format.space_before = Pt(rule.space_before)
            if rule.space_after is not None:
                paragraph.paragraph_format.space_after = Pt(rule.space_after)

            for run in paragraph.runs:
                try:
                    rPr = run._element.get_or_add_rPr()
                    rFonts = rPr.find(qn('w:rFonts'))
                    if rFonts is None:
                        rFonts = OxmlElement('w:rFonts')
                        rPr.insert(0, rFonts)
                    rFonts.set(qn('w:eastAsia'), rule.font_name)
                    rFonts.set(qn('w:ascii'), rule.font_name)
                    rFonts.set(qn('w:hAnsi'), rule.font_name)

                    run.font.name = rule.font_name
                    run.font.size = Pt(rule.font_size)
                    run.font.bold = rule.is_bold
                except Exception:
                    continue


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
        user_id: str = None,
        progress_callback=None
    ) -> str:
        """
        执行格式化任务

        Args:
            original_file_path: 原文档路径（绝对不会被修改）
            user_id: 用户ID
            progress_callback: 进度回调

        Returns:
            输出文件的ID
        """
        if progress_callback:
            self.formatter.set_progress_callback(progress_callback)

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
) -> str:
    """
    快速格式化函数

    ⚠️ 原文档绝对不会被影响

    Args:
        original_file_path: 原文档路径
        format_rules: 格式化规则

    Returns:
        格式化后文件的路径
    """
    task = FormatTask(format_rules)
    output_id = task.execute(original_file_path)
    output_file_path = file_storage.get_formatted_path(output_id)
    return output_file_path

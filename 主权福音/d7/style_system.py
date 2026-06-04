#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
设计令牌 + 样式定义 + BookBuilder
处理 CJK + Latin 双字体、行高、颜色等排版元素
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import zipfile
import os


class DesignTokens:
    """设计令牌 - 颜色、字体、尺寸、间距"""

    class Colors:
        INK       = RGBColor(0x2b, 0x1d, 0x14)  # 深褐 - 正文
        INK_SOFT  = RGBColor(0x6b, 0x5a, 0x45)  # 浅褐 - 次级/引用
        ACCENT    = RGBColor(0x8b, 0x6f, 0x3d)  # 青铜/金 - 标题、边框
        RULE      = RGBColor(0xd9, 0xcd, 0xb5)  # 非常浅 - 分隔线

    class Typography:
        FONT_BODY_CJK     = "FZShuSong-Z01"        # CJK 正文
        FONT_BODY_FALLBACK = "SimSun"              # CJK 回退
        FONT_HEADING_CJK  = "FZLanTingHei-B-GBK"  # CJK 标题
        FONT_HEADING_FALLBACK = "Microsoft YaHei" # CJK 标题回退
        FONT_LATIN        = "Palatino Linotype"    # Latin/Greek
        FONT_MONO         = "JetBrains Mono"

        SIZE_BODY_SMALL = 10
        SIZE_BODY = 11
        SIZE_BODY_LARGE = 12
        SIZE_SUBTITLE = 13
        SIZE_H3 = 13
        SIZE_H2 = 15
        SIZE_H1 = 22
        SIZE_PART_TITLE = 24
        SIZE_COVER_TITLE = 28
        SIZE_COVER_SUBTITLE = 16

    class Spacing:
        SPACE_AFTER_BODY = 6
        SPACE_AFTER_H3 = 9
        SPACE_AFTER_H2 = 12
        SPACE_BEFORE_H2 = 12
        SPACE_AFTER_H1 = 18
        SPACE_BEFORE_H1 = 24
        INDENT_FIRST_LINE = 0.5  # inches
        INDENT_QUOTE_LEFT = 0.5


_LATIN_ONLY_FONTS = {
    "Palatino Linotype", "Times New Roman", "Georgia",
    "Arial", "Calibri", "JetBrains Mono", "Courier New"
}


def _apply_font(run, font_name, font_size, color, bold=False, italic=False):
    """
    应用字体，处理 CJK/Latin 双槽分割。
    CJK 字体→ w:eastAsia，Latin 字体→ w:ascii + w:hAnsi
    """
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic

    if font_name not in _LATIN_ONLY_FONTS:
        # CJK 字体：分别设置 eastAsia 和 ascii/hAnsi
        latin = DesignTokens.Typography.FONT_LATIN
        rFonts = run._r.get_or_add_rPr().get_or_add_rFonts()
        rFonts.set(qn('w:eastAsia'), font_name)  # 中文 → CJK 字体
        rFonts.set(qn('w:ascii'), latin)         # Latin/Greek → Palatino
        rFonts.set(qn('w:hAnsi'), latin)


class StyleDefinition:
    """样式定义 - 封装字体、颜色、间距、行高"""

    def __init__(self, name, font_name, font_size, color,
                 bold=False, italic=False,
                 alignment=WD_ALIGN_PARAGRAPH.LEFT,
                 space_before=0, space_after=0,
                 line_spacing=1.15, first_line_indent=0):
        self.name = name
        self.font_name = font_name
        self.font_size = font_size
        self.color = color
        self.bold = bold
        self.italic = italic
        self.alignment = alignment
        self.space_before = space_before
        self.space_after = space_after
        self.line_spacing = line_spacing
        self.first_line_indent = first_line_indent

    def apply(self, paragraph):
        """应用样式到段落"""
        pf = paragraph.paragraph_format
        pf.space_before = Pt(self.space_before)
        pf.space_after = Pt(self.space_after)
        pf.alignment = self.alignment
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(self.font_size * self.line_spacing)
        pf.first_line_indent = Inches(self.first_line_indent)

        for run in paragraph.runs:
            _apply_font(run, self.font_name, self.font_size, self.color,
                       self.bold, self.italic)


class DocumentStyleSystem:
    """样式工厂 - 提供各种样式的工厂方法"""

    @staticmethod
    def create_body_style():
        return StyleDefinition(
            name="body",
            font_name=DesignTokens.Typography.FONT_BODY_CJK,
            font_size=DesignTokens.Typography.SIZE_BODY,
            color=DesignTokens.Colors.INK,
            space_after=DesignTokens.Spacing.SPACE_AFTER_BODY,
            line_spacing=1.5,
            first_line_indent=0.5
        )

    @staticmethod
    def create_section_style():
        """## 小节标题"""
        return StyleDefinition(
            name="section",
            font_name=DesignTokens.Typography.FONT_HEADING_CJK,
            font_size=DesignTokens.Typography.SIZE_H2,
            color=DesignTokens.Colors.ACCENT,
            bold=True,
            space_before=DesignTokens.Spacing.SPACE_BEFORE_H2,
            space_after=DesignTokens.Spacing.SPACE_AFTER_H2,
            line_spacing=1.3
        )

    @staticmethod
    def create_subsection_style():
        """### 子小节标题"""
        return StyleDefinition(
            name="subsection",
            font_name=DesignTokens.Typography.FONT_HEADING_CJK,
            font_size=DesignTokens.Typography.SIZE_H3,
            color=DesignTokens.Colors.INK,
            bold=True,
            space_before=6,
            space_after=DesignTokens.Spacing.SPACE_AFTER_H3,
            line_spacing=1.3
        )

    @staticmethod
    def create_chapter_title_style():
        """章节标题"""
        return StyleDefinition(
            name="chapter_title",
            font_name=DesignTokens.Typography.FONT_HEADING_CJK,
            font_size=DesignTokens.Typography.SIZE_H1,
            color=DesignTokens.Colors.ACCENT,
            bold=True,
            space_before=DesignTokens.Spacing.SPACE_BEFORE_H1,
            space_after=DesignTokens.Spacing.SPACE_AFTER_H1,
            line_spacing=1.2
        )

    @staticmethod
    def create_chapter_decoration_style():
        """章号装饰（CHAPTER N）"""
        return StyleDefinition(
            name="chapter_deco",
            font_name=DesignTokens.Typography.FONT_LATIN,
            font_size=12,
            color=DesignTokens.Colors.INK_SOFT,
            bold=False,
            space_after=6,
            line_spacing=1.0
        )

    @staticmethod
    def create_part_title_style():
        """部分标题（PART I / PART II）"""
        return StyleDefinition(
            name="part_title",
            font_name=DesignTokens.Typography.FONT_HEADING_CJK,
            font_size=DesignTokens.Typography.SIZE_PART_TITLE,
            color=DesignTokens.Colors.ACCENT,
            bold=True,
            alignment=WD_ALIGN_PARAGRAPH.CENTER,
            space_before=60,
            space_after=12,
            line_spacing=1.3
        )

    @staticmethod
    def create_blockquote_style():
        """引用块"""
        return StyleDefinition(
            name="blockquote",
            font_name=DesignTokens.Typography.FONT_BODY_CJK,
            font_size=DesignTokens.Typography.SIZE_BODY,
            color=DesignTokens.Colors.INK_SOFT,
            italic=True,
            space_before=6,
            space_after=6,
            line_spacing=1.5
        )


def _add_left_border(paragraph, color_hex="8b6f3d", thickness_eighths=12):
    """为段落添加左侧边框"""
    pBdr = OxmlElement('w:pBdr')
    left = OxmlElement('w:left')
    left.set(qn('w:val'), 'single')
    left.set(qn('w:sz'), str(thickness_eighths))  # eighths of a point
    left.set(qn('w:space'), '141')
    left.set(qn('w:color'), color_hex)
    pBdr.append(left)
    paragraph._p.get_or_add_pPr().insert(0, pBdr)


def _add_shading(paragraph, fill_hex="f3ede0"):
    """为段落添加背景色"""
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    paragraph._p.get_or_add_pPr().append(shd)


class BookBuilder:
    """书籍构造器 - 提供语义化的文档构建接口"""

    def __init__(self):
        self.doc = Document()
        self._setup_page()
        self.chapter_count = 0
        self.part_titles = {}  # part_name → roman_numeral

    def _setup_page(self):
        """设置页面 - A4，边距"""
        section = self.doc.sections[0]
        section.page_width = Cm(21)
        section.page_height = Cm(29.7)
        section.left_margin = Cm(2.8)
        section.right_margin = Cm(2.8)
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)

    def add_cover_page(self, title, subtitle, tagline, author):
        """添加封面"""
        # 标题
        p_title = self.doc.add_paragraph(title)
        p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p_title.runs:
            _apply_font(run, DesignTokens.Typography.FONT_HEADING_CJK,
                       DesignTokens.Typography.SIZE_COVER_TITLE,
                       DesignTokens.Colors.ACCENT, bold=True)
        p_title.paragraph_format.space_after = Pt(12)
        p_title.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        p_title.paragraph_format.line_spacing = Pt(
            DesignTokens.Typography.SIZE_COVER_TITLE * 1.2)

        # 副标题
        p_subtitle = self.doc.add_paragraph(subtitle)
        p_subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p_subtitle.runs:
            _apply_font(run, DesignTokens.Typography.FONT_HEADING_CJK,
                       DesignTokens.Typography.SIZE_COVER_SUBTITLE,
                       DesignTokens.Colors.INK_SOFT)
        p_subtitle.paragraph_format.space_after = Pt(60)
        p_subtitle.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        p_subtitle.paragraph_format.line_spacing = Pt(
            DesignTokens.Typography.SIZE_COVER_SUBTITLE * 1.2)

        # 标语
        p_tagline = self.doc.add_paragraph(tagline)
        p_tagline.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p_tagline.runs:
            _apply_font(run, DesignTokens.Typography.FONT_BODY_CJK,
                       DesignTokens.Typography.SIZE_BODY,
                       DesignTokens.Colors.INK)
        p_tagline.paragraph_format.space_after = Pt(120)
        p_tagline.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        p_tagline.paragraph_format.line_spacing = Pt(
            DesignTokens.Typography.SIZE_BODY * 1.5)

        # 作者
        p_author = self.doc.add_paragraph(author)
        p_author.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p_author.runs:
            _apply_font(run, DesignTokens.Typography.FONT_BODY_CJK,
                       DesignTokens.Typography.SIZE_BODY,
                       DesignTokens.Colors.INK_SOFT)
        p_author.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        p_author.paragraph_format.line_spacing = Pt(
            DesignTokens.Typography.SIZE_BODY * 1.5)

        self.doc.add_page_break()

    def add_toc_page(self):
        """添加目录页 - Word TOC 字段"""
        p = self.doc.add_paragraph()
        fldChar_begin = OxmlElement('w:fldChar')
        fldChar_begin.set(qn('w:fldCharType'), 'begin')
        instrText = OxmlElement('w:instrText')
        instrText.text = ' TOC \\o "1-3" \\h \\z \\u '
        fldChar_end = OxmlElement('w:fldChar')
        fldChar_end.set(qn('w:fldCharType'), 'end')
        run = p.add_run()
        run._r.append(fldChar_begin)
        run._r.append(instrText)
        run._r.append(fldChar_end)
        self.doc.add_page_break()

    def add_part(self, title, roman):
        """添加部分标题页"""
        self.doc.add_page_break()
        p_roman = self.doc.add_paragraph(f"PART {roman}")
        p_roman.alignment = WD_ALIGN_PARAGRAPH.CENTER
        style = DocumentStyleSystem.create_chapter_decoration_style()
        style.apply(p_roman)
        p_roman.paragraph_format.space_after = Pt(12)

        p_title = self.doc.add_paragraph(title)
        p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        style = DocumentStyleSystem.create_part_title_style()
        style.apply(p_title)

        self.doc.add_page_break()
        self.part_titles[title] = roman

    def add_chapter(self, title, n):
        """添加章节 (n=0 时无编号装饰)"""
        self.doc.add_page_break()
        if n > 0:
            deco = self.doc.add_paragraph(f"CHAPTER {n}")
            DocumentStyleSystem.create_chapter_decoration_style().apply(deco)

        p = self.doc.add_paragraph(title)
        DocumentStyleSystem.create_chapter_title_style().apply(p)
        self.chapter_count = n

    def add_section(self, title):
        """添加小节标题 (##)"""
        p = self.doc.add_paragraph(title)
        DocumentStyleSystem.create_section_style().apply(p)

    def add_subsection(self, title):
        """添加子小节标题 (### 或 ####)"""
        p = self.doc.add_paragraph(title)
        DocumentStyleSystem.create_subsection_style().apply(p)

    def add_body_paragraph(self, text):
        """添加正文段落"""
        p = self.doc.add_paragraph(text)
        DocumentStyleSystem.create_body_style().apply(p)

    def add_blockquote(self, text):
        """添加引用块"""
        p = self.doc.add_paragraph(text)
        DocumentStyleSystem.create_blockquote_style().apply(p)
        _add_left_border(p, "8b6f3d", 12)
        _add_shading(p, "f3ede0")

    def add_question(self, n, text):
        """添加编号问题/思考题"""
        p = self.doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.5)
        run = p.add_run(f"{n}. {text}")
        _apply_font(run, DesignTokens.Typography.FONT_BODY_CJK,
                   DesignTokens.Typography.SIZE_BODY,
                   DesignTokens.Colors.INK)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        p.paragraph_format.line_spacing = Pt(
            DesignTokens.Typography.SIZE_BODY * 1.5)

    def save(self, path):
        """保存文档"""
        self.doc.save(path)

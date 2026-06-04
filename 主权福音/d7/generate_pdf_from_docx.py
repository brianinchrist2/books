#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
从 DOCX 直接生成 PDF 的脚本
使用 reportlab + python-docx 直接创建 PDF
"""

import os
import sys
from pathlib import Path

# 处理 Windows 控制台编码
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from docx import Document
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm, inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
    from reportlab.pdfgen import canvas
except ImportError:
    print("错误：需要 reportlab 和 python-docx")
    print("运行: pip install reportlab python-docx")
    sys.exit(1)


def extract_text_from_docx(docx_path):
    """从 DOCX 提取文本和格式信息"""
    doc = Document(docx_path)

    content = []
    for para in doc.paragraphs:
        if para.text.strip():
            # 提取段落文本和样式
            style_name = 'Normal'
            if para.style and para.style.name:
                style_name = para.style.name

            content.append({
                'text': para.text,
                'style': style_name,
            })

    return content


def create_pdf_from_docx(docx_path, pdf_path):
    """从 DOCX 创建 PDF"""

    print(f"正在从 {docx_path} 提取内容...")
    try:
        content = extract_text_from_docx(docx_path)
    except Exception as e:
        print(f"错误：无法读取 DOCX 文件: {e}")
        return False

    print(f"正在生成 PDF...")
    try:
        # 创建 PDF 文档
        doc = SimpleDocTemplate(
            pdf_path,
            pagesize=A4,
            rightMargin=2.8*cm,
            leftMargin=2.8*cm,
            topMargin=2.5*cm,
            bottomMargin=2.5*cm,
        )

        # 定义样式
        styles = getSampleStyleSheet()
        story = []

        # 添加内容
        for item in content:
            text = item['text']

            # 根据样式选择段落样式
            if 'Heading' in item['style'] or 'Title' in item['style']:
                para_style = styles['Heading1']
            else:
                para_style = styles['BodyText']

            try:
                para = Paragraph(text, para_style)
                story.append(para)
                story.append(Spacer(1, 0.2*cm))
            except Exception as e:
                # 如果 Paragraph 创建失败，添加纯文本
                story.append(Paragraph(text[:100] + "...", styles['Normal']))
                story.append(Spacer(1, 0.2*cm))

        # 构建 PDF
        doc.build(story)

        size_mb = os.path.getsize(pdf_path) / (1024 * 1024)
        print(f"✓ PDF 生成成功！")
        print(f"  文件大小：{size_mb:.2f} MB")
        print(f"  路径：{pdf_path}")
        return True

    except Exception as e:
        print(f"错误：PDF 生成失败 - {e}")
        return False


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法: python generate_pdf_from_docx.py <input.docx> <output.pdf>")
        sys.exit(1)

    docx_path = sys.argv[1]
    pdf_path = sys.argv[2]

    if not os.path.exists(docx_path):
        print(f"错误：文件不存在 {docx_path}")
        sys.exit(1)

    success = create_pdf_from_docx(docx_path, pdf_path)
    sys.exit(0 if success else 1)

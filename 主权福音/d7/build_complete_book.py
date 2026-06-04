#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
完整书籍构建系统 - 生成 DOCX + PDF + EPUB
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

# 导入现有模块
from style_system import BookBuilder
from markdown_to_docx import MarkdownToDocxConverter

# 尝试导入 PDF 生成器
try:
    from generate_pdf_from_docx import create_pdf_from_docx
    HAS_PDF_GENERATOR = True
except ImportError:
    HAS_PDF_GENERATOR = False

# 文件处理顺序
FILE_ORDER = [
    "00_绪论_速成福音的危机与反思.md",
    "__PART_I__",  # 内部标记：第一部分
    "01_第一章_福音的视角_从人的需要到神的计划.md",
    "02_第二章_福音的靶心_你的神做王了.md",
    "03_第三章_十字架与复活_得胜做王的记号与凭证.md",
    "04_第四章_在主权中的赦罪与悔改.md",
    "05_第五章_信心的实质_从相信到效忠.md",
    "06_第六章_效忠与婚约_信仰关系的两个类比.md",
    "07_第七章_跟随耶稣_加入使命的共同体.md",
    "08_承转章_从认识福音到传扬福音.md",
    "__PART_II__",  # 内部标记：第二部分
    "09_第八章_福音宣告与见证_传福音的本质.md",
    "10_第九章_领人归主的四个阶段.md",
    "11_第十章_传福音的策略_恩典宣讲与寻找.md",
    "12_第十一章_圣灵的能力与传福音的祷告.md",
    "13_第十二章_个人布道_三个故事与两个范例.md",
    "14_第十三章_小组布道与福音小组.md",
    "15_第十四章_常见误区与反思.md",
    "16_结语_重价的福音与真正的门徒.md",
]

# 书籍元信息
BOOK_CONFIG = {
    'title': '主权福音与传福音',
    'subtitle': '重新认识福音的靶心与领人归主的过程',
    'tagline': '宁可少一些"决志人数"，也要多一些真正归主的门徒。',
    'author': '保守福音派神学家',
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
OUTPUT_DOCX = os.path.join(OUTPUT_DIR, "主权福音与传福音_d7.docx")
OUTPUT_PDF = os.path.join(OUTPUT_DIR, "主权福音与传福音_d7.pdf")
OUTPUT_EPUB = os.path.join(OUTPUT_DIR, "主权福音与传福音_d7.epub")


def ensure_output_dir():
    """确保输出目录存在"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"✓ 输出目录：{OUTPUT_DIR}")


def build_docx():
    """构建 DOCX 文档"""
    print("\n" + "="*60)
    print("第一步：构建 DOCX 文档")
    print("="*60)

    # 1. 创建构造器和转换器
    builder = BookBuilder()
    converter = MarkdownToDocxConverter(builder)

    # 2. 添加封面
    print("→ 添加封面...")
    builder.add_cover_page(
        title=BOOK_CONFIG['title'],
        subtitle=BOOK_CONFIG['subtitle'],
        tagline=BOOK_CONFIG['tagline'],
        author=BOOK_CONFIG['author']
    )

    # 3. 添加目录
    print("→ 添加目录...")
    builder.add_toc_page()

    # 4. 处理文件
    print("→ 处理章节内容...")
    for filename in FILE_ORDER:
        if filename.startswith('__PART_'):
            # 处理部分标记
            if filename == '__PART_I__':
                print("  → 第一部分：认识福音")
                builder.add_part("认识福音", "I")
            elif filename == '__PART_II__':
                print("  → 第二部分：传扬福音")
                builder.add_part("传扬福音", "II")
        else:
            # 处理普通文件
            filepath = os.path.join(BASE_DIR, filename)
            if os.path.exists(filepath):
                print(f"    ✓ {filename}")
                converter.process_file(filepath)
            else:
                print(f"    ✗ 错误：找不到文件 {filepath}")
                return False

    # 5. 保存文档
    print(f"\n→ 保存 DOCX 到 {OUTPUT_DOCX}...")
    builder.save(OUTPUT_DOCX)

    file_size_mb = os.path.getsize(OUTPUT_DOCX) / (1024 * 1024)
    print(f"✓ DOCX 构建完成！")
    print(f"  文件大小：{file_size_mb:.2f} MB")
    print(f"  路径：{OUTPUT_DOCX}")

    return True


def docx_to_pdf():
    """将 DOCX 转换为 PDF"""
    print("\n" + "="*60)
    print("第二步：转换 PDF")
    print("="*60)

    if not os.path.exists(OUTPUT_DOCX):
        print(f"✗ 错误：DOCX 文件不存在 {OUTPUT_DOCX}")
        return False

    # 优先使用 Python PDF 生成器
    if HAS_PDF_GENERATOR:
        print(f"→ 使用 Python PDF 生成器转换 DOCX → PDF...")
        try:
            if create_pdf_from_docx(OUTPUT_DOCX, OUTPUT_PDF):
                return True
        except Exception as e:
            print(f"⚠ Python PDF 生成器失败: {e}")

    # 备选方案 1: Pandoc 通过 HTML
    html_temp = os.path.join(OUTPUT_DIR, "temp_book.html")
    try:
        print(f"→ 尝试 Pandoc HTML 转换...")
        cmd = [
            'pandoc',
            OUTPUT_DOCX,
            '-o', html_temp,
            '--from', 'docx',
            '--to', 'html5',
            '--standalone',
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

        if result.returncode == 0 and os.path.exists(html_temp):
            # 尝试转换 HTML → PDF
            cmd = [
                'pandoc',
                html_temp,
                '-o', OUTPUT_PDF,
                '--from', 'html',
                '--to', 'pdf',
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

            if result.returncode == 0 and os.path.exists(OUTPUT_PDF):
                file_size_mb = os.path.getsize(OUTPUT_PDF) / (1024 * 1024)
                print(f"✓ PDF 转换完成！（Pandoc HTML）")
                print(f"  文件大小：{file_size_mb:.2f} MB")
                print(f"  路径：{OUTPUT_PDF}")
                if os.path.exists(html_temp):
                    os.remove(html_temp)
                return True

    except Exception as e:
        print(f"⚠ Pandoc HTML 方式失败: {e}")

    # 备选方案 2: LibreOffice
    try:
        print(f"→ 尝试使用 LibreOffice 转换...")
        cmd = [
            'libreoffice',
            '--headless',
            '--convert-to', 'pdf',
            '--outdir', OUTPUT_DIR,
            OUTPUT_DOCX
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

        if result.returncode == 0 and os.path.exists(OUTPUT_PDF):
            file_size_mb = os.path.getsize(OUTPUT_PDF) / (1024 * 1024)
            print(f"✓ PDF 转换完成！（LibreOffice）")
            print(f"  文件大小：{file_size_mb:.2f} MB")
            print(f"  路径：{OUTPUT_PDF}")
            if os.path.exists(html_temp):
                os.remove(html_temp)
            return True

    except Exception as e:
        print(f"⚠ LibreOffice 方式失败: {e}")

    # 清理临时文件
    if os.path.exists(html_temp):
        try:
            os.remove(html_temp)
        except:
            pass

    print("✗ PDF 转换失败")
    return False


def docx_to_epub():
    """使用 Pandoc 将 DOCX 转换为 EPUB"""
    print("\n" + "="*60)
    print("第三步：转换 EPUB")
    print("="*60)

    if not os.path.exists(OUTPUT_DOCX):
        print(f"✗ 错误：DOCX 文件不存在 {OUTPUT_DOCX}")
        return False

    # 尝试用 Pandoc 转换
    try:
        print(f"→ 使用 Pandoc 转换 DOCX → EPUB...")
        cmd = [
            'pandoc',
            OUTPUT_DOCX,
            '-o', OUTPUT_EPUB,
            '--from', 'docx',
            '--to', 'epub',
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

        if result.returncode == 0 and os.path.exists(OUTPUT_EPUB):
            file_size_mb = os.path.getsize(OUTPUT_EPUB) / (1024 * 1024)
            print(f"✓ EPUB 转换完成！")
            print(f"  文件大小：{file_size_mb:.2f} MB")
            print(f"  路径：{OUTPUT_EPUB}")
            return True
        else:
            print(f"✗ Pandoc 转换失败")
            print(f"  stdout: {result.stdout}")
            print(f"  stderr: {result.stderr}")
            return False

    except FileNotFoundError:
        print("✗ 错误：未找到 Pandoc")
        print("  请安装 Pandoc (sudo apt-get install pandoc)")
        return False
    except subprocess.TimeoutExpired:
        print("✗ 错误：转换超时（120秒）")
        return False
    except Exception as e:
        print(f"✗ 错误：{e}")
        return False


def print_summary():
    """打印最终总结"""
    print("\n" + "="*60)
    print("构建完成总结")
    print("="*60)

    outputs = [
        ("DOCX", OUTPUT_DOCX),
        ("PDF", OUTPUT_PDF),
        ("EPUB", OUTPUT_EPUB),
    ]

    for fmt, path in outputs:
        if os.path.exists(path):
            size = os.path.getsize(path) / (1024 * 1024)
            print(f"✓ {fmt:6} {size:8.2f} MB  {path}")
        else:
            print(f"✗ {fmt:6} (未生成)")

    print("\n提示：")
    print("  1. 在 Word 中打开 DOCX，按 Ctrl+A 选全，然后按 F9 更新目录")
    print("  2. 在 Kindle 等阅读器中使用 EPUB 格式")
    print("  3. PDF 可直接打印或在线分享")


def main():
    """主程序"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║ 《主权福音与传福音》完整书籍构建系统             ║")
    print("╚" + "="*58 + "╝")

    ensure_output_dir()

    # 步骤 1: 构建 DOCX
    if not build_docx():
        print("\n✗ 构建失败")
        sys.exit(1)

    # 步骤 2: DOCX → PDF
    pdf_success = docx_to_pdf()

    # 步骤 3: DOCX → EPUB
    epub_success = docx_to_epub()

    # 打印总结
    print_summary()

    if pdf_success and epub_success:
        print("\n✓ 所有格式构建成功！")
        return 0
    else:
        print("\n⚠ 部分格式转换失败，但 DOCX 已成功生成")
        return 1


if __name__ == "__main__":
    sys.exit(main())

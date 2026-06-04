#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
主程序 - 组织文件顺序、构建完整 DOCX (d7 修订版)
"""

import os
from style_system import BookBuilder
from markdown_to_docx import MarkdownToDocxConverter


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

# 输出路径
OUTPUT_DOCX = "主权福音与传福音_d7.docx"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def build_full_book_docx():
    """构建完整 DOCX"""
    print(f"开始构建《{BOOK_CONFIG['title']}》DOCX (d7 修订版)...")

    # 1. 创建构造器和转换器
    builder = BookBuilder()
    converter = MarkdownToDocxConverter(builder)

    # 2. 添加封面
    print("添加封面...")
    builder.add_cover_page(
        title=BOOK_CONFIG['title'],
        subtitle=BOOK_CONFIG['subtitle'],
        tagline=BOOK_CONFIG['tagline'],
        author=BOOK_CONFIG['author']
    )

    # 3. 添加目录
    print("添加目录...")
    builder.add_toc_page()

    # 4. 处理文件
    print("处理章节内容...")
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
                print(f"  [OK] {filename}")
                converter.process_file(filepath)
            else:
                print(f"  [ERROR] 警告：找不到文件 {filepath}")

    # 5. 保存文档
    output_path = os.path.join(BASE_DIR, OUTPUT_DOCX)
    print(f"\n保存文档到 {output_path}...")
    builder.save(output_path)

    print(f"[OK] 完成！文档已生成：{output_path}")
    print(f"  大小：{os.path.getsize(output_path) / (1024*1024):.2f} MB")
    print("\n提示：在 Word 中按 Ctrl+A 选全，然后按 F9 更新目录")


if __name__ == "__main__":
    build_full_book_docx()

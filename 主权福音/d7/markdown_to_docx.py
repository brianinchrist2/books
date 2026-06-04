#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Markdown 到 DOCX 转换器
处理 Markdown 解析、注脚管理、到 Word 的转换
"""

import re
import os
from style_system import BookBuilder, DocumentStyleSystem


class MarkdownToDocxConverter:
    """Markdown 到 DOCX 转换器"""

    def __init__(self, builder=None):
        self.builder = builder or BookBuilder()
        self.chapter_count = 0

    def process_file(self, filepath):
        """处理一个 Markdown 文件"""
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # 剥离 YAML frontmatter
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                content = parts[2].strip()

        self.process_content(content)

    def process_content(self, content):
        """逐行处理 Markdown 内容"""
        lines = content.split('\n')
        i = 0

        while i < len(lines):
            line = lines[i]

            # # 一级标题 - 判断为章节
            if line.startswith('# ') and not line.startswith('## '):
                title = line[2:].strip()
                chapter_n = self._extract_chapter_number(title)
                self.builder.add_chapter(title, chapter_n)
                self.chapter_count = chapter_n

            # ## 二级标题 - 小节
            elif line.startswith('## '):
                self.builder.add_section(line[3:].strip())

            # ### 三级标题 / #### 四级标题 - 子小节
            elif line.startswith('### '):
                self.builder.add_subsection(line[3:].strip())
            elif line.startswith('#### '):
                self.builder.add_subsection(line[4:].strip())

            # 引用块
            elif line.startswith('> '):
                quote = line[2:].strip()
                while i + 1 < len(lines) and lines[i + 1].startswith('> '):
                    i += 1
                    quote += '\n' + lines[i][2:].strip()
                self.builder.add_blockquote(quote)

            # 编号列表项 - 思考题
            elif re.match(r'^\d+\.\s+', line):
                m = re.match(r'^(\d+)\.\s+(.+)', line)
                if m:
                    n = int(m.group(1))
                    text = m.group(2)
                    self.builder.add_question(n, text)

            # 分隔线 - 跳过
            elif line.strip() in ('---', '***', '* * *'):
                pass

            # 空行 - 跳过
            elif not line.strip():
                pass

            # 普通正文
            else:
                self.builder.add_body_paragraph(line.strip())

            i += 1

    def _extract_chapter_number(self, title):
        """
        从标题中提取章号。
        - "第一章" → 1, "第二章" → 2, ..., "第十章" → 10
        - "绪论", "结语", "承转章" 等 → 0
        """
        # 检查是否为特殊章节（无编号）
        if any(x in title for x in ['绪论', '结语', '承转章', '前言', '导言', '附录', '致谢']):
            return 0

        # 提取"第X章"中的编号
        match = re.search(r'第(.+?)章', title)
        if not match:
            return 0

        chinese_num = match.group(1)
        return self._chinese_to_arabic(chinese_num)

    def _chinese_to_arabic(self, chinese_num):
        """中文数字转阿拉伯数字"""
        mapping = {
            '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
            '六': 6, '七': 7, '八': 8, '九': 9, '十': 10,
            '十一': 11, '十二': 12, '十三': 13, '十四': 14, '十五': 15,
        }
        return mapping.get(chinese_num.strip(), 0)

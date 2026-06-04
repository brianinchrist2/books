#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Markdown to Professional DOCX Converter
Converts markdown files into professionally styled Word documents,
aligned to book_print.css PDF design.

Usage:
    python markdown_to_docx.py v2_00_前言.md output.docx
    python markdown_to_docx.py v2_20_学习讨论手册.md study_guide.docx --study-guide
"""

import re
import sys
import os
from docx_style_system import TheologicalBookBuilder, DesignTokens, DocumentStyleSystem

# Mapping of Chinese ordinals → Roman numerals (六部 maximum)
CHINESE_ROMAN = {
    '一': 'I', '二': 'II', '三': 'III',
    '四': 'IV', '五': 'V', '六': 'VI',
    '七': 'VII', '八': 'VIII', '九': 'IX', '十': 'X',
}


def chinese_part_to_roman(title: str) -> str:
    """Extract Roman numeral from '第X部' title.  Returns '' if not found."""
    m = re.search(r'第([一二三四五六七八九十]+)部', title)
    if m:
        return CHINESE_ROMAN.get(m.group(1), '?')
    return ''


ENGLISH_WORD_ROMAN = {
    'one': 'I', 'two': 'II', 'three': 'III', 'four': 'IV', 'five': 'V',
    'six': 'VI', 'seven': 'VII', 'eight': 'VIII', 'nine': 'IX', 'ten': 'X',
}
ARABIC_ROMAN = {
    '1': 'I', '2': 'II', '3': 'III', '4': 'IV', '5': 'V',
    '6': 'VI', '7': 'VII', '8': 'VIII', '9': 'IX', '10': 'X',
}


def english_part_to_roman(title: str) -> str:
    """Extract Roman numeral from an English 'Part X' title.  Returns '' if not found."""
    m = re.match(r'^Part\s+([A-Za-z]+|\d+)\b', title, re.IGNORECASE)
    if not m:
        return ''
    token = m.group(1).lower()
    if token in ENGLISH_WORD_ROMAN:
        return ENGLISH_WORD_ROMAN[token]
    if token.upper() in ('I','II','III','IV','V','VI','VII','VIII','IX','X'):
        return token.upper()
    return ARABIC_ROMAN.get(token, '?')


class MarkdownToDocxConverter:
    """Convert one or multiple markdown files to a professionally styled DOCX."""

    def __init__(self):
        self.builder = TheologicalBookBuilder()
        self.chapter_count = 0
        self.part_count = 0
        self.study_guide_mode = False  # when True, insert page break before each ## section
        self._sg_h2_count = 0          # tracks how many ## sections have been processed

    def parse_markdown_file(self, filepath: str) -> str:
        """Read markdown file with proper encoding, strip YAML frontmatter."""
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        # Strip YAML frontmatter if present
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                content = parts[2].strip()
        return content

    @staticmethod
    def _collect_footnote_defs(content: str) -> dict:
        """Return {key: text} for all [^key]: text definitions in content."""
        defs = {}
        fn_re = re.compile(r'^\[\^([^\]]+)\]:\s*(.*)')
        for line in content.split('\n'):
            m = fn_re.match(line.strip())
            if m:
                defs[m.group(1)] = m.group(2).strip()
        return defs

    def process_content(self, content: str):
        """Parse markdown content and build DOCX structures."""
        # Pre-scan: register footnote definitions before main parse
        for key, text in self._collect_footnote_defs(content).items():
            self.builder._footnote_manager.register_definition(key, text)

        lines = content.split('\n')
        i = 0

        while i < len(lines):
            line = lines[i]

            # H1 — distinguish part / preface / prologue / numbered chapter / other
            if line.startswith('# ') and not line.startswith('## '):
                title = line[2:].strip()
                if re.match(r'^第[一二三四五六七八九十百]+部', title):
                    roman = chinese_part_to_roman(title)
                    self.part_count += 1
                    self.builder.add_part(title, roman)
                elif re.match(r'^Part\s+', title, re.IGNORECASE):
                    roman = english_part_to_roman(title)
                    self.part_count += 1
                    self.builder.add_part(title, roman)
                elif title.startswith('前言') or re.match(r'^Preface\b', title, re.IGNORECASE):
                    self.builder.add_preface(title)
                elif title.startswith('导言') or re.match(r'^(Introduction|Prologue)\b', title, re.IGNORECASE):
                    self.builder.add_prologue(title)
                elif re.match(r'^第[一二三四五六七八九十百]+章', title):
                    # Only numbered chapters get a CHAPTER N label
                    self.chapter_count += 1
                    self.builder.add_chapter(title, self.chapter_count)
                elif re.match(r'^Chapter\s+', title, re.IGNORECASE):
                    self.chapter_count += 1
                    self.builder.add_chapter(title, self.chapter_count)
                else:
                    # 目录 / 结语 / 附录 / Conclusion / Appendix / Contents — page break + title, no number
                    self.builder.add_chapter(title, 0)
                i += 1
                continue

            # H2
            if line.startswith('## ') and not line.startswith('### '):
                if self.study_guide_mode and self._sg_h2_count > 0:
                    self.builder.doc.add_page_break()
                self._sg_h2_count += 1
                self.builder.add_section(line[3:].strip())
                i += 1
                continue

            # H3
            if line.startswith('### ') and not line.startswith('#### '):
                self.builder.add_subsection(line[4:].strip())
                i += 1
                continue

            # H4
            if line.startswith('#### '):
                self.builder.add_subsection(line[5:].strip())
                i += 1
                continue

            # Block quote
            if line.startswith('> '):
                quote_text = line[2:].strip()
                while i + 1 < len(lines) and lines[i + 1].startswith('> '):
                    i += 1
                    quote_text += '\n' + lines[i][2:].strip()
                self.builder.add_blockquote(quote_text)
                i += 1
                continue

            # Numbered list
            if line and line[0].isdigit() and '. ' in line[:4]:
                m = re.match(r'(\d+)\.\s+(.+)', line)
                if m:
                    self.builder.add_question(int(m.group(1)), m.group(2))
                    i += 1
                    continue

            # Bullet points
            if line.startswith('• ') or line.startswith('- '):
                self.builder.add_body_paragraph('• ' + line[2:].strip())
                i += 1
                continue

            # Separator / empty
            if line.strip() in ('---', '* * *', '***', ''):
                i += 1
                continue

            # Footnote definition lines — already registered in pre-scan, skip
            if re.match(r'^\[\^[^\]]+\]:', line.strip()):
                i += 1
                continue

            # Regular body text
            if line.strip():
                self.builder.add_body_paragraph(line.strip())
                i += 1
                continue

            i += 1

    def convert(self, input_file: str, output_file: str):
        """Convert a single markdown file to DOCX."""
        print(f"Reading: {input_file}")
        content = self.parse_markdown_file(input_file)
        print("Processing markdown...")
        self.process_content(content)
        print(f"Saving to: {output_file}")
        self.builder.save(output_file)
        print(f"Conversion complete! Chapters: {self.chapter_count}  Parts: {self.part_count}")

    def process_file(self, filepath: str):
        """Process a single file into the shared builder (for multi-file books)."""
        content = self.parse_markdown_file(filepath)
        self.process_content(content)

    def convert_multiple_files(self, file_list: list, output_file: str):
        """Merge multiple markdown files into one DOCX (whole-book build)."""
        for filepath in file_list:
            if os.path.exists(filepath):
                print(f"[合并] {os.path.basename(filepath)}")
                self.process_file(filepath)
            else:
                print(f"[跳过] {os.path.basename(filepath)}")
        print(f"Saving to: {output_file}")
        self.builder.save(output_file)
        print(f"Book DOCX complete! Chapters: {self.chapter_count}  Parts: {self.part_count}")


# ============================================================================
# STUDY GUIDE CONVERTER (specialized)
# ============================================================================

class StudyGuideConverter(MarkdownToDocxConverter):
    """Specialized converter for study guide — same logic, adds practice detection."""

    def __init__(self):
        super().__init__()
        self.question_type = None

    def process_study_guide_content(self, content: str):
        """Parse study guide with special handling for themes and questions."""
        lines = content.split('\n')
        i = 0

        while i < len(lines):
            line = lines[i]

            # H1
            if line.startswith('# ') and not line.startswith('## '):
                title = line[2:].strip()
                self.chapter_count += 1
                self.builder.add_chapter(title, self.chapter_count)
                i += 1
                continue

            # H2
            if line.startswith('## ') and not line.startswith('### '):
                title = line[3:].strip()
                self.builder.add_section(title)
                self.question_type = 'practice' if '实践挑战' in title else None
                i += 1
                continue

            # H3
            if line.startswith('### ') and not line.startswith('#### '):
                title = line[4:].strip()
                self.builder.add_subsection(title)
                if '引导性' in title:
                    self.question_type = 'guiding'
                elif '探索性' in title:
                    self.question_type = 'exploratory'
                i += 1
                continue

            # Block quotes
            if line.startswith('> '):
                quote_text = line[2:].strip()
                while i + 1 < len(lines) and lines[i + 1].startswith('> '):
                    i += 1
                    quote_text += '\n' + lines[i][2:].strip()
                if self.question_type == 'practice':
                    self.builder.add_practice_challenge('', quote_text)
                else:
                    self.builder.add_blockquote(quote_text)
                i += 1
                continue

            # Numbered questions
            if line and line[0].isdigit() and '. ' in line[:4]:
                m = re.match(r'(\d+)\.\s+(.+)', line)
                if m:
                    question_text = m.group(2)
                    while i + 1 < len(lines):
                        next_line = lines[i + 1]
                        if next_line and next_line[0].isdigit() and '. ' in next_line[:4]:
                            break
                        if next_line.startswith('#'):
                            break
                        if next_line.strip():
                            question_text += '\n' + next_line.strip()
                        i += 1
                    self.builder.add_question(int(m.group(1)), question_text)
                    i += 1
                    continue

            # Bullet points
            if line.startswith('• ') or line.startswith('- '):
                self.builder.add_body_paragraph('• ' + line[2:].strip())
                i += 1
                continue

            # Regular body paragraphs
            if line.strip() and not line.strip().startswith('#'):
                self.builder.add_body_paragraph(line.strip())
                i += 1
                continue

            i += 1

    def convert_study_guide(self, input_file: str, output_file: str):
        """Convert study guide with specialized formatting."""
        print(f"Reading study guide: {input_file}")
        content = self.parse_markdown_file(input_file)
        print("Processing study guide content...")
        self.process_study_guide_content(content)
        print(f"Saving to: {output_file}")
        self.builder.save(output_file)
        print(f"Study guide DOCX complete! Themes: {self.chapter_count}")


# ============================================================================
# COMMAND-LINE INTERFACE
# ============================================================================

def main():
    if len(sys.argv) < 3:
        print("Usage:")
        print("  python markdown_to_docx.py <input.md> <output.docx> [--study-guide]")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]
    is_study_guide = '--study-guide' in sys.argv

    if not os.path.exists(input_file):
        print(f"Error: Input file not found: {input_file}")
        sys.exit(1)

    try:
        if is_study_guide:
            converter = StudyGuideConverter()
            converter.convert_study_guide(input_file, output_file)
        else:
            converter = MarkdownToDocxConverter()
            converter.convert(input_file, output_file)
    except Exception as e:
        import traceback
        print(f"Error: {e}")
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()

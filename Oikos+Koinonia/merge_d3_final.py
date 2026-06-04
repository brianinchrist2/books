import os
import re

# Configuration
SOURCE_DIR = 'd4'
OUTPUT_FILE = '活石的重构_完整版_d4_润色版.md'

# Files to exclude from the main body
EXCLUDE_FILES = [
    'README.md', 
    '修改汇总文档.md', 
    '00_修改对比报告.md', 
    'toc.md',
    '修改日志_女性角色.md'
]

def get_logical_order(directory):
    if not os.path.exists(directory):
        return []
    
    files = [f for f in os.listdir(directory) if f.endswith('.md') and f not in EXCLUDE_FILES]
    
    def sort_key(filename):
        if 'cover' in filename.lower():
            return -100
        match = re.match(r'(\d+)', filename)
        if match:
            num = int(match.group(1))
            if '前言' in filename:
                return num - 0.5
            return num
        if '附录' in filename:
            return 1000
        return 500
    
    return sorted(files, key=sort_key)

def merge_md():
    files = get_logical_order(SOURCE_DIR)
    if not files:
        print("Error: No valid markdown files found.")
        return

    # Use a list to store parts
    parts = []
    
    # 1. Cover
    cover_file = next((f for f in files if 'cover' in f.lower()), None)
    if cover_file:
        with open(os.path.join(SOURCE_DIR, cover_file), 'r', encoding='utf-8') as f:
            parts.append(f.read().strip())
        parts.append("

---

") 
        files.remove(cover_file)

    # 2. Table of Contents (Generated based on first headers)
    toc_lines = ["## Table of Contents
"]
    chapter_contents = []
    
    for filename in files:
        path = os.path.join(SOURCE_DIR, filename)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                raw_content = f.read().strip()
                # Find title
                title_match = re.search(r'^#\s+(.+)', raw_content, re.MULTILINE)
                if title_match:
                    title = title_match.group(1).strip()
                    clean_title = re.sub(r'[^\w\s\u4e00-\u9fa5-]', '', title)
                    anchor = clean_title.lower().strip().replace(' ', '-')
                    toc_lines.append(f"- [{title}](#{anchor})
")
                chapter_contents.append(raw_content)
        except Exception:
            pass

    parts.append("".join(toc_lines))
    parts.append("

---

")

    # 3. Add Chapters
    for content in chapter_contents:
        parts.append(content)
        parts.append("

---

")

    # 4. Write Output
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write("".join(parts))
    
    print("Successfully merged d3 files.")

if __name__ == "__main__":
    merge_md()

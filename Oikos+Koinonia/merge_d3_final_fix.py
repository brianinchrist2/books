import os
import re

# Configuration
SOURCE_DIR = 'd3'
OUTPUT_FILE = '活石的重构_完整版_d3_fixed.md'

# Files to exclude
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
            if '\u524d\u8a00' in filename: # "前言" in unicode
                return num - 0.5
            return num
        if '\u9644\u5f55' in filename: # "附录" in unicode
            return 1000
        return 500
    
    return sorted(files, key=sort_key)

def merge_md():
    files = get_logical_order(SOURCE_DIR)
    if not files:
        print("No files found.")
        return

    # Titles for the TOC
    # Using Unicode escapes for Chinese to avoid script encoding issues
    toc_header = "## \u76ee\u5f55

" # "目录"
    
    final_parts = []
    
    # 1. Process Cover
    cover_file = next((f for f in files if 'cover' in f.lower()), None)
    if cover_file:
        with open(os.path.join(SOURCE_DIR, cover_file), 'r', encoding='utf-8') as f:
            final_parts.append(f.read().strip())
        final_parts.append("

---

")
        files.remove(cover_file)

    # 2. Extract Titles for TOC and Chapters
    toc_lines = [toc_header]
    chapters = []
    
    for filename in files:
        path = os.path.join(SOURCE_DIR, filename)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                # Find the first H1 title
                title_match = re.search(r'^#\s+(.+)', content, re.MULTILINE)
                if title_match:
                    title = title_match.group(1).strip()
                    # Anchor link format
                    anchor = re.sub(r'[^\w\s\u4e00-\u9fa5-]', '', title).lower().strip().replace(' ', '-')
                    toc_lines.append(f"- [{title}](#{anchor})
")
                chapters.append(content)
        except Exception as e:
            print(f"Error reading {filename}: {e}")

    # 3. Assemble
    final_parts.append("".join(toc_lines))
    final_parts.append("

---

")
    
    for ch in chapters:
        final_parts.append(ch)
        final_parts.append("

---

")

    # 4. Write output with explicit utf-8
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write("".join(final_parts))
    
    print(f"Successfully merged into {OUTPUT_FILE}")

if __name__ == "__main__":
    merge_md()

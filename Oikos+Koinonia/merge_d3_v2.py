import os
import re

# Configuration
SOURCE_DIR = 'd3'
OUTPUT_FILE = '活石的重构_完整版_d3.md'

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

def generate_toc(files, directory):
    # Using hex representation for "Table of Contents" in Chinese to avoid encoding issues in script
    toc = ["## \u76ee\u5f55
"]
    for filename in files:
        if 'cover' in filename.lower():
            continue
        path = os.path.join(directory, filename)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    match = re.match(r'^#\s+(.+)', line)
                    if match:
                        title = match.group(1).strip()
                        # Generate anchor (keep it simple for compatibility)
                        clean_title = re.sub(r'[^\w\s\u4e00-\u9fa5-]', '', title)
                        anchor = clean_title.lower().strip().replace(' ', '-')
                        toc.append(f"- [{title}](#{anchor})")
                        break
        except Exception:
            pass
    return "
".join(toc)

def merge_md():
    files = get_logical_order(SOURCE_DIR)
    if not files:
        print("Error: No valid markdown files found.")
        return

    combined_content = []
    
    # 1. Cover
    cover_file = next((f for f in files if 'cover' in f.lower()), None)
    if cover_file:
        with open(os.path.join(SOURCE_DIR, cover_file), 'r', encoding='utf-8') as f:
            combined_content.append(f.read().strip())
        combined_content.append("

---
") 
        files.remove(cover_file)

    # 2. Table of Contents
    combined_content.append(generate_toc(files, SOURCE_DIR))
    combined_content.append("

---
")

    # 3. Chapters
    for filename in files:
        path = os.path.join(SOURCE_DIR, filename)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                combined_content.append(content)
                combined_content.append("

---")
        except Exception as e:
            print(f"Error reading {filename}: {e}")

    # 4. Write Output
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write("
".join(combined_content))
    
    print(f"Successfully merged into: {OUTPUT_FILE}")

if __name__ == "__main__":
    merge_md()

import os
import sys
from docx import Document

DOCX_DIR = os.path.dirname(os.path.abspath(__file__))

def docx_to_markdown(docx_path):
    doc = Document(docx_path)
    md_lines = []
    
    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            md_lines.append('')
            continue
        
        style_name = para.style.name if para.style else ''
        
        if style_name and 'Heading' in style_name:
            if '1' in style_name:
                md_lines.append('# ' + text)
            elif '2' in style_name:
                md_lines.append('## ' + text)
            elif '3' in style_name:
                md_lines.append('### ' + text)
            else:
                md_lines.append('## ' + text)
        else:
            md_lines.append(text)
    
    for table in doc.tables:
        md_lines.append('')
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            md_lines.append('| ' + ' | '.join(cells) + ' |')
    
    return '\n'.join(md_lines)

for f in os.listdir(DOCX_DIR):
    if f.endswith('.docx'):
        docx_path = os.path.join(DOCX_DIR, f)
        md_filename = f[:-5] + '.md'
        md_path = os.path.join(DOCX_DIR, md_filename)
        
        try:
            content = docx_to_markdown(docx_path)
            with open(md_path, 'w', encoding='utf-8') as fw:
                fw.write(content)
            print(f"Converted: {f} -> {md_filename}")
        except Exception as e:
            print(f"Error converting {f}: {e}")

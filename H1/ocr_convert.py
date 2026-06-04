#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import fitz
from PIL import Image
from pathlib import Path

pdf_path = r"D:\weiyun\3240330932\project\books\H1\基督教的兴起_一个社会学家对历史的再思_罗德尼斯塔克_z_library_sk,_1lib_sk,_z_lib_sk.pdf"
md_path = r"D:\weiyun\3240330932\project\books\H1\基督教的兴起_ocr.md"

# Open PDF
doc = fitz.open(pdf_path)
total_pages = len(doc)

lines = []
lines.append("# 基督教的兴起：一个社会学家对历史的再思")
lines.append("")

# Process each page
for i in range(total_pages):
    page_num = i + 1
    page = doc[i]
    
    lines.append(f"## 第 {page_num} 页")
    lines.append("")
    
    # Try extracting text
    text = page.get_text().strip()
    
    if text:
        lines.append(text)
    else:
        # Page has no text - this is a scanned page
        # Render to image
        pix = page.get_pixmap(dpi=200)
        mode = "RGBA" if pix.alpha else "RGB"
        img = Image.frombytes(mode, (pix.width, pix.height), pix.samples)
        
        # Try Windows OCR if available
        try:
            from Windows.Media.Ocr import OcrEngine
            from Windows.Globalization import Language
            
            lang = Language.CreateLanguage("zh-CN")
            ocr_engine = OcrEngine.TryCreateFromLanguage(lang)
            if ocr_engine:
                result = ocr_engine.RecognizeAsync(img).get()
                ocr_text = result.Text
                if ocr_text:
                    lines.append(ocr_text)
                else:
                    lines.append("[OCR failed - no text detected]")
            else:
                lines.append("[OCR not available for Chinese]")
        except Exception as e:
            lines.append(f"[Scanned page - OCR not available: {e}]")
    
    lines.append("")
    print(f"Processed page {page_num}/{total_pages}")

doc.close()

# Write to file
with open(md_path, 'w', encoding='utf-8') as f:
    f.write("\n".join(lines))

print(f"Done! Output saved to: {md_path}")
print(f"Total pages: {total_pages}")
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import fitz
from PIL import Image
from pathlib import Path
import torch

print("Loading EasyOCR...")

try:
    import easyocr
    HAS_EASYOCR = True
except Exception as e:
    HAS_EASYOCR = False
    print(f"EasyOCR not available: {e}")

if HAS_EASYOCR:
    # Initialize reader (downloads model on first run)
    print("Initializing EasyOCR reader (Chinese + English)...")
    reader = easyocr.Reader(['ch_sim', 'en'], gpu=False, verbose=False)
    print("Ready!")
else:
    print("Will use alternative method...")
    reader = None

pdf_path = r"D:\weiyun\3240330932\project\books\H1\布匿战争 罗马、迦太基与地中海霸权的争夺 (阿德里安·戈兹沃西,Adrian Goldsworthy,李小迟) (z-library.sk, 1lib.sk, z-lib.sk).pdf"
md_path = r"D:\weiyun\3240330932\project\books\H1\布匿战争_ocr.md"

# Open PDF
doc = fitz.open(pdf_path)
total_pages = len(doc)

lines = []
lines.append("# 布匿战争：罗马、迦太基与地中海霸权的争夺")
lines.append("")

# Process each page
for i in range(total_pages):
    page_num = i + 1
    page = doc[i]
    
    lines.append(f"## 第 {page_num} 页")
    lines.append("")
    
    # Try extracting text first
    text = page.get_text().strip()
    
    if text:
        lines.append(text)
    elif reader:
        try:
            # Render page to image
            pix = page.get_pixmap(dpi=150)
            mode = "RGBA" if pix.alpha else "RGB"
            img = Image.frombytes(mode, (pix.width, pix.height), pix.samples)
            
            # Save temp image
            temp_path = f"C:/temp_ocr_page_{page_num}.jpg"
            img.save(temp_path, quality=85)
            
            # OCR
            result = reader.readtext(temp_path)
            ocr_text = ' '.join([item[1] for item in result])
            
            # Clean up
            os.remove(temp_path)
            
            if ocr_text.strip():
                lines.append(ocr_text)
            else:
                lines.append("[No text detected]")
        except Exception as e:
            lines.append(f"[OCR error: {e}]")
    else:
        # Render page as image for reference
        pix = page.get_pixmap(dpi=72)
        mode = "RGBA" if pix.alpha else "RGB"
        img = Image.frombytes(mode, (pix.width, pix.height), pix.samples)
        img_path = f"D:/weiyun/3240330932/project/books/H1/images/page_{page_num:04d}.jpg"
        Path(img_path).parent.mkdir(parents=True, exist_ok=True)
        img.save(img_path, quality=75)
        lines.append(f"![Page {page_num}](images/page_{page_num:04d}.jpg)")
    
    lines.append("")
    print(f"Processed page {page_num}/{total_pages}")

doc.close()

# Write to file
with open(md_path, 'w', encoding='utf-8') as f:
    f.write("\n".join(lines))

print(f"Done! Output saved to: {md_path}")
print(f"Total pages processed: {total_pages}")
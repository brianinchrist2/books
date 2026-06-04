#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import fitz
from PIL import Image
from pathlib import Path

pdf_path = r"D:\weiyun\3240330932\project\books\H1\布匿战争 罗马、迦太基与地中海霸权的争夺 (阿德里安·戈兹沃西,Adrian Goldsworthy,李小迟) (z-library.sk, 1lib.sk, z-lib.sk).pdf"
md_path = r"D:\weiyun\3240330932\project\books\H1\布匿战争_ocr.md"
img_dir = r"D:\weiyun\3240330932\project\books\H1\images"

Path(img_dir).mkdir(parents=True, exist_ok=True)

doc = fitz.open(pdf_path)
total_pages = len(doc)

lines = []
lines.append("# 布匿战争：罗马、迦太基与地中海霸权的争夺")
lines.append("* 作者: 阿德里安·戈兹沃西 (Adrian Goldsworthy)*")
lines.append("* 译者: 李小迟")
lines.append("")
lines.append("---")
lines.append("")

text_count = 0
img_count = 0

for i in range(total_pages):
    page_num = i + 1
    page = doc[i]
    
    if page_num % 50 == 0:
        print(f"Processed {page_num}/{total_pages}")
    
    lines.append(f"## 第 {page_num} 页")
    lines.append("")
    
    text = page.get_text().strip()
    
    if text:
        lines.append(text)
        text_count += 1
    else:
        # Save page image
        pix = page.get_pixmap(dpi=150)
        mode = "RGBA" if pix.alpha else "RGB"
        img = Image.frombytes(mode, (pix.width, pix.height), pix.samples)
        img_path = f"{img_dir}/page_{page_num:04d}.jpg"
        img.save(img_path, quality=70)
        lines.append(f"![第{page_num}页](images/page_{page_num:04d}.jpg)")
        img_count += 1
    
    lines.append("")
    lines.append("---")
    lines.append("")

doc.close()

# Summary
lines.append("")
lines.append("## 转换说明")
lines.append("")
lines.append(f"- 总页数: {total_pages}")
lines.append(f"- 含文本页数: {text_count}")
lines.append(f"- 扫描/图片页数: {img_count}")
lines.append("")
lines.append("**注意**: 这是一本扫描版PDF书籍。部分页面为图片格式（扫描件），未包含可提取的文本。这些页面已转换为图片保存在于 `images/` 目录。您可以使用支持OCR的工具（如 Adobe Acrobat Pro、云PDF服务或有OCR功能的阅读器）来提取图片中的文字。")

# Write to file
with open(md_path, 'w', encoding='utf-8') as f:
    f.write("\n".join(lines))

print(f"Done!")
print(f"Total pages: {total_pages}")
print(f"Text pages: {text_count}")
print(f"Image pages: {img_count}")
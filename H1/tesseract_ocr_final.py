import os
import subprocess
import fitz
from PIL import Image
from pathlib import Path

tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
tessdata_dir = r"D:\weiyun\3240330932\project\books\H1\tessdata"

pdf_path = r"D:\weiyun\3240330932\project\books\H1\布匿战争 罗马、迦太基与地中海霸权的争夺 (阿德里安·戈兹沃西,Adrian Goldsworthy,李小迟) (z-library.sk, 1lib.sk, z-lib.sk).pdf"
md_path = r"D:\weiyun\3240330932\project\books\H1\布匿战争_final.md"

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
ocr_count = 0

for i in range(total_pages):
    page_num = i + 1
    
    if page_num % 20 == 0:
        print(f"Processing page {page_num}/{total_pages}")
    
    page = doc[i]
    
    lines.append(f"## 第 {page_num} 页")
    lines.append("")
    
    text = page.get_text().strip()
    
    if text:
        lines.append(text)
        text_count += 1
    else:
        pix = page.get_pixmap(dpi=200)
        mode = "RGBA" if pix.alpha else "RGB"
        img = Image.frombytes(mode, (pix.width, pix.height), pix.samples)
        
        temp_img = f"D:\\weiyun\\3240330932\\project\\books\\H1\\temp_page.jpg"
        img.save(temp_img, quality=85)
        
        try:
            result = subprocess.run(
                [tesseract_cmd, temp_img, "stdout",
                 "--tessdata-dir", tessdata_dir,
                 "-l", "chi_sim"],
                capture_output=True,
                
            )
            
            if result.returncode == 0 and result.stdout:
                try:
                    ocr_text = result.stdout.decode('utf-8', errors='replace').strip()
                except:
                    ocr_text = result.stdout.decode('gbk', errors='replace').strip()
                    
                if ocr_text and len(ocr_text) > 5:
                    lines.append(ocr_text)
                    ocr_count += 1
                else:
                    lines.append("[No text detected]")
            else:
                lines.append(f"[OCR error: {result.stderr.decode('utf-8', errors='replace') if result.stderr else 'Failed'}]")
                
        except Exception as e:
            lines.append(f"[OCR error: {e}]")
        
        if os.path.exists(temp_img):
            os.remove(temp_img)
    
    lines.append("")
    lines.append("---")

doc.close()

lines.append("")
lines.append("## 转换说明")
lines.append("")
lines.append(f"- 总页数: {total_pages}")
lines.append(f"- 含文本页数: {text_count}")  
lines.append(f"- OCR识别页数: {ocr_count}")
lines.append("")
lines.append("*本文件通过OCR从扫描版PDF转换生成*")

with open(md_path, 'w', encoding='utf-8') as f:
    f.write("\n".join(lines))

print(f"Done!")
print(f"Total: {total_pages}, Text: {text_count}, OCR: {ocr_count}")
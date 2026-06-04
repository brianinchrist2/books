#!/usr/bin/env python3
import os
import subprocess
import fitz
from concurrent.futures import ThreadPoolExecutor, as_completed

tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
tessdata_dir = r"D:\weiyun\3240330932\project\books\H1\tessdata"
images_dir = r"D:\weiyun\3240330932\project\books\H1\ocr_processing\images"
md_path = r"D:\weiyun\3240330932\project\books\H1\基督教的兴起_ocr.md"
pdf_path = r"D:\weiyun\3240330932\project\books\H1\基督教的兴起_一个社会学家对历史的再思_罗德尼斯塔克_z_library_sk,_1lib_sk,_z_lib_sk.pdf"

def ocr_image(img_path):
    try:
        result = subprocess.run(
            [tesseract_cmd, img_path, "stdout",
             "--tessdata-dir", tessdata_dir, "-l", "chi_sim"],
            capture_output=True, timeout=60
        )
        if result.returncode == 0 and result.stdout:
            try:
                return result.stdout.decode('utf-8', errors='replace').strip()
            except:
                return result.stdout.decode('gbk', errors='replace').strip()
        return "[OCR error]"
    except Exception as e:
        return f"[OCR error: {e}]"

os.makedirs(images_dir, exist_ok=True)

# Render pages if not already done
existing = len([f for f in os.listdir(images_dir) if f.endswith('.jpg')])
print(f"Images in directory: {existing}")

doc = fitz.open(pdf_path)
total_pages = len(doc)
print(f"PDF pages: {total_pages}")

if existing < total_pages:
    print("Step 1: Rendering PDF pages to images...")
    for i in range(total_pages):
        page_num = i + 1
        page = doc[i]
        pix = page.get_pixmap(dpi=200)
        out_path = os.path.join(images_dir, f"page_{page_num:04d}.jpg")
        pix.save(out_path)
        if page_num % 50 == 0:
            print(f"  Rendered {page_num}/{total_pages}")
    print("Rendering complete.")

# OCR
print("Step 2: Running Tesseract OCR...")
files = sorted([f for f in os.listdir(images_dir) if f.endswith('.jpg')],
               key=lambda x: int(x.split('_')[1].split('.')[0]))

results = {}
with ThreadPoolExecutor(max_workers=4) as executor:
    future_to_file = {executor.submit(ocr_image, os.path.join(images_dir, f)): (i+1, f) for i, f in enumerate(files)}
    done = 0
    for future in as_completed(future_to_file):
        page_num, fname = future_to_file[future]
        results[page_num] = future.result()
        done += 1
        if done % 50 == 0:
            print(f"  OCR progress: {done}/{total_pages}")

print(f"OCR complete. Processed {len(results)} pages.")

# Build markdown
lines = []
lines.append("# 基督教的兴起：一个社会学家对历史的再思")
lines.append("* 作者: 罗德尼·斯塔克 (Rodney Stark)")
lines.append("")
lines.append("---")
lines.append("")

ocr_count = 0
for page_num in range(1, total_pages + 1):
    lines.append(f"## 第 {page_num} 页")
    lines.append("")
    text = results.get(page_num, "[No result]")
    if text and text not in ("[OCR error]", "[No result]") and len(text) > 5:
        lines.append(text)
        ocr_count += 1
    else:
        lines.append(text)
    lines.append("")
    lines.append("---")

lines.append("")
lines.append("## 转换说明")
lines.append("")
lines.append(f"- 总页数: {total_pages}")
lines.append(f"- OCR识别页数: {ocr_count}")
lines.append("")
lines.append("*本文件通过OCR从扫描版PDF转换生成*")

with open(md_path, 'w', encoding='utf-8') as f:
    f.write("\n".join(lines))

print(f"Done! OCR: {ocr_count}/{total_pages}")
print(f"Output: {md_path}")
doc.close()

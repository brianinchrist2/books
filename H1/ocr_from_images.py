import os
import subprocess

tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
tessdata_dir = r"D:\weiyun\3240330932\project\books\H1\tessdata"
images_dir = r"D:\weiyun\3240330932\project\books\H1\images"
md_path = r"D:\weiyun\3240330932\project\books\H1\布匿战争_final.md"

lines = []
lines.append("# 布匿战争：罗马、迦太基与地中海霸权的争夺")
lines.append("* 作者: 阿德里安·戈兹沃西 (Adrian Goldsworthy)")
lines.append("* 译者: 李小迟")
lines.append("")
lines.append("---")
lines.append("")

files = sorted([f for f in os.listdir(images_dir) if f.endswith('.jpg')])
total = len(files)
ocr_count = 0

for idx, fname in enumerate(files):
    page_num = idx + 1
    
    if page_num % 50 == 0:
        print(f"Processing page {page_num}/{total}")
    
    img_path = os.path.join(images_dir, fname)
    
    lines.append(f"## 第 {page_num} 页")
    lines.append("")
    
    try:
        result = subprocess.run(
            [tesseract_cmd, img_path, "stdout",
             "--tessdata-dir", tessdata_dir,
             "-l", "chi_sim"],
            capture_output=True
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
            err = result.stderr.decode('utf-8', errors='replace') if result.stderr else "Failed"
            lines.append(f"[OCR error: {err}]")
            
    except Exception as e:
        lines.append(f"[OCR error: {e}]")
    
    lines.append("")
    lines.append("---")

lines.append("")
lines.append("## 转换说明")
lines.append("")
lines.append(f"- 总页数: {total}")
lines.append(f"- OCR识别页数: {ocr_count}")
lines.append("")
lines.append("*本文件通过OCR从扫描版PDF转换生成*")

with open(md_path, 'w', encoding='utf-8') as f:
    f.write("\n".join(lines))

print(f"Done! Total: {total}, OCR: {ocr_count}")
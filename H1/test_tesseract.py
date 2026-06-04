import os
import pytesseract

tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

print("Tesseract version:", pytesseract.get_tesseract_version())

os.environ["TESSDATA_PREFIX"] = r"D:\weiyun\3240330932\project\books\H1\tessdata"
print("TESSDATA_PREFIX:", os.environ.get("TESSDATA_PREFIX"))

try:
    langs = pytesseract.get_languages()
    print("Languages:", langs)
except Exception as e:
    print("Error getting languages:", e)

from PIL import Image

img = Image.new('RGB', (200, 100), color='white')
img.save(r"D:\weiyun\3240330932\project\books\H1\test.jpg")

try:
    text = pytesseract.image_to_string(r"D:\weiyun\3240330932\project\books\H1\test.jpg", lang='eng')
    print("OCR test result:", repr(text))
except Exception as e:
    print("OCR error:", e)
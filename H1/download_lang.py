import urllib.request
import shutil
import os

temp_dir = r"D:\weiyun\3240330932\project\books\H1\tessdata"
os.makedirs(temp_dir, exist_ok=True)

# Download chi_sim
url = "https://github.com/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata"
dest = os.path.join(temp_dir, "chi_sim.traineddata")

print("Downloading chi_sim.traineddata...")
try:
    urllib.request.urlretrieve(url, dest)
    print(f"Downloaded: {os.path.getsize(dest)//1024} KB")
except Exception as e:
    print(f"Error: {e}")

# Copy to Tesseract
tesseract_dir = r"C:\Program Files\Tesseract-OCR\tessdata"
try:
    shutil.copy(dest, tesseract_dir)
    print("Copied to Tesseract directory")
except Exception as e:
    print(f"Copy error (will use temp dir): {e}")

print("Done!")
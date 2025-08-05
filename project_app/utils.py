# utils.py
from PIL import Image
import os

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg'}

def save_and_compress(file, filename, upload_folder):
    path = os.path.join(upload_folder, filename)
    img = Image.open(file)
    img = img.convert('RGB')  # Ensure JPEG compatible
    img.save(path, format='JPEG', optimize=True, quality=40)

    # Reduce file size to under 50KB if necessary
    size_kb = os.path.getsize(path) / 1024
    quality = 35
    while size_kb > 50 and quality > 10:
        img.save(path, format='JPEG', optimize=True, quality=quality)
        size_kb = os.path.getsize(path) / 1024
        quality -= 5

    return filename
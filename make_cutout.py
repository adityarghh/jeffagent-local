from pathlib import Path
from rembg import remove
from PIL import Image

src_file = next(Path(".").glob("raw_figurine.*"), None)
if not src_file:
    raise SystemExit("Save the image as raw_figurine.jpg or raw_figurine.png in C:\\Users\\adiwi\\my-agent first.")

img = Image.open(src_file)
out = remove(img)
out.save("figurine.png")
print("Saved transparent cutout to figurine.png")

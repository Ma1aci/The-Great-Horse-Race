"""Create Windows icon files from the detailed horse-head artwork."""
from PIL import Image, ImageDraw, ImageChops
from pathlib import Path

root = Path(__file__).resolve().parent
icon = Image.open(root / "assets" / "horse_head_icon.png").convert("RGBA")
mask = Image.new("L", icon.size, 0)
ImageDraw.Draw(mask).ellipse((65, 65, 447, 447), fill=255)
icon.putalpha(ImageChops.multiply(icon.getchannel("A"), mask))
icon.save(root / "derby_icon.png")
icon.save(root / "derby_icon.ico", format="ICO",
           sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
print("Detailed horse-head icon created.")

"""Small card faces for menus (deck builder, collection, shop). Run after the bake: python3 tools/cards/thumbs.py"""
import os, glob
from PIL import Image
os.makedirs("assets/cards/thumb", exist_ok=True)
for p in sorted(glob.glob("assets/cards/*.png")):
    im = Image.open(p).convert("RGBA")
    im.resize((200, 280), Image.LANCZOS).save("assets/cards/thumb/" + os.path.basename(p), optimize=True)
print("thumbs ok")

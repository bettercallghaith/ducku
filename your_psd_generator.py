# FULL PSD GENERATION ENGINE
import requests
from io import BytesIO
from psd_tools import PSDImage
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from pathlib import Path

PSD_PATH = "template.psd"
FONT_PATH = "aljazeera.ttf"
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

IMAGE_LAYER_NAME = "backegoundimage{to_be_replaced}"
TEXT_LAYER_NAME = "text"

def enforce_lines(text):
    words = text.split()
    l1 = " ".join(words[:4])
    l2 = " ".join(words[4:8])
    l3 = " ".join(words[8:10]) if len(words) > 8 else ""
    return [l1, l2, l3]

def generate_image(image_url, headline_text):
    psd = PSDImage.open(PSD_PATH)

    image_layer = text_layer = None
    for l in psd.descendants():
        if l.name == IMAGE_LAYER_NAME:
            image_layer = l
        if l.name == TEXT_LAYER_NAME:
            text_layer = l

    img = Image.open(BytesIO(requests.get(image_url).content)).convert("RGBA")

    ix1, iy1, ix2, iy2 = image_layer.bbox
    img = img.resize((ix2-ix1, iy2-iy1), Image.LANCZOS)

    bg_vis, text_vis = image_layer.visible, text_layer.visible
    image_layer.visible = False
    text_layer.visible = False

    base = psd.composite().convert("RGBA")

    image_layer.visible, text_layer.visible = bg_vis, text_vis

    canvas = Image.new("RGBA", base.size)
    canvas.paste(img, (ix1, iy1), img)
    canvas.alpha_composite(base)

    lines = enforce_lines(headline_text)
    shaped = [arabic_reshaper.reshape(l) for l in lines if l]

    font = ImageFont.truetype(FONT_PATH, 69)
    draw = ImageDraw.Draw(canvas)
    tx1, ty1, tx2, ty2 = text_layer.bbox

    y = ty1
    for line in shaped:
        draw.text((tx2, y), line, font=font, fill=(0,0,0), anchor="ra")
        y += 80

    out = OUTPUT_DIR / "result.png"
    canvas.resize((2160, 3840), Image.LANCZOS).save(out)
    return str(out), lines

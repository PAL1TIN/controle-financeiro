from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

destino = Path("core/static/core/icons")
destino.mkdir(parents=True, exist_ok=True)

for tamanho in (192, 512):
    img = Image.new("RGB", (tamanho, tamanho), "#1a7f5a")
    draw = ImageDraw.Draw(img)
    try:
        fonte = ImageFont.truetype("arialbd.ttf", int(tamanho * 0.42))
    except OSError:
        fonte = ImageFont.load_default(size=int(tamanho * 0.42))
    draw.text((tamanho / 2, tamanho / 2), "R$", fill="white", font=fonte, anchor="mm")
    img.save(destino / f"icon-{tamanho}.png")

print("Ícones criados!")
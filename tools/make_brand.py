"""Generate original My Portfolio marks (Pillow, development-only)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

out = Path(__file__).resolve().parents[1] / "custom_components/my_portfolio/brand"
out.mkdir(exist_ok=True)
icon = Image.new("RGBA", (512, 512))
d = ImageDraw.Draw(icon)
d.rounded_rectangle((0, 0, 511, 511), radius=106, fill="#101D2B")
d.rounded_rectangle((5, 5, 506, 506), radius=101, outline="#344A5D", width=5)
d.rounded_rectangle((181, 108, 331, 193), radius=22, outline="#94AABB", width=18)
d.rounded_rectangle((78, 165, 434, 413), radius=42, fill="#192D3E", outline="#9DB2C2", width=13)
d.line((101, 244, 411, 244), fill="#526C80", width=5)
pts = [(137, 348), (209, 296), (270, 320), (371, 256)]
d.line(pts, fill="#48E3A3", width=19, joint="curve")
for x,y in pts:
    d.ellipse((x-10,y-10,x+10,y+10),fill="#48E3A3")
d.line((340,256,371,256,371,287), fill="#48E3A3", width=15, joint="curve")
icon.save(out / "icon@2x.png", optimize=True)
icon.resize((256,256), Image.Resampling.LANCZOS).save(out / "icon.png", optimize=True)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 154)
label = "My Portfolio"
width = int(font.getlength(label))
for variant,color in (("", "#172939"), ("dark_", "#EDF5FC")):
    logo = Image.new("RGBA", (512+72+width+4, 512))
    logo.paste(icon, (0,0))
    draw = ImageDraw.Draw(logo)
    draw.text((584,256),label,font=font,fill=color,anchor="lm")
    logo.save(out / (variant+"logo@2x.png"), optimize=True)
    logo.resize((logo.width//2,256),Image.Resampling.LANCZOS).save(out / (variant+"logo.png"),optimize=True)

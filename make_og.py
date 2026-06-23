"""Generate a 1200x630 Open Graph share image for the Axiomera site (neon theme)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

W, H = 1200, 630

def font(paths, size):
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()

FW = "C:/Windows/Fonts/"
serif_bold = font([FW+"georgiab.ttf", FW+"timesbd.ttf", FW+"constanb.ttf"], 150)
sans_med   = font([FW+"seguisb.ttf", FW+"segoeui.ttf", FW+"arial.ttf"], 34)
sans_small = font([FW+"segoeui.ttf", FW+"arial.ttf"], 26)
mono_small = font([FW+"consola.ttf", FW+"cour.ttf", FW+"arial.ttf"], 24)

# ---- background: vertical gradient ----
bg = Image.new("RGB", (W, H))
top, bot = (8, 0, 18), (26, 0, 51)
for y in range(H):
    t = y / H
    r = int(top[0] + (bot[0]-top[0]) * t)
    g = int(top[1] + (bot[1]-top[1]) * t)
    b = int(top[2] + (bot[2]-top[2]) * t)
    for x in range(0, W, W):  # whole row
        pass
    ImageDraw.Draw(bg).line([(0, y), (W, y)], fill=(r, g, b))

draw = ImageDraw.Draw(bg, "RGBA")

# ---- synthwave sun (behind wordmark) ----
sun_cx, sun_cy, sun_r = W//2, 300, 150
sun = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(sun)
for i in range(sun_r, 0, -1):
    t = i / sun_r
    col = (int(191*(1-t)+255*t), int(0*(1-t)+40*t), int(255*(1-t)+120*t), 255)
    sd.ellipse([sun_cx-i, sun_cy-i, sun_cx+i, sun_cy+i], fill=col)
# cut horizontal bands in lower half of the sun
for k, yb in enumerate(range(sun_cy, sun_cy+sun_r, 14)):
    bh = 4 + k
    sd.rectangle([sun_cx-sun_r, yb, sun_cx+sun_r, yb+bh], fill=(0, 0, 0, 0))
sun = sun.filter(ImageFilter.GaussianBlur(1))
bg.paste(sun, (0, 0), sun)
draw = ImageDraw.Draw(bg, "RGBA")

# ---- perspective grid floor ----
horizon = 430
gcol = (136, 0, 255, 70)
for gx in range(-10, 21):
    x_top = W//2 + (gx) * 28
    x_bot = W//2 + (gx) * 150
    draw.line([(x_top, horizon), (x_bot, H)], fill=gcol, width=1)
yy = horizon
step = 6
while yy < H:
    draw.line([(0, yy), (W, yy)], fill=gcol, width=1)
    step *= 1.32
    yy += step

# horizon glow line
draw.line([(0, horizon), (W, horizon)], fill=(255, 0, 170, 180), width=2)

# ---- wordmark with glow ----
def centered_text_with_glow(text, fnt, cy, fill, glow, glow_alpha=200, blur=12):
    tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    bbox = td.textbbox((0, 0), text, font=fnt)
    tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
    tx = (W - tw)//2 - bbox[0]
    ty = cy - th//2 - bbox[1]
    # glow layer
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).text((tx, ty), text, font=fnt, fill=glow + (glow_alpha,))
    gl = gl.filter(ImageFilter.GaussianBlur(blur))
    bg.paste(gl, (0, 0), gl)
    # sharp text
    ImageDraw.Draw(bg, "RGBA").text((tx, ty), text, font=fnt, fill=fill)

centered_text_with_glow("AXIOMERA", serif_bold, 270, (240, 232, 255, 255), (191, 0, 255), 220, 16)

# ---- kicker (top) ----
draw.text((70, 60), "// LOKESH  KHANDELWAL", font=mono_small, fill=(0, 255, 255, 230))

# ---- tagline (below wordmark) ----
def centered(text, fnt, y, fill):
    bbox = draw.textbbox((0, 0), text, font=fnt)
    draw.text(((W-(bbox[2]-bbox[0]))//2 - bbox[0], y), text, font=fnt, fill=fill)

centered("Real systems, frameworks & prototypes — built from first principles.",
         sans_med, 470, (200, 180, 230, 255))
centered("Pharma · Neuro · Aerospace · Bio          Dubai, UAE",
         sans_small, 540, (136, 120, 160, 255))

# left/right neon edge accents
draw.rectangle([0, 0, 6, H], fill=(191, 0, 255, 255))
draw.rectangle([W-6, 0, W, H], fill=(0, 255, 255, 200))

bg.save("og-image.png", "PNG")
print("wrote og-image.png", bg.size)

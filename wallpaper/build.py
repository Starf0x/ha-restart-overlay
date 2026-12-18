"""Build the 'Home Assistant restarting' phone wallpaper.

One command makes all three outputs in wallpaper/output/:
    python wallpaper/build.py
        ha-restarting-wallpaper.png  still, 1179x2556 (iPhone 15 Pro portrait)
        ha-restarting-wallpaper.mp4  3 s seamless loop, 30 fps, H.264 (1178 wide: H.264 needs even sizes)
        ha-restarting-wallpaper.gif  same loop as GIF (usable as the overlay image, see readme)
        ha-restarting-wallpaper-landscape.png/.mp4/.gif  2560x1080 (21:9) version with the full rings
            (for desktops/tablets in landscape; the overlay picks it by screen shape)

Needs: Python 3 + Pillow, ffmpeg on PATH. Version 0.0.53, 2026-12-18 (landscape variant added).
Merged from make_wallpaper.py + animate_wallpaper.py (session 2026-12-14); paths made relative.
"""
import math, os, shutil, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# Layout is designed in portrait units (1179 wide, ring centre y=1000). Other variants are drawn on a
# virtual canvas of the right shape in these units (DY shifts the design down), then scaled to size.
W, H, DY = 1179, 2556, 0
FPS, N = 30, 90  # 3 s loop
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")
NAME = "ha-restarting-wallpaper"

ACCENT = (65, 189, 245)
ACCENT_LIGHT = (140, 220, 255)
WHITE = (255, 255, 255)
MUTED = (178, 200, 222)
CX, CY = W // 2, 1000

VARIANTS = [
    # suffix, final size, mp4 size (H.264 needs even), design scale (final px per design unit)
    ("", (1179, 2556), (1178, 2556), 1.0),
    # 21:9 so ultrawide screens are filled; the overlay shows it with "cover", so 16:9 crops only empty sides
    ("-landscape", (2560, 1080), (2560, 1080), 0.55),
]


def setup(size, scale):
    """Set the virtual canvas for one variant; content block (ring top..dots) is centred vertically."""
    global W, H, DY, CX, CY
    W, H = round(size[0] / scale), round(size[1] / scale)
    DY = 0 if scale == 1.0 else H // 2 - 1280  # 1280 = middle of ring top (770) .. dots (1790)
    CX, CY = W // 2, 1000 + DY
R, LW = 230, 34


def font(bold, size):
    names = (["C:/Windows/Fonts/segoeuib.ttf", "DejaVuSans-Bold.ttf"] if bold
             else ["C:/Windows/Fonts/segoeui.ttf", "DejaVuSans.ttf"])
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            pass
    sys.exit("No usable font found (Segoe UI or DejaVu Sans).")


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def static_layers():
    """Background, glow, rings and text: identical in still and animation."""
    base = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(base)
    top, bot = (12, 30, 54), (3, 7, 16)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    img = base.convert("RGBA")

    glow = layer()
    ImageDraw.Draw(glow).ellipse([CX - 560, CY - 560, CX + 560, CY + 560], fill=ACCENT + (110,))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(200)))

    rings = layer()
    rd = ImageDraw.Draw(rings)
    for Rr, a in [(300, 70), (420, 45), (560, 28), (720, 16)]:
        rd.ellipse([CX - Rr, CY - Rr, CX + Rr, CY + Rr], outline=ACCENT + (a,), width=3)
    img = Image.alpha_composite(img, rings)

    f_head, f_sub, f_label = font(True, 124), font(False, 56), font(True, 40)
    txt = layer()
    td = ImageDraw.Draw(txt)

    def centred(text, f, y, fill):
        td.text(((W - td.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)

    def spaced(text, f, y, fill, spacing):
        widths = [td.textlength(c, font=f) for c in text]
        x = (W - (sum(widths) + spacing * (len(text) - 1))) / 2
        for c, cw in zip(text, widths):
            td.text((x, y), c, font=f, fill=fill)
            x += cw + spacing

    spaced("HOME ASSISTANT", f_label, 1330 + DY, ACCENT_LIGHT + (255,), 8)
    centred("Restarting", f_head, 1400 + DY, WHITE + (255,))
    centred("Please wait a moment.", f_sub, 1580 + DY, MUTED + (255,))
    centred("Your home will be back shortly.", f_sub, 1650 + DY, MUTED + (255,))
    return Image.alpha_composite(img, txt)


def frame(static, start, sweep, glow_r, glow_a, dot_alphas):
    img = static.copy()
    cg = layer()
    ImageDraw.Draw(cg).ellipse([CX - glow_r, CY - glow_r, CX + glow_r, CY + glow_r], fill=ACCENT + (glow_a,))
    img = Image.alpha_composite(img, cg.filter(ImageFilter.GaussianBlur(40)))

    sp = layer()
    sd = ImageDraw.Draw(sp)
    sd.ellipse([CX - R, CY - R, CX + R, CY + R], outline=ACCENT + (45,), width=LW)
    end = start + sweep
    sd.arc([CX - R, CY - R, CX + R, CY + R], start=start, end=end, fill=ACCENT_LIGHT + (255,), width=LW)
    for ang in (start, end):  # round caps
        x = CX + R * math.cos(math.radians(ang))
        y = CY + R * math.sin(math.radians(ang))
        sd.ellipse([x - LW / 2, y - LW / 2, x + LW / 2, y + LW / 2], fill=ACCENT_LIGHT + (255,))
    img = Image.alpha_composite(img, sp)

    dot = layer()
    dd = ImageDraw.Draw(dot)
    dd.ellipse([CX - 34, CY - 34, CX + 34, CY + 34], fill=ACCENT_LIGHT + (255,))
    for k, a in enumerate(dot_alphas):  # three-dot indicator
        x = CX - 70 + k * 70
        dd.ellipse([x - 13, 1790 + DY - 13, x + 13, 1790 + DY + 13], fill=ACCENT_LIGHT + (a,))
    return Image.alpha_composite(img, dot).convert("RGB")


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def build(suffix, size, mp4_size, scale):
    setup(size, scale)
    static = static_layers()
    fit = (lambda im: im) if scale == 1.0 else (lambda im: im.resize(size, Image.LANCZOS))

    png = os.path.join(OUT, NAME + suffix + ".png")
    fit(frame(static, -90, 290, 70, 200, (255, 150, 70))).save(png, optimize=True)
    print("saved", png)

    tmp = tempfile.mkdtemp(prefix="ha-wallpaper-")
    try:
        for i in range(N):
            t = i / N
            pulse = 0.5 + 0.5 * math.sin(2 * math.pi * t)
            dots = []
            for k in range(3):
                phase = (t * 3 - k) % 3
                dots.append(int(70 + 185 * max(0.0, 1 - min(phase, 3 - phase))))
            fit(frame(static, -90 + 360 * t, 290, 60 + 30 * pulse, int(120 + 110 * pulse), dots)) \
                .save(os.path.join(tmp, f"f{i:03d}.png"))
        src = ["-framerate", str(FPS), "-i", os.path.join(tmp, "f%03d.png")]

        mp4 = os.path.join(OUT, NAME + suffix + ".mp4")
        ffmpeg(*src, "-vf", "scale=%d:%d" % mp4_size, "-c:v", "libx264", "-pix_fmt", "yuv420p",
               "-crf", "20", "-movflags", "+faststart", mp4)
        print("saved", mp4)

        gif = os.path.join(OUT, NAME + suffix + ".gif")
        ffmpeg(*src, "-filter_complex",
               "[0:v]split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
               "-loop", "0", gif)
        print("saved", gif)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found on PATH.")
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]  # optional: "landscape" or "portrait" to build just one
    for v in VARIANTS:
        if not only or ("landscape" if v[0] else "portrait") in only:
            build(*v)


if __name__ == "__main__":
    main()

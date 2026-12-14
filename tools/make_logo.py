"""Animated + static logo for Rings of Ascension: Fusion.
Usage: python3 -I make_logo.py <ring_textures_dir> <out_dir>
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TEX, OUT = sys.argv[1], sys.argv[2]

PAIRS = [('strength', 'speed'), ('fire_resistance', 'water_breathing'),
         ('regeneration', 'jump_boost'), ('undying', 'flight')]
FRAMES_PER_PAIR = 15
N_FRAMES = FRAMES_PER_PAIR * len(PAIRS)


def ring8(name):
    im = Image.open(os.path.join(TEX, f'ring_{name}.png')).convert('RGBA').crop((0, 0, 16, 16))
    return im.crop((4, 4, 12, 12))


def fused(a, b):
    A, B = ring8(a), ring8(b)
    out = Image.new('RGBA', (8, 8))
    out.paste(A.crop((0, 0, 4, 8)), (0, 0))
    out.paste(B.crop((4, 0, 8, 8)), (4, 0))
    return out, A, B


def accent(img, half):
    """Brightest saturated colour of one half of a ring (for its glow)."""
    px = [p for (x, y), p in zip(((x, y) for y in range(8) for x in range(8)), img.get_flattened_data() if hasattr(img,'get_flattened_data') else img.getdata())
          if p[3] and ((x < 4) == (half == 0))]
    px = [p for p in px if max(p[:3]) > 60]
    if not px:
        return (200, 120, 255)
    px.sort(key=lambda p: max(p[:3]) - min(p[:3]) + max(p[:3]) * 0.5, reverse=True)
    r, g, b = [sum(p[i] for p in px[:6]) / len(px[:6]) for i in range(3)]
    m = max(r, g, b, 1)
    return tuple(int(min(255, c * 255 / m)) for c in (r, g, b))


def radial_bg(n):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.sqrt((x - n / 2) ** 2 + (y - n / 2) ** 2) / (n * 0.72)
    d = np.clip(d, 0, 1)[..., None]
    inner = np.array([92, 36, 140], np.float32)
    outer = np.array([12, 6, 26], np.float32)
    rgb = inner * (1 - d) + outer * d
    a = np.full((n, n, 1), 255, np.float32)
    return Image.fromarray(np.concatenate([rgb, a], -1).astype(np.uint8), 'RGBA')


def rays_layer(n, angle_deg, count=12):
    """Alternating gold / magenta light rays fading outwards."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    cx = cy = n / 2
    ang = (np.degrees(np.arctan2(y - cy, x - cx)) - angle_deg) % 360
    seg = 360 / count
    k = (ang // seg).astype(np.int32)
    f = (ang % seg) / seg
    beam = np.clip(1 - np.abs(f - 0.5) / 0.26, 0, 1) ** 0.8  # soft-edged wedge
    r = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / (n / 2)
    fade = np.clip(1.15 - r, 0, 1) ** 1.3
    alpha = beam * fade
    gold = np.array([255, 214, 120], np.float32)
    mag = np.array([255, 110, 230], np.float32)
    col = np.where((k % 2 == 0)[..., None], gold, mag)
    a = (alpha * 185)[..., None]
    return Image.fromarray(np.concatenate([col, a], -1).astype(np.uint8), 'RGBA')


def star(draw, cx, cy, r, color):
    s = r * 0.28
    draw.polygon([(cx, cy - r), (cx + s, cy - s), (cx + r, cy), (cx + s, cy + s),
                  (cx, cy + r), (cx - s, cy + s), (cx - r, cy), (cx - s, cy - s)], fill=color)


SPARKS = [(0.20, 0.19, 0.00), (0.80, 0.23, 0.33), (0.83, 0.79, 0.66), (0.17, 0.77, 0.15),
          (0.50, 0.09, 0.50), (0.91, 0.52, 0.80), (0.08, 0.48, 0.40)]


def render(n, t, pair_idx, since_switch, static=False):
    """t in [0,1) over the whole loop; since_switch = frames since the pair changed."""
    img = radial_bg(n)
    img.alpha_composite(rays_layer(n, t * 60))  # 12 rays -> 30deg symmetry, 60deg/loop seamless

    a, b = PAIRS[pair_idx]
    ring, A, B = fused(a, b)
    ca, cb = accent(ring, 0), accent(ring, 1)

    pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * len(PAIRS))
    pop = 1.0 if static else 1.0 + 0.16 * math.exp(-since_switch / 2.2)
    S = int(round(n * 0.075 * pop))  # pixel size
    size = 8 * S
    x0 = (n - size) // 2
    y0 = (n - size) // 2

    # two-coloured glow behind the ring (quarter size blur)
    q = n // 4
    glow = Image.new('RGBA', (q, q), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gr = size / 4 * (0.78 + 0.08 * pulse)
    c = q / 2
    gd.pieslice([c - gr, c - gr, c + gr, c + gr], 90, 270, fill=ca + (235,))
    gd.pieslice([c - gr, c - gr, c + gr, c + gr], 270, 90, fill=cb + (235,))
    glow = glow.filter(ImageFilter.GaussianBlur(q * 0.07)).resize((n, n), Image.BILINEAR)
    img.alpha_composite(glow)

    # drop shadow + ring
    big = ring.resize((size, size), Image.NEAREST)
    sh = Image.new('RGBA', big.size, (0, 0, 0, 0))
    sh.putalpha(big.split()[3].point(lambda v: 150 if v else 0))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(S * 0.35)), (x0 + S // 3, y0 + S // 2))
    # outer silhouette only (hole filled): flood-fill transparent pixels from the border
    a8 = [[ring.getpixel((x, y))[3] > 0 for x in range(8)] for y in range(8)]
    outside = [[False] * 8 for _ in range(8)]
    stack = [(x, y) for x in range(8) for y in (0, 7)] + [(x, y) for y in range(8) for x in (0, 7)]
    while stack:
        x, y = stack.pop()
        if 0 <= x < 8 and 0 <= y < 8 and not a8[y][x] and not outside[y][x]:
            outside[y][x] = True
            stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    solid = Image.new('L', (8, 8), 0)
    for y in range(8):
        for x in range(8):
            if not outside[y][x]:
                solid.putpixel((x, y), 255)
    mask = Image.new('L', (n, n), 0)
    mask.paste(solid.resize((size, size), Image.NEAREST), (x0, y0))
    mask = mask.filter(ImageFilter.MaxFilter(2 * max(1, int(S * 0.13)) + 1))
    light = lambda c: tuple(int(v + (255 - v) * 0.55) for v in c)
    rim = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    rim.paste(light(ca) + (255,), (0, 0, n // 2, n), mask.crop((0, 0, n // 2, n)))
    rim.paste(light(cb) + (255,), (n // 2, 0, n, n), mask.crop((n // 2, 0, n, n)))
    img.alpha_composite(rim.filter(ImageFilter.GaussianBlur(S * 0.5)))
    img.alpha_composite(rim)
    img.alpha_composite(big, (x0, y0))

    # glowing fusion seam down the middle
    seam = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    sd = ImageDraw.Draw(seam)
    w = max(2, int(S * (0.16 + 0.08 * pulse)))
    top, bot = y0 - S * 0.5, y0 + size + S * 0.5
    sd.rectangle([n // 2 - 3 * w, top, n // 2 + 3 * w, bot], fill=(255, 150, 250, 255))
    seam_glow = seam.filter(ImageFilter.GaussianBlur(S * (0.45 + 0.25 * pulse)))
    img.alpha_composite(seam_glow)
    core = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(core).rectangle([n // 2 - w // 2, top + S * 0.3, n // 2 + w // 2, bot - S * 0.3],
                                   fill=(255, 255, 255, 255))
    img.alpha_composite(core.filter(ImageFilter.GaussianBlur(1)))
    img.alpha_composite(core)

    # burst on pair switch: expanding ring of sparks + white flash
    if not static and since_switch < 3:
        if since_switch < 3:
            flash = Image.new('RGBA', (n, n), (255, 255, 255, int(150 * (1 - since_switch / 3))))
            img.alpha_composite(flash)
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    # static logo (512, used in-game + CurseForge)
    render(512, 0.13, 0, 99, static=True).convert('RGB').save(os.path.join(OUT, 'ringsfusion_logo.png'))
    # animated GIF (400x400)
    frames = []
    for f in range(N_FRAMES):
        frames.append(render(400, f / N_FRAMES, f // FRAMES_PER_PAIR, f % FRAMES_PER_PAIR).convert('RGB'))
    frames = frames[6:] + frames[:6]  # start on a normal frame, not the flash
    pal = [fr.quantize(colors=96, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for fr in frames]
    pal[0].save(os.path.join(OUT, 'ringsfusion_logo.gif'), save_all=True, append_images=pal[1:],
                duration=60, loop=0, disposal=1)
    # light GIF: fewer frames, ONE global palette, full frames (friendlier to thumbnailers)
    lite_per_pair = 10
    lite = [render(400, f / (lite_per_pair * len(PAIRS)), f // lite_per_pair, (f % lite_per_pair) * 1.5).convert('RGB')
            for f in range(lite_per_pair * len(PAIRS))]
    lite = lite[5:] + lite[:5]  # start on a normal frame, not the flash
    sheet = Image.new('RGB', (400, 400 * len(lite)))
    for i, fr in enumerate(lite):
        sheet.paste(fr, (0, 400 * i))
    palimg = sheet.resize((200, 200 * len(lite))).quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    lq = [fr.quantize(palette=palimg, dither=Image.Dither.NONE) for fr in lite]
    lq[0].save(os.path.join(OUT, 'ringsfusion_logo_lite.gif'), save_all=True, append_images=lq[1:],
               duration=100, loop=0, disposal=0, optimize=False)

if __name__ == '__main__':
    main()

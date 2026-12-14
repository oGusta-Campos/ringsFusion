"""Subtle animated logo for Rings of Ascension: Fusion.
Uses the real fused-ring textures (with their in-game animations) and a calm background.
Usage: python3 -I tools/make_logo.py src/main/resources/assets/ringsfusion/textures/item/fused <out_dir>
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FUSED, OUT = sys.argv[1], sys.argv[2]

PAIRS = ['strength__speed', 'flight__undying', 'luck__health']
TICKS_PER_FRAME = 3            # 1 GIF frame = 3 game ticks = exactly 1 ring animation frame
FRAME_MS = 100                 # every frame 100 ms (even cadence) -> rings 1.5x game speed
FRAMES_PER_PAIR = 13           # 1.3 s per pair; 3 pairs = 39 frames (CurseForge seems to cap animated avatars near ~50)
FADE = 3                       # crossfade frames between pairs
N = 400


class Fused:
    """A fused texture with its mcmeta timeline; frame(tick) -> 16x16 RGBA."""
    def __init__(self, key):
        self.key = key
        img = Image.open(os.path.join(FUSED, key + '.png')).convert('RGBA')
        self.frames = [img.crop((0, 16 * i, 16, 16 * i + 16)) for i in range(img.height // 16)]
        meta = os.path.join(FUSED, key + '.png.mcmeta')
        if os.path.exists(meta):
            a = json.load(open(meta))['animation']
            self.timeline = [(f['index'], f['time']) for f in a['frames']]
            self.interp = a.get('interpolate', False)
        else:
            self.timeline, self.interp = [(0, 1)], False
        self.cycle = sum(t for _, t in self.timeline)

    def frame(self, tick):
        t = tick % self.cycle
        for k, (idx, dur) in enumerate(self.timeline):
            if t < dur:
                cur = self.frames[idx]
                if False and self.interp and len(self.timeline) > 1:
                    nxt = self.frames[self.timeline[(k + 1) % len(self.timeline)][0]]
                    return Image.blend(cur, nxt, t / dur)  # same blending idea as the game
                return cur
            t -= dur
        return self.frames[0]

    def accent(self, half):
        f = self.frames[0].crop((4, 4, 12, 12))
        px = [f.getpixel((x, y)) for y in range(8) for x in range(8) if (x < 4) == (half == 0)]
        px = [p for p in px if p[3] and max(p[:3]) > 60]
        if not px:
            return (190, 120, 255)
        px.sort(key=lambda p: max(p[:3]) - min(p[:3]) + max(p[:3]) * 0.5, reverse=True)
        r, g, b = [sum(p[i] for p in px[:6]) / len(px[:6]) for i in range(3)]
        m = max(r, g, b, 1)
        return tuple(int(min(255, c * 255 / m)) for c in (r, g, b))


def background():
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    d = np.clip(np.sqrt((x - N / 2) ** 2 + (y - N / 2) ** 2) / (N * 0.75), 0, 1)[..., None]
    inner = np.array([46, 26, 72], np.float32)
    outer = np.array([13, 9, 22], np.float32)
    rgb = inner * (1 - d) + outer * d
    # very faint static rays
    ang = (np.degrees(np.arctan2(y - N / 2, x - N / 2)) + 360) % 30 / 30
    beam = np.clip(1 - np.abs(ang - 0.5) / 0.3, 0, 1) * np.clip(1 - d[..., 0] * 1.1, 0, 1)
    rgb += beam[..., None] * 10
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')


BG = background()
S = 25                     # pixel size: whole 16 px texture fits the 400 px canvas (ring = 200 px)
X0 = (N - 16 * S) // 2


def glow_layer(fused):
    """Soft, low-alpha two-tone glow just around the ring."""
    q = N // 4
    g = Image.new('RGBA', (q, q), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    r = 8 * S / 4 * 0.62
    c = q / 2
    ca, cb = fused.accent(0), fused.accent(1)
    d.pieslice([c - r, c - r, c + r, c + r], 90, 270, fill=ca + (95,))
    d.pieslice([c - r, c - r, c + r, c + r], 270, 90, fill=cb + (95,))
    return g.filter(ImageFilter.GaussianBlur(q * 0.06)).resize((N, N), Image.BILINEAR)


SEAM = (255, 245, 255)


def base_layer(fused):
    """Background + soft glow: static for each pair."""
    img = BG.copy()
    img.alpha_composite(glow_layer(fused))
    return img.convert('RGB')


def put_ring(base_rgb, tex16):
    img = base_rgb.convert('RGBA')
    img.alpha_composite(tex16.resize((16 * S, 16 * S), Image.NEAREST), (X0, X0))
    d = ImageDraw.Draw(img)
    w = max(2, S // 6)
    d.rectangle([N // 2 - w // 2, X0 + 4 * S + S // 2, N // 2 + w // 2, X0 + 12 * S - S // 2], fill=SEAM + (255,))
    return img.convert('RGB')


def main():
    os.makedirs(OUT, exist_ok=True)
    pairs = [Fused(k) for k in PAIRS]
    global GLOW_CACHE
    bases = {p.key: base_layer(p) for p in pairs}

    # ---- palette: exact ring colours + seam, the rest for background/glow
    ring_cols = {SEAM}
    for p in pairs:
        for f in p.frames:
            for px in (f.get_flattened_data() if hasattr(f, 'get_flattened_data') else f.getdata()):
                if px[3] > 0:
                    ring_cols.add(px[:3])
    ring_cols = sorted(ring_cols)
    if len(ring_cols) > 150:
        tmp = Image.new('RGB', (len(ring_cols), 1)); tmp.putdata(ring_cols)
        tmp = tmp.quantize(colors=150, method=Image.Quantize.MEDIANCUT).convert('RGB')
        ring_cols = sorted(set(tmp.getdata()))
    free = 256 - len(ring_cols)
    sheet = Image.new('RGB', (N, N * len(pairs)))
    for i, p in enumerate(pairs):
        sheet.paste(bases[p.key], (0, N * i))
    bgpal = sheet.quantize(colors=free, method=Image.Quantize.MEDIANCUT).getpalette()[:free * 3]
    flat = [c for rgb in ring_cols for c in rgb] + bgpal
    flat += [0] * (768 - len(flat))
    palimg = Image.new('P', (1, 1)); palimg.putpalette(flat)
    print('ring colours', len(ring_cols), 'background colours', free)

    # dither each static base once (smooth gradient, no flicker), then add rings exactly
    qbases = {k: b.quantize(palette=palimg, dither=Image.Dither.FLOYDSTEINBERG).convert('RGB') for k, b in bases.items()}

    frames = []
    for pi, p in enumerate(pairs):
        nxt = pairs[(pi + 1) % len(pairs)]
        for f in range(FRAMES_PER_PAIR):
            cur = put_ring(qbases[p.key], p.frame(f * TICKS_PER_FRAME))
            k = f - (FRAMES_PER_PAIR - FADE)
            if k >= 0:
                cur = Image.blend(cur, put_ring(qbases[nxt.key], nxt.frame(0)), (k + 1) / (FADE + 1))
            frames.append(cur)

    q = [fr.quantize(palette=palimg, dither=Image.Dither.NONE) for fr in frames]
    # Pillow merges identical consecutive frames into one long frame; CurseForge's converter
    # stutters on uneven delays. Make every frame unique by flipping one corner pixel between
    # two near-identical background colours (invisible), so all frames stay at FRAME_MS.
    corner = q[0].getpixel((0, 0))
    pal_rgb = [tuple(flat[i * 3:i * 3 + 3]) for i in range(256)]
    c0 = pal_rgb[corner]
    alt = min((i for i in range(256) if i != corner),
              key=lambda i: sum((a - b) ** 2 for a, b in zip(pal_rgb[i], c0)))
    for i, fr in enumerate(q):
        fr.putpixel((0, 0), corner if i % 2 == 0 else alt)
    q[0].save(os.path.join(OUT, 'ringsfusion_logo.gif'), save_all=True, append_images=q[1:],
              duration=FRAME_MS, loop=0, disposal=0, optimize=False)

    # static logo for the mod list (first pair, first frame, 512 px)
    put_ring(bases[pairs[0].key], pairs[0].frame(0)).resize((512, 512), Image.NEAREST).save(
        os.path.join(OUT, 'ringsfusion_logo.png'))
    print('frames', len(frames))

if __name__ == '__main__':
    main()

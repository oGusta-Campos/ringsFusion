"""CurseForge gallery images for Rings of Ascension: Fusion (1920x1080).
Usage: python3 -I make_promo.py <ringsofascension textures dir> <fused textures dir> <out dir>
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RING_TEX, FUSED_TEX, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 1920, 1080
PIX = '/home/claude/fonts/PressStart2P.ttf'
SANS_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

ORDER = ['fire_resistance', 'invisibility', 'regeneration', 'slow_falling', 'strength', 'water_breathing',
         'speed', 'night_vision', 'jump_boost', 'mining', 'luck', 'dolphin', 'magnetism', 'flight',
         'poison_resistance', 'hungerless', 'growth', 'knockback_resistance', 'health', 'sponge',
         'lava_sponge', 'experience', 'water_walking', 'wither', 'undying', 'slow_resistance', 'steadfast_steps']
SHORT = {'fire_resistance': 'Fire Resistance', 'invisibility': 'Invisibility', 'regeneration': 'Regeneration',
         'slow_falling': 'Slow Falling', 'strength': 'Strength', 'water_breathing': 'Water Breathing',
         'speed': 'Speed', 'night_vision': 'Night Vision', 'jump_boost': 'Jump Boost', 'mining': 'Mining',
         'luck': 'Luck', 'dolphin': 'Dolphin', 'magnetism': 'Magnetism', 'flight': 'Flight',
         'poison_resistance': 'Poison Resistance', 'hungerless': 'Hungerless', 'growth': 'Growth',
         'knockback_resistance': 'Knockback Res.', 'health': 'Max Health', 'sponge': 'Sponge',
         'lava_sponge': 'Lava Sponge', 'experience': 'Experience', 'water_walking': 'Water Walking',
         'wither': 'Wither', 'undying': 'Undying', 'slow_resistance': 'Slowness Res.',
         'steadfast_steps': 'Steadfast Steps'}
TIERS = [('COMMON', 5, (200, 200, 200), ['experience', 'jump_boost', 'night_vision', 'slow_resistance', 'steadfast_steps', 'water_walking']),
         ('RARE', 10, (90, 170, 255), ['dolphin', 'fire_resistance', 'invisibility', 'knockback_resistance', 'lava_sponge', 'slow_falling', 'speed', 'sponge', 'water_breathing']),
         ('EPIC', 15, (200, 110, 255), ['growth', 'magnetism', 'mining', 'poison_resistance', 'strength', 'wither']),
         ('LEGENDARY', 20, (255, 190, 60), ['health', 'hungerless', 'luck', 'regeneration']),
         ('MYTHIC', 25, (255, 90, 110), ['flight', 'undying'])]

GOLD = (255, 214, 110)
TEXT = (238, 232, 255)
DIM = (178, 166, 205)
PURPLE = (214, 150, 255)


def font(path, size):
    return ImageFont.truetype(path, size)


def background():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.clip(np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.55) / H) ** 2) / 0.75, 0, 1)[..., None]
    rgb = np.array([52, 30, 82], np.float32) * (1 - d) + np.array([14, 10, 24], np.float32) * d
    img = Image.fromarray(rgb.astype(np.uint8), 'RGB').convert('RGBA')
    # faint pixel grid, like a crafting table surface
    grid = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(grid)
    for gx in range(0, W, 48):
        g.line([(gx, 0), (gx, H)], fill=(255, 255, 255, 7))
    for gy in range(0, H, 48):
        g.line([(0, gy), (W, gy)], fill=(255, 255, 255, 7))
    img.alpha_composite(grid)
    return img


def sprite(path, size, crop=(1, 1, 15, 15)):
    # first frame, without the empty border, so the ring fills the box
    im = Image.open(path).convert('RGBA').crop(crop)
    return im.resize((size, size), Image.NEAREST)


def ring(name, size, crop=(1, 1, 15, 15)):
    return sprite(os.path.join(RING_TEX, f'ring_{name}.png'), size, crop)


def fused(a, b, size):
    ia, ib = ORDER.index(a), ORDER.index(b)
    if ia > ib:
        a, b = b, a
    return sprite(os.path.join(FUSED_TEX, f'{a}__{b}.png'), size)


def glow(img, cx, cy, r, color, alpha=110):
    q = Image.new('RGBA', (W // 4, H // 4), (0, 0, 0, 0))
    ImageDraw.Draw(q).ellipse([cx / 4 - r / 4, cy / 4 - r / 4, cx / 4 + r / 4, cy / 4 + r / 4], fill=color + (alpha,))
    img.alpha_composite(q.filter(ImageFilter.GaussianBlur(r / 16)).resize((W, H), Image.BILINEAR))


def text_c(d, cx, y, s, f, fill, shadow=True):
    w = d.textlength(s, font=f)
    if shadow:
        d.text((cx - w / 2 + 4, y + 4), s, font=f, fill=(0, 0, 0, 160))
    d.text((cx - w / 2, y), s, font=f, fill=fill)


def slot(img, cx, cy, size, sprite_img, border=(120, 100, 160)):
    d = ImageDraw.Draw(img)
    pad = size // 8
    box = [cx - size / 2 - pad, cy - size / 2 - pad, cx + size / 2 + pad, cy + size / 2 + pad]
    d.rounded_rectangle(box, radius=18, fill=(24, 16, 38, 230), outline=border, width=4)
    img.alpha_composite(sprite_img, (int(cx - size / 2), int(cy - size / 2)))


def title(img, s, sub=None):
    d = ImageDraw.Draw(img)
    text_c(d, W / 2, 70, s, font(PIX, 52), GOLD)
    if sub:
        text_c(d, W / 2, 160, sub, font(SANS_B, 36), DIM, shadow=False)


def footer(img):
    d = ImageDraw.Draw(img)
    text_c(d, W / 2, H - 62, 'RINGS OF ASCENSION: FUSION', font(PIX, 20), (150, 130, 190), shadow=False)


# ---------------------------------------------------------------- 1. how it works
def how_it_works():
    img = background()
    title(img, 'FUSE TWO RINGS INTO ONE', 'Combine any two different rings in an anvil')
    S = 256
    y = 520
    xs = [330, 790, 1520]
    glow(img, xs[0], y, 360, (120, 220, 255))
    glow(img, xs[1], y, 360, (255, 200, 80))
    glow(img, xs[2], y, 440, (220, 150, 255), 140)
    slot(img, xs[0], y, S, ring('flight', S))
    slot(img, xs[1], y, S, ring('undying', S))
    slot(img, xs[2], y, S, fused('flight', 'undying', S), border=(230, 170, 255))
    d = ImageDraw.Draw(img)
    text_c(d, (xs[0] + xs[1]) / 2, y - 40, '+', font(PIX, 72), TEXT)
    # arrow
    ax0, ax1 = 1010, 1290
    d.rectangle([ax0, y - 10, ax1 - 40, y + 10], fill=GOLD)
    d.polygon([(ax1 - 50, y - 40), (ax1, y), (ax1 - 50, y + 40)], fill=GOLD)
    text_c(d, (ax0 + ax1) / 2, y - 90, 'ANVIL', font(PIX, 26), GOLD)
    text_c(d, (ax0 + ax1) / 2, y + 45, '50 levels', font(SANS_B, 34), (140, 255, 90))
    nf = font(SANS_B, 34)
    text_c(d, xs[0], y + S / 2 + 60, 'Ring of Flight', nf, TEXT)
    text_c(d, xs[1], y + S / 2 + 60, 'Ring of Undying', nf, TEXT)
    text_c(d, xs[2], y + S / 2 + 60, 'Fused Ring', nf, PURPLE)
    text_c(d, xs[2], y + S / 2 + 105, '(Flight + Undying)', font(SANS, 30), DIM, shadow=False)
    text_c(d, W / 2, 900, 'Both effects stay active at full strength', font(SANS_B, 40), GOLD)
    footer(img)
    return img


# ---------------------------------------------------------------- 2. showcase
def showcase():
    img = background()
    title(img, 'EVERY PAIR HAS ITS OWN SPRITE', 'Left half from one ring, right half from the other: 351 combinations')
    pairs = [('flight', 'undying'), ('strength', 'speed'), ('fire_resistance', 'water_breathing'),
             ('luck', 'health'), ('regeneration', 'jump_boost'), ('night_vision', 'mining'),
             ('magnetism', 'experience'), ('poison_resistance', 'wither'), ('sponge', 'lava_sponge'),
             ('dolphin', 'water_walking'), ('invisibility', 'slow_falling'), ('growth', 'hungerless')]
    cols, rows = 6, 2
    S = 196
    cw, ch = 290, 330
    x0 = W / 2 - cw * (cols - 1) / 2
    y0 = 390
    d = ImageDraw.Draw(img)
    nf = font(SANS_B, 22)
    for i, (a, b) in enumerate(pairs):
        cx = x0 + (i % cols) * cw
        cy = y0 + (i // cols) * ch
        slot(img, cx, cy, S, fused(a, b, S))
        text_c(d, cx, cy + S / 2 + 40, SHORT[a], nf, TEXT, shadow=False)
        text_c(d, cx, cy + S / 2 + 68, '+ ' + SHORT[b], nf, DIM, shadow=False)
    footer(img)
    return img


# ---------------------------------------------------------------- 3. cost table
def costs():
    img = background()
    title(img, 'XP COST BY RARITY', 'Fusion cost = cost of ring A + cost of ring B')
    d = ImageDraw.Draw(img)
    S = 84
    y = 262
    for name, cost, color, rings in TIERS:
        d.rounded_rectangle([140, y - 12, W - 140, y + S + 12], radius=16, fill=(24, 16, 38, 200),
                            outline=color + (160,), width=3)
        d.text((180, y + S / 2 - 12), name, font=font(PIX, 30), fill=color)
        d.text((560, y + S / 2 - 24), f'{cost} levels', font=font(SANS_B, 40), fill=TEXT)
        x = 860
        for r in rings:
            img.alpha_composite(ring(r, S, (2, 2, 14, 14)), (x, y))
            x += S + 14
        y += S + 44
    text_c(d, W / 2, y + 30, 'Flight + Night Vision = 30 levels     Flight + Undying = 50 levels',
           font(SANS_B, 34), GOLD)
    footer(img)
    return img


os.makedirs(OUT, exist_ok=True)
for name, fn in (('1-how-it-works', how_it_works), ('2-fused-rings', showcase), ('3-xp-costs', costs)):
    fn().convert('RGB').save(os.path.join(OUT, f'ringsfusion-{name}.png'))
print('done')

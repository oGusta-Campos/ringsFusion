"""Generate fused-ring textures, models and the override list.
Left half (x < 8) comes from ring A, right half from ring B.
Usage: python3 -I tools/gen_fused_textures.py <extracted Rings of Ascension jar> src/main/resources
"""
import json, math, os, sys
from PIL import Image

SRC_ROOT = sys.argv[1]   # extracted Rings of Ascension jar (source textures)
OUT_ROOT = sys.argv[2]   # addon resources root
NS = 'ringsfusion'
ITEM = 'fused_ring'
SRC_TEX = os.path.join(SRC_ROOT, 'assets', 'ringsofascension', 'textures', 'item')
TEX = os.path.join(OUT_ROOT, 'assets', NS, 'textures', 'item')
MOD = os.path.join(OUT_ROOT, 'assets', NS, 'models', 'item')

# MUST match FusedRings.ORDER in Java (ModItems registration order)
ORDER = [
    'ring_fire_resistance', 'ring_invisibility', 'ring_regeneration', 'ring_slow_falling',
    'ring_strength', 'ring_water_breathing', 'ring_speed', 'ring_night_vision',
    'ring_jump_boost', 'ring_mining', 'ring_luck', 'ring_dolphin', 'ring_magnetism',
    'ring_flight', 'ring_poison_resistance', 'ring_hungerless', 'ring_growth',
    'ring_knockback_resistance', 'ring_health', 'ring_sponge', 'ring_lava_sponge',
    'ring_experience', 'ring_water_walking', 'ring_wither', 'ring_undying',
    'ring_slow_resistance', 'ring_steadfast_steps',
]


def load(name):
    img = Image.open(os.path.join(SRC_TEX, name + '.png')).convert('RGBA')
    n = img.height // 16
    frames = [img.crop((0, 16 * i, 16, 16 * i + 16)) for i in range(n)]
    meta_path = os.path.join(SRC_TEX, name + '.png.mcmeta')
    if not os.path.exists(meta_path):
        return frames, [(0, 1)], False
    anim = json.load(open(meta_path))['animation']
    ft = anim.get('frametime', 1)
    seq = anim.get('frames', list(range(n)))
    timeline = []
    for f in seq:
        if isinstance(f, dict):
            timeline.append((f['index'], f.get('time', ft)))
        else:
            timeline.append((f, ft))
    return frames, timeline, anim.get('interpolate', False)


def combine(a, b):
    fa, ta, ia = a
    fb, tb, ib = b
    animated = len(ta) > 1 or len(tb) > 1
    if not animated:
        return [half(fa[ta[0][0]], fb[tb[0][0]])], None
    ca = sum(d for _, d in ta)
    cb = sum(d for _, d in tb)
    L = ca * cb // math.gcd(ca, cb)

    def boundaries(tl, cyc):
        out, t = [], 0
        while t < L:
            for idx, d in tl:
                out.append((t, idx)); t += d
        return out

    ba, bb = boundaries(ta, ca), boundaries(tb, cb)
    times = sorted(set([t for t, _ in ba] + [t for t, _ in bb]))
    segs = []
    pa = pb = 0
    for k, t in enumerate(times):
        while pa + 1 < len(ba) and ba[pa + 1][0] <= t: pa += 1
        while pb + 1 < len(bb) and bb[pb + 1][0] <= t: pb += 1
        end = times[k + 1] if k + 1 < len(times) else L
        segs.append((ba[pa][1], bb[pb][1], end - t))
    uniq, images, frames = {}, [], []
    for x, y, d in segs:
        if (x, y) not in uniq:
            uniq[(x, y)] = len(images)
            images.append(half(fa[x], fb[y]))
        frames.append({'index': uniq[(x, y)], 'time': d})
    meta = {'animation': {'interpolate': bool(ia or ib), 'frames': frames}}
    return images, meta


def half(left, right):
    out = Image.new('RGBA', (16, 16))
    pl, pr, po = left.load(), right.load(), out.load()
    for y in range(16):
        for x in range(16):
            po[x, y] = pl[x, y] if x < 8 else pr[x, y]
    return out


def save(images, meta, path):
    sheet = Image.new('RGBA', (16, 16 * len(images)))
    for i, im in enumerate(images):
        sheet.paste(im, (0, 16 * i))
    sheet.save(path + '.png')
    if meta:
        json.dump(meta, open(path + '.png.mcmeta', 'w'), separators=(',', ':'))


def main():
    os.makedirs(TEX, exist_ok=True); os.makedirs(MOD, exist_ok=True)
    os.makedirs(os.path.join(TEX, 'fused'), exist_ok=True)
    os.makedirs(os.path.join(MOD, 'fused'), exist_ok=True)
    data = {n: load(n) for n in ORDER}
    overrides = []
    idx = 0
    stats = []
    for i in range(len(ORDER)):
        for j in range(i + 1, len(ORDER)):
            a, b = ORDER[i], ORDER[j]
            key = f'{a[5:]}__{b[5:]}'
            images, meta = combine(data[a], data[b])
            save(images, meta, os.path.join(TEX, 'fused', key))
            stats.append((len(images), len(meta['animation']['frames']) if meta else 0, key))
            json.dump({'parent': 'item/generated',
                       'textures': {'layer0': f'{NS}:item/fused/{key}'}},
                      open(os.path.join(MOD, 'fused', key + '.json'), 'w'), indent=2)
            idx += 1
            overrides.append({'predicate': {'custom_model_data': idx},
                              'model': f'{NS}:item/fused/{key}'})
    # fallback (no CustomModelData): speed | strength desaturated
    base = half(data['ring_speed'][0][0], data['ring_strength'][0][0])
    gray = base.convert('LA').convert('RGBA')
    gray.putalpha(base.split()[3])
    gray.save(os.path.join(TEX, ITEM + '.png'))
    json.dump({'parent': 'item/generated',
               'textures': {'layer0': f'{NS}:item/{ITEM}'},
               'overrides': overrides},
              open(os.path.join(MOD, ITEM + '.json'), 'w'), indent=1)
    stats.sort(reverse=True)
    print('pairs', idx, 'max unique frames', stats[:3],
          'total frames', sum(s[0] for s in stats))


main()

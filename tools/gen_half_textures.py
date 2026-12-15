"""Generate per-ring half textures + models for Rings of Ascension: Fusion.
Each ring gets item/half/left_<ring> (pixels x < 8) and item/half/right_<ring> (pixels x >= 8),
keeping every animation frame and the original .mcmeta, so fused rings animate exactly like
the original rings and each half can get its own ring's enchantment glint colour.
Usage: python3 -I tools/gen_half_textures.py <extracted Rings of Ascension jar> src/main/resources
"""
import json, os, shutil, sys
from PIL import Image

SRC_ROOT, OUT_ROOT = sys.argv[1], sys.argv[2]
NS = 'ringsfusion'
SRC_TEX = os.path.join(SRC_ROOT, 'assets', 'ringsofascension', 'textures', 'item')
TEX = os.path.join(OUT_ROOT, 'assets', NS, 'textures', 'item', 'half')
MOD = os.path.join(OUT_ROOT, 'assets', NS, 'models', 'item', 'half')

# MUST match ItemFusedRing.ORDER
ORDER = [
    'ring_fire_resistance', 'ring_invisibility', 'ring_regeneration', 'ring_slow_falling',
    'ring_strength', 'ring_water_breathing', 'ring_speed', 'ring_night_vision',
    'ring_jump_boost', 'ring_mining', 'ring_luck', 'ring_dolphin', 'ring_magnetism',
    'ring_flight', 'ring_poison_resistance', 'ring_hungerless', 'ring_growth',
    'ring_knockback_resistance', 'ring_health', 'ring_sponge', 'ring_lava_sponge',
    'ring_experience', 'ring_water_walking', 'ring_wither', 'ring_undying',
    'ring_slow_resistance', 'ring_steadfast_steps',
]


def main():
    os.makedirs(TEX, exist_ok=True)
    os.makedirs(MOD, exist_ok=True)
    for ring in ORDER:
        src = os.path.join(SRC_TEX, ring + '.png')
        img = Image.open(src).convert('RGBA')
        short = ring[5:]
        for side in ('left', 'right'):
            out = img.copy()
            px = out.load()
            for y in range(out.height):
                for x in range(out.width):
                    if (side == 'left') != (x % 16 < 8):
                        px[x, y] = (0, 0, 0, 0)
            name = f'{side}_{short}'
            out.save(os.path.join(TEX, name + '.png'))
            if os.path.exists(src + '.mcmeta'):
                shutil.copyfile(src + '.mcmeta', os.path.join(TEX, name + '.png.mcmeta'))
            json.dump({'parent': 'item/generated', 'textures': {'layer0': f'{NS}:item/half/{name}'}},
                      open(os.path.join(MOD, name + '.json'), 'w'), indent=2)
    print('half textures:', 2 * len(ORDER))


main()

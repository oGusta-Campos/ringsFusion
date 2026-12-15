<p align="center">
  <img src="docs/ringsfusion_logo.gif" width="160" alt="Rings of Ascension: Fusion">
</p>

<h1 align="center">Rings of Ascension: Fusion</h1>

<p align="center">
  An addon for <a href="https://www.curseforge.com/minecraft/mc-mods/rings-of-ascension">Rings of Ascension</a>.<br>
  Fuse two rings in an anvil into one ring that keeps <b>both effects at full strength</b>.
</p>

---

## Features

- **Anvil fusion:** put a ring in each anvil slot and take a **Fused Ring**.
- **Both effects, no reduction:** each ring keeps working normally inside the fused ring, including Ring of Undying (it shares its cooldown with the normal ring) and the poison, slowness and wither immunities.
- **Up to 2 rings** per fused ring. A fused ring can't be fused again.
- **A fused sprite for every pair:** the left half comes from the first ring and the right half from the second, and each half keeps its own ring's colored enchantment glint. Animated rings stay animated.
- **Clear tooltip** showing that it's two rings fused into one, which ring is on each half, and each ring's effect.
- **Rename while fusing:** whatever you type in the anvil becomes the fused ring's name.
- **JEI and EMI support:** every possible fusion shows up as an anvil recipe. Press **U** on a ring to see what it can be fused with, or **R** on a Fused Ring to see all fusions. Both are optional.

### XP cost

The cost is the sum of both rings, based on the rarity Rings of Ascension gives each ring (`data/ringsofascension/loot_modifiers/<rarity>`):

| Rarity | Cost | Rings |
|---|---|---|
| Common | 5 | Night Vision, Experience, Jump Boost, Water Walking, Slowness Resistance, Steadfast Steps |
| Rare | 10 | Speed, Fire Resistance, Water Breathing, Slow Falling, Invisibility, Dolphin, Knockback Resistance, Sponge, Lava Sponge |
| Epic | 15 | Strength, Mining, Magnetism, Growth, Poison Resistance, Wither |
| Legendary | 20 | Health, Regeneration, Luck, Hungerless |
| Mythic | 25 | Flight, Undying |

For example, Flight + Night Vision costs **30 levels** and Flight + Undying costs **50**. Fusions above 40 levels are allowed, and the anvil shows the real cost instead of "Too Expensive!".

## Requirements

- Minecraft **1.20.1**, Forge **47+**
- [Rings of Ascension](https://www.curseforge.com/minecraft/mc-mods/rings-of-ascension) **2.0.0+**
- [Curios API](https://www.curseforge.com/minecraft/mc-mods/curios)

Required on both the client and the server.

Optional: [JEI](https://www.curseforge.com/minecraft/mc-mods/jei) or [EMI](https://www.curseforge.com/minecraft/mc-mods/emi) to browse the fusions as anvil recipes.

## Building

```sh
./gradlew build
```

The mod jar is written to `build/libs/`. Java 17 is required; Gradle downloads Forge, Curios (from `maven.theillusivec4.top`), Rings of Ascension (from the Modrinth Maven), and the JEI and EMI APIs automatically.

### How it works

| File | What it does |
|---|---|
| `item/ItemFusedRing.java` | The fused ring item. It stores both rings in NBT (`FusedRings`) and forwards every Curios hook (tick, equip, unequip, attributes) to both rings. |
| `FusionEvents.java` | Anvil fusion (cost and rename), plus Undying and the effect immunities for fused rings. |
| `FusionRecipes.java`, `compat/jei/`, `compat/emi/` | Lists every possible fusion and shows it as an anvil recipe in JEI and EMI. These classes are only loaded when JEI or EMI is installed. |
| `mixin/AnvilScreenMixin.java` | Lifts the client's "Too Expensive!" label for fused rings. It's optional, so the mod still loads if it fails to apply. |
| `client/` | Draws the fused ring as two render passes (left half of ring A, right half of ring B), so each half gets its own ring's glint color. Client only. |
| `tools/gen_half_textures.py` | Generates the 54 per-ring half textures (with the original animations) used for that. |
| `tools/gen_fused_textures.py` | Generates the 351 pre-made half-and-half textures (a fallback if the two-pass model can't load), their models and the `custom_model_data` overrides. |

If Rings of Ascension adds new rings, add them to `ORDER` and `FUSION_COST` in `ItemFusedRing`, add them to `ORDER` in the generator, and run both generators again:

```sh
python3 -I tools/gen_fused_textures.py <extracted RingsOfAscension jar> src/main/resources
python3 -I tools/gen_half_textures.py <extracted RingsOfAscension jar> src/main/resources
```

The texture generator needs Python 3 and Pillow.

## Credits & license

- Rings of Ascension and its ring textures are by **[Focamacho](https://github.com/Focamacho/RingsOfAscension)**, under the MIT License. The fused ring sprites are made from those textures.
- This addon is © 2026 Gustavo Campos Moreira (Gusta), under the [MIT License](LICENSE), which also includes the original copyright notice for the textures.

This addon is not affiliated with the original mod.

---

### Português

Addon para o **Rings of Ascension**. Junte dois anéis diferentes numa **bigorna** e receba um **Anel Fundido** que aplica **os dois efeitos por completo**. A sprite é um anel só, metade de cada um. O custo em XP depende da raridade de cada anel (5 a 25 cada; por exemplo, Voo + Visão Noturna = 30). Dá pra renomear na hora de fundir. Com JEI ou EMI, todas as fusões aparecem como receitas de bigorna. Requer Minecraft 1.20.1, Forge, Rings of Ascension e Curios.

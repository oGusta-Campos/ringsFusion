# Rings of Ascension: Fusion

**An addon for [Rings of Ascension](https://www.curseforge.com/minecraft/mc-mods/rings-of-ascension).** Fuse two rings into one, and keep both effects.

Ring slots are limited, and some rings are too good to take off. With this addon you can combine two different rings in an **anvil** to make a single **Fused Ring**. It applies **both effects at full strength**, exactly as if you were wearing the two rings.

## Features

- **Anvil fusion:** put a ring in each anvil slot and take the Fused Ring.
- **Both effects, no reduction:** every ring keeps working normally inside a fused ring, including Ring of Undying (it shares its cooldown with the normal ring) and the poison, slowness and wither immunities.
- **Up to 2 rings per fused ring.** A fused ring can't be fused again.
- **A fused sprite for every pair:** the ring is drawn as one ring, with the left half from the first ring and the right half from the second. Each half keeps its own ring's colored enchantment glint, and animated rings stay animated.
- **Clear tooltip:** shows that it's two rings fused into one and which ring is on each half, with each ring's effect.
- **Rename while fusing:** type a name in the anvil and the fused ring gets it.
- **JEI and EMI support:** every possible fusion shows up as an anvil recipe. Press **U** on a ring to see what it can be fused with, or **R** on a Fused Ring to see all fusions.

## XP cost

The cost is the sum of both rings, based on the rarity Rings of Ascension gives each ring:

| Rarity | Cost | Rings |
|---|---|---|
| Common | 5 | Night Vision, Experience, Jump Boost, Water Walking, Slowness Resistance, Steadfast Steps |
| Rare | 10 | Speed, Fire Resistance, Water Breathing, Slow Falling, Invisibility, Dolphin, Knockback Resistance, Sponge, Lava Sponge |
| Epic | 15 | Strength, Mining, Magnetism, Growth, Poison Resistance, Wither |
| Legendary | 20 | Health, Regeneration, Luck, Hungerless |
| Mythic | 25 | Flight, Undying |

Example: Flight + Night Vision costs **30 levels**, and Flight + Undying costs **50 levels**. Fusions above 40 levels are allowed, and the anvil shows the real cost instead of "Too Expensive!".

## Requirements

- Minecraft **1.20.1**, Forge **47+**
- **Rings of Ascension** (2.0.0+)
- **Curios API**

Required on both the client and the server.

Optional: **JEI** or **EMI** to browse the fusions as anvil recipes.

## Notes

- Wearing the same effect twice (for example, a Ring of Health plus a fused ring containing Health) doesn't stack, just like wearing two identical rings in Rings of Ascension.
- Fused rings don't appear in the creative tab. You can only get them by fusing.

## Credits

Rings of Ascension and its ring textures are by **Focamacho** (MIT License). The fused sprites are made from those textures. This addon is not affiliated with the original mod.

---

### Português

Addon para o **Rings of Ascension**. Junte dois anéis diferentes numa **bigorna** e receba um **Anel Fundido** que aplica **os dois efeitos por completo**. A sprite é um anel só: a metade esquerda é de um anel e a direita é do outro. O custo em XP depende da raridade de cada anel (5 a 25 cada; por exemplo, Voo + Visão Noturna = 30). Dá pra renomear o anel na hora de fundir. Com JEI ou EMI, todas as fusões aparecem como receitas de bigorna. Requer Minecraft 1.20.1, Forge, Rings of Ascension e Curios.

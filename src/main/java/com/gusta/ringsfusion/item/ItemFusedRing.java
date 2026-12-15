package com.gusta.ringsfusion.item;

import com.focamacho.ringsofascension.item.ItemRingBase;
import com.gusta.ringsfusion.RingsFusion;

import com.focamacho.ringsofascension.client.GlintRenderTypes;
import com.focamacho.ringsofascension.init.ModItems;
import com.google.common.collect.HashMultimap;
import com.google.common.collect.Multimap;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraftforge.common.capabilities.Capability;
import net.minecraftforge.common.capabilities.ICapabilityProvider;
import net.minecraftforge.common.util.LazyOptional;
import net.minecraftforge.registries.ForgeRegistries;
import top.theillusivec4.curios.api.CuriosCapability;
import top.theillusivec4.curios.api.SlotContext;
import top.theillusivec4.curios.api.type.capability.ICurio;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.UUID;

/**
 * Rings of Ascension: Fusion - a ring made of two Rings of Ascension rings (combined in an anvil).
 * Every hook is forwarded to BOTH component rings, so both effects apply at full strength.
 */
public class ItemFusedRing extends ItemRingBase {

    public static final String NBT_KEY = "FusedRings";

    /** Same order as ModItems registration; MUST match the generated model overrides. */
    public static final List<String> ORDER = Arrays.asList(
            "ring_fire_resistance", "ring_invisibility", "ring_regeneration", "ring_slow_falling",
            "ring_strength", "ring_water_breathing", "ring_speed", "ring_night_vision",
            "ring_jump_boost", "ring_mining", "ring_luck", "ring_dolphin", "ring_magnetism",
            "ring_flight", "ring_poison_resistance", "ring_hungerless", "ring_growth",
            "ring_knockback_resistance", "ring_health", "ring_sponge", "ring_lava_sponge",
            "ring_experience", "ring_water_walking", "ring_wither", "ring_undying",
            "ring_slow_resistance", "ring_steadfast_steps");

    /**
     * XP-level cost each ring adds to a fusion, based on the rarity the mod itself gives it
     * (data/ringsofascension/loot_modifiers/&lt;rarity&gt;/):
     * common 5, rare 10, epic 15, legendary 20, mythic 25.  Fusion cost = cost(A) + cost(B).
     */
    public static final java.util.Map<String, Integer> FUSION_COST = new java.util.HashMap<>();
    static {
        for (String r : new String[]{"ring_experience", "ring_jump_boost", "ring_night_vision",
                "ring_slow_resistance", "ring_steadfast_steps", "ring_water_walking"})
            FUSION_COST.put(r, 5);    // common
        for (String r : new String[]{"ring_dolphin", "ring_fire_resistance", "ring_invisibility",
                "ring_knockback_resistance", "ring_lava_sponge", "ring_slow_falling", "ring_speed",
                "ring_sponge", "ring_water_breathing"})
            FUSION_COST.put(r, 10);   // rare
        for (String r : new String[]{"ring_growth", "ring_magnetism", "ring_mining",
                "ring_poison_resistance", "ring_strength", "ring_wither"})
            FUSION_COST.put(r, 15);   // epic
        for (String r : new String[]{"ring_health", "ring_hungerless", "ring_luck", "ring_regeneration"})
            FUSION_COST.put(r, 20);   // legendary
        for (String r : new String[]{"ring_flight", "ring_undying"})
            FUSION_COST.put(r, 25);   // mythic
    }

    /** XP levels this ring adds to a fusion (defaults to 10 for anything unknown). */
    public static int fusionCost(Item ring) {
        ResourceLocation id = ForgeRegistries.ITEMS.getKey(ring);
        if (id == null) return 10;
        return FUSION_COST.getOrDefault(id.getPath(), 10);
    }

    public ItemFusedRing(Properties properties) {
        super(properties, null, () -> true, GlintRenderTypes.MAGENTA);
        // Not a "normal" ring: keep it out of the creative tab / ring list.
        ModItems.allRings.remove(this);
    }

    // ------------------------------------------------------------------ helpers

    /** Index of a ring in ORDER, or -1 if it can't be fused. */
    public static int orderIndex(Item item) {
        if (!(item instanceof ItemRingBase) || item instanceof ItemFusedRing) return -1;
        ResourceLocation id = ForgeRegistries.ITEMS.getKey(item);
        if (id == null || !"ringsofascension".equals(id.getNamespace())) return -1;
        return ORDER.indexOf(id.getPath());
    }

    /** Creates the fused stack. Rings are stored in canonical order so A+B == B+A. */
    public static ItemStack create(Item fusedItem, ItemRingBase a, ItemRingBase b) {
        int ia = orderIndex(a), ib = orderIndex(b);
        if (ia < 0 || ib < 0 || ia == ib) return ItemStack.EMPTY;
        if (ia > ib) { int t = ia; ia = ib; ib = t; ItemRingBase r = a; a = b; b = r; }

        ItemStack stack = new ItemStack(fusedItem);
        CompoundTag tag = stack.getOrCreateTag();
        ListTag list = new ListTag();
        list.add(StringTag.valueOf(ForgeRegistries.ITEMS.getKey(a).toString()));
        list.add(StringTag.valueOf(ForgeRegistries.ITEMS.getKey(b).toString()));
        tag.put(NBT_KEY, list);
        tag.putInt("CustomModelData", pairModelIndex(ia, ib));
        return stack;
    }

    /** 1-based index of the pair (i < j); matches gen_assets.py. */
    public static int pairModelIndex(int i, int j) {
        int n = ORDER.size();
        int idx = 0;
        for (int k = 0; k < i; k++) idx += n - 1 - k;
        idx += j - i - 1;
        return idx + 1;
    }

    /** Component rings stored on the stack (0..2 entries). */
    public static List<ItemRingBase> getRings(ItemStack stack) {
        List<ItemRingBase> rings = new ArrayList<>(2);
        CompoundTag tag = stack.getTag();
        if (tag == null) return rings;
        ListTag list = tag.getList(NBT_KEY, 8 /* TAG_STRING */);
        for (int i = 0; i < list.size() && rings.size() < 2; i++) {
            Item item = ForgeRegistries.ITEMS.getValue(new ResourceLocation(list.getString(i)));
            if (item instanceof ItemRingBase ring && !(item instanceof ItemFusedRing)) rings.add(ring);
        }
        return rings;
    }

    /** True if this stack is a fused ring that contains the given ring. */
    public static boolean contains(ItemStack stack, Item ring) {
        if (!(stack.getItem() instanceof ItemFusedRing)) return false;
        for (ItemRingBase r : getRings(stack)) if (r == ring) return true;
        return false;
    }

    private static String shortKey(ItemRingBase ring) {
        ResourceLocation id = ForgeRegistries.ITEMS.getKey(ring);
        String path = id == null ? "unknown" : id.getPath();
        return RingsFusion.MODID + ".short." + (path.startsWith("ring_") ? path.substring(5) : path);
    }

    // ------------------------------------------------------------------ look

    /**
     * Set by the client once the fused ring model draws each half separately. Only then does the
     * fused ring glint, and each half glints in its own ring's colour (never one purple glint).
     */
    public static volatile boolean halfGlints = false;

    @Override
    public boolean isFoil(ItemStack stack) {
        return halfGlints && getRings(stack).size() == 2;
    }

    // ------------------------------------------------------------------ name / tooltip

    @Override
    public Component getName(ItemStack stack) {
        List<ItemRingBase> rings = getRings(stack);
        if (rings.size() == 2) {
            return Component.translatable("item.ringsfusion.fused_ring.named",
                            Component.translatable(shortKey(rings.get(0))),
                            Component.translatable(shortKey(rings.get(1))))
                    .withStyle(ChatFormatting.LIGHT_PURPLE);
        }
        return Component.translatable("item.ringsfusion.fused_ring").withStyle(ChatFormatting.LIGHT_PURPLE);
    }

    @Override
    public void appendHoverText(ItemStack stack, Level level, List<Component> tooltip, TooltipFlag flag) {
        List<ItemRingBase> rings = getRings(stack);

        tooltip.add(Component.translatable("tooltip.ringsfusion.header").withStyle(ChatFormatting.GOLD));
        tooltip.add(Component.translatable("tooltip.ringsfusion.full").withStyle(ChatFormatting.DARK_GRAY));
        tooltip.add(Component.literal(""));
        if (rings.isEmpty()) {
            // the plain item (e.g. in JEI/EMI's item list): explain how to make one
            tooltip.add(Component.translatable("tooltip.ringsfusion.empty").withStyle(ChatFormatting.GRAY));
            return;
        }
        tooltip.add(Component.translatable("tooltip.ringsofascension.worn").withStyle(ChatFormatting.GRAY));

        String[] sides = {"tooltip.ringsfusion.left", "tooltip.ringsfusion.right"};
        for (int i = 0; i < rings.size(); i++) {
            ItemRingBase ring = rings.get(i);
            tooltip.add(Component.translatable(sides[i], Component.translatable(ring.getDescriptionId()).withStyle(ChatFormatting.LIGHT_PURPLE))
                    .withStyle(ChatFormatting.DARK_PURPLE));
            tooltip.add(Component.literal("   ").append(describe(ring, level, flag)));
        }
    }

    /**
     * The ring's own effect line. Rings of Ascension's tooltip adds "", "When worn as ring:" and the
     * blue description, so we ask the ring for its tooltip and keep the last line. Rings without a
     * description (Knockback Resistance, Health) get one from this addon's lang file.
     */
    private static Component describe(ItemRingBase ring, Level level, TooltipFlag flag) {
        List<Component> lines = new ArrayList<>();
        try {
            ring.appendHoverText(new ItemStack(ring), level, lines, flag);
        } catch (RuntimeException ignored) {
            lines.clear();
        }
        if (lines.size() >= 3) return lines.get(lines.size() - 1);
        ResourceLocation id = ForgeRegistries.ITEMS.getKey(ring);
        return Component.translatable("tooltip.ringsfusion.extra." + (id == null ? "unknown" : id.getPath()))
                .withStyle(ChatFormatting.BLUE);
    }

    // ------------------------------------------------------------------ curio behaviour

    @Override
    public ICapabilityProvider initCapabilities(ItemStack stack, CompoundTag nbt) {
        final LazyOptional<ICurio> lazyCurio = LazyOptional.of(() -> new FusedCurio(stack));
        return new ICapabilityProvider() {
            @Override
            public <T> LazyOptional<T> getCapability(Capability<T> capability, Direction side) {
                return CuriosCapability.ITEM.orEmpty(capability, lazyCurio);
            }
        };
    }

    private static final class FusedCurio implements ICurio {
        private final ItemStack stack;

        FusedCurio(ItemStack stack) {
            this.stack = stack;
        }

        @Override
        public ItemStack getStack() {
            return stack;
        }

        @Override
        public void curioTick(SlotContext ctx) {
            if (ctx.cosmetic()) return;
            for (ItemRingBase ring : getRings(stack))
                ring.tickCurio(ctx.identifier(), ctx.index(), ctx.entity());
        }

        @Override
        public void onEquip(SlotContext ctx, ItemStack prevStack) {
            if (ctx.cosmetic()) return;
            for (ItemRingBase ring : getRings(stack))
                ring.onEquippedCurio(ctx.identifier(), ctx.entity());
        }

        @Override
        public void onUnequip(SlotContext ctx, ItemStack newStack) {
            if (ctx.cosmetic()) return;
            for (ItemRingBase ring : getRings(stack))
                ring.onUnequippedCurio(ctx.identifier(), ctx.entity());
        }

        @Override
        public Multimap<Attribute, AttributeModifier> getAttributeModifiers(SlotContext ctx, UUID uuid) {
            Multimap<Attribute, AttributeModifier> all = HashMultimap.create();
            for (ItemRingBase ring : getRings(stack))
                all.putAll(ring.curioModifiers(stack, ctx.identifier()));
            return all;
        }

        @Override
        public SoundInfo getEquipSound(SlotContext ctx) {
            return new SoundInfo(SoundEvents.ARMOR_EQUIP_GOLD, 1.0f, 1.0f);
        }

        @Override
        public DropRule getDropRule(SlotContext ctx, DamageSource source, int lootingLevel, boolean recentlyHit) {
            return DropRule.DEFAULT;
        }

        @Override
        public boolean canEquipFromUse(SlotContext ctx) {
            return true;
        }

        @Override
        public boolean canEquip(SlotContext ctx) {
            return !ctx.cosmetic();
        }
    }
}

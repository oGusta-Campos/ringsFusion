package com.gusta.ringsfusion;

import com.focamacho.ringsofascension.config.Config;
import com.focamacho.ringsofascension.init.ModItems;
import com.focamacho.ringsofascension.item.ItemRingBase;
import com.gusta.ringsfusion.item.ItemFusedRing;
import com.focamacho.ringsofascension.item.rings.ItemRingUndying;
import com.focamacho.ringsofascension.utils.Utils;
import net.minecraft.ChatFormatting;
import net.minecraft.advancements.CriteriaTriggers;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.stats.Stats;
import net.minecraftforge.event.AnvilUpdateEvent;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.entity.living.MobEffectEvent;
import net.minecraftforge.eventbus.api.Event;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import top.theillusivec4.curios.api.CuriosApi;
import top.theillusivec4.curios.api.SlotResult;
import top.theillusivec4.curios.api.type.capability.ICuriosItemHandler;

import java.util.Optional;

/**
 * Anvil fusion + the event-based ring effects (Undying, effect immunities) for fused rings.
 */
@Mod.EventBusSubscriber(modid = RingsFusion.MODID)
public class FusionEvents {

    @SubscribeEvent
    public static void onAnvilUpdate(AnvilUpdateEvent event) {
        ItemStack left = event.getLeft();
        ItemStack right = event.getRight();
        if (left.isEmpty() || right.isEmpty()) return;
        if (!(left.getItem() instanceof ItemRingBase a) || !(right.getItem() instanceof ItemRingBase b)) return;
        // At most two rings per fused ring.
        if (a instanceof ItemFusedRing || b instanceof ItemFusedRing) return;
        if (!a.isEnabled.get() || !b.isEnabled.get()) return;
        if (FusionRegistry.FUSED_RING == null) return;

        ItemStack out = ItemFusedRing.create(FusionRegistry.FUSED_RING, a, b);
        if (out.isEmpty()) return; // same ring twice / unknown ring

        // Rename: whatever the player typed in the anvil's name box becomes the fused ring's name
        // (the box starts with the left ring's name; leaving it untouched keeps the automatic name).
        String name = event.getName();
        if (name != null && !name.isBlank() && !name.equals(left.getHoverName().getString())) {
            out.setHoverName(Component.literal(name.strip()).withStyle(ChatFormatting.LIGHT_PURPLE));
        }

        event.setOutput(out);
        // Cost depends on the rarity/power of both rings (5..25 each => 10..50 levels).
        event.setCost(ItemFusedRing.fusionCost(a) + ItemFusedRing.fusionCost(b));
        event.setMaterialCost(1);
    }

    /** Ring of Undying inside a fused ring. Shares the cooldown with the normal Ring of Undying. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onLivingDeath(LivingDeathEvent event) {
        if (!Config.configRingUndying.get()) return;
        if (!(event.getEntity() instanceof ServerPlayer player)) return;

        ItemRingBase undyingRing = ModItems.ringUndying.get();
        // A normal Ring of Undying is handled by the original handler.
        if (Utils.isRingEquipped(undyingRing, player)) return;

        ItemStack fused = findFused(player, undyingRing);
        if (fused == null) return;
        if (player.getCooldowns().isOnCooldown(undyingRing)) return;

        event.setCanceled(true);

        player.awardStat(Stats.ITEM_USED.get(Items.TOTEM_OF_UNDYING));
        CriteriaTriggers.USED_TOTEM.trigger(player, fused);

        ((ItemRingUndying) undyingRing).setCooldown(player);

        player.setHealth(1.0F);
        player.removeAllEffects();
        player.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 800, 0));
        player.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 900, 1));
        player.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 100, 1));

        player.level().broadcastEntityEvent(player, (byte) 35);
    }

    /** Poison / Slowness / Wither immunity rings inside a fused ring. */
    @SubscribeEvent
    public static void onApplyPotion(MobEffectEvent.Applicable event) {
        if (!(event.getEntity() instanceof Player player)) return;
        MobEffect effect = event.getEffectInstance().getEffect();

        ItemRingBase ring = null;
        if (effect == MobEffects.POISON) ring = ModItems.ringPoisonResistance.get();
        else if (effect == MobEffects.MOVEMENT_SLOWDOWN) ring = ModItems.ringSlowResistance.get();
        else if (effect == MobEffects.WITHER) ring = ModItems.ringWither.get();
        if (ring == null || !ring.isEnabled.get()) return;

        if (findFused(player, ring) != null) event.setResult(Event.Result.DENY);
    }

    /** First equipped (non-cosmetic) fused ring that contains {@code ring}, or null. */
    public static ItemStack findFused(Player player, Item ring) {
        if (FusionRegistry.FUSED_RING == null) return null;
        Optional<ICuriosItemHandler> inv = CuriosApi.getCuriosInventory(player).resolve();
        if (inv.isEmpty()) return null;
        for (SlotResult result : inv.get().findCurios(FusionRegistry.FUSED_RING)) {
            if (result.slotContext().cosmetic()) continue;
            if (ItemFusedRing.contains(result.stack(), ring)) return result.stack();
        }
        return null;
    }
}

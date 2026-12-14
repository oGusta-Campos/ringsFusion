package com.gusta.ringsfusion;

import com.gusta.ringsfusion.item.ItemFusedRing;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegisterEvent;

/**
 * Rings of Ascension: Fusion — addon for Rings of Ascension (by Focamacho).
 * Fuse two rings in an anvil into one ring that keeps both effects at full strength.
 * Event handlers are registered through @Mod.EventBusSubscriber (see FusionEvents / Registration).
 */
@Mod(RingsFusion.MODID)
public class RingsFusion {

    public static final String MODID = "ringsfusion";

    public RingsFusion() {
    }

    /** Registers ringsfusion:fused_ring on the mod event bus. */
    @Mod.EventBusSubscriber(modid = MODID, bus = Mod.EventBusSubscriber.Bus.MOD)
    public static final class Registration {
        @SubscribeEvent
        public static void onRegister(RegisterEvent event) {
            event.register(ForgeRegistries.Keys.ITEMS, helper -> {
                FusionRegistry.FUSED_RING = new ItemFusedRing(new Item.Properties());
                helper.register(new ResourceLocation(MODID, "fused_ring"), FusionRegistry.FUSED_RING);
            });
        }
    }
}

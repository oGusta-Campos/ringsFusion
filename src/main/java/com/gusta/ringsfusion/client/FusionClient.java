package com.gusta.ringsfusion.client;

import com.gusta.ringsfusion.RingsFusion;
import com.gusta.ringsfusion.item.ItemFusedRing;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ModelEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.util.List;
import java.util.Map;

/**
 * Client setup: loads the per-ring half models and wraps the fused ring's model so each half is
 * drawn as its own render pass (with its own ring's enchantment glint colour).
 * If anything is missing, the fused ring keeps its pre-made sprite and simply has no glint.
 */
@Mod.EventBusSubscriber(modid = RingsFusion.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class FusionClient {

    private static final String FUSED_MODEL = RingsFusion.MODID + ":fused_ring#inventory";

    private FusionClient() {
    }

    static ResourceLocation half(String side, String ring) {
        return new ResourceLocation(RingsFusion.MODID, "item/half/" + side + "_" + ring.substring(5));
    }

    @SubscribeEvent
    public static void onRegisterModels(ModelEvent.RegisterAdditional event) {
        for (String ring : ItemFusedRing.ORDER) {
            event.register(half("left", ring));
            event.register(half("right", ring));
        }
    }

    @SubscribeEvent
    public static void onModifyBakingResult(ModelEvent.ModifyBakingResult event) {
        ItemFusedRing.halfGlints = false;
        Map<ResourceLocation, BakedModel> models = event.getModels();
        ResourceLocation key = null;
        for (ResourceLocation k : models.keySet()) {
            if (FUSED_MODEL.equals(k.toString())) {
                key = k;
                break;
            }
        }
        if (key == null) return;

        List<String> order = ItemFusedRing.ORDER;
        BakedModel[] left = new BakedModel[order.size()];
        BakedModel[] right = new BakedModel[order.size()];
        for (int i = 0; i < order.size(); i++) {
            left[i] = models.get(half("left", order.get(i)));
            right[i] = models.get(half("right", order.get(i)));
            if (left[i] == null || right[i] == null) return; // keep the pre-made sprites
        }
        models.put(key, new FusedRingModel(models.get(key), left, right));
        ItemFusedRing.halfGlints = true;
    }
}

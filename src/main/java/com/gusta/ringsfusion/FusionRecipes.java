package com.gusta.ringsfusion;

import com.focamacho.ringsofascension.item.ItemRingBase;
import com.gusta.ringsfusion.item.ItemFusedRing;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.ArrayList;
import java.util.List;

/**
 * Every possible fusion (one per pair of enabled rings), for recipe viewers (JEI / EMI).
 * Only uses this mod and Rings of Ascension, so it is safe to load without JEI or EMI.
 */
public final class FusionRecipes {

    /** One anvil fusion: left + right -> output, costing {@code cost} levels. */
    public record Fusion(String id, ItemStack left, ItemStack right, ItemStack output, int cost) {
    }

    private FusionRecipes() {
    }

    public static List<Fusion> all() {
        List<Fusion> fusions = new ArrayList<>();
        if (FusionRegistry.FUSED_RING == null) return fusions;
        List<String> order = ItemFusedRing.ORDER;
        for (int i = 0; i < order.size(); i++) {
            ItemRingBase a = ring(order.get(i));
            if (a == null) continue;
            for (int j = i + 1; j < order.size(); j++) {
                ItemRingBase b = ring(order.get(j));
                if (b == null) continue;
                ItemStack out = ItemFusedRing.create(FusionRegistry.FUSED_RING, a, b);
                if (out.isEmpty()) continue;
                String id = order.get(i).substring(5) + "__" + order.get(j).substring(5);
                fusions.add(new Fusion(id, new ItemStack(a), new ItemStack(b), out,
                        ItemFusedRing.fusionCost(a) + ItemFusedRing.fusionCost(b)));
            }
        }
        return fusions;
    }

    private static ItemRingBase ring(String path) {
        Item item = ForgeRegistries.ITEMS.getValue(new ResourceLocation("ringsofascension", path));
        if (item instanceof ItemRingBase ring && ring.isEnabled.get()) return ring;
        return null;
    }
}

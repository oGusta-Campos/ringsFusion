package com.gusta.ringsfusion.client;

import com.focamacho.ringsofascension.item.ItemRingBase;
import com.gusta.ringsfusion.item.ItemFusedRing;
import net.minecraft.client.renderer.block.model.ItemOverrides;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.model.BakedModelWrapper;

import java.util.List;

/**
 * The fused ring, drawn as two render passes: the left half of ring A and the right half of ring B.
 * Forge's item renderer asks each pass for its render types right before it creates the glint
 * layer, so each half ({@link HalfPass}) gets its own ring's glint colour from Rings of Ascension.
 */
public class FusedRingModel extends BakedModelWrapper<BakedModel> {

    private final BakedModel[] left;
    private final BakedModel[] right;
    private final HalfPass[] leftPasses;
    private final HalfPass[] rightPasses;

    public FusedRingModel(BakedModel original, BakedModel[] left, BakedModel[] right) {
        super(original);
        this.left = left;
        this.right = right;
        this.leftPasses = new HalfPass[left.length];
        this.rightPasses = new HalfPass[right.length];
    }

    /** No JSON overrides: the halves are picked per stack in getRenderPasses. */
    @Override
    public ItemOverrides getOverrides() {
        return ItemOverrides.EMPTY;
    }

    @Override
    public List<BakedModel> getRenderPasses(ItemStack stack, boolean fabulous) {
        List<ItemRingBase> rings = ItemFusedRing.getRings(stack);
        if (rings.size() == 2) {
            int a = ItemFusedRing.orderIndex(rings.get(0));
            int b = ItemFusedRing.orderIndex(rings.get(1));
            if (a >= 0 && b >= 0) {
                return List.of(pass(leftPasses, left, a, rings.get(0)), pass(rightPasses, right, b, rings.get(1)));
            }
        }
        // empty / unknown fused ring: use the original model (its pre-made sprite overrides)
        BakedModel resolved = originalModel.getOverrides().resolve(originalModel, stack, null, null, 0);
        return List.of(resolved != null ? resolved : originalModel);
    }

    private static HalfPass pass(HalfPass[] cache, BakedModel[] models, int index, ItemRingBase ring) {
        HalfPass pass = cache[index];
        if (pass == null) {
            pass = new HalfPass(models[index], new ItemStack(ring));
            cache[index] = pass;
        }
        return pass;
    }
}

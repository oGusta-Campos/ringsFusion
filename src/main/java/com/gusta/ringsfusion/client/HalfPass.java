package com.gusta.ringsfusion.client;

import com.focamacho.ringsofascension.client.GlintHandler;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.model.BakedModelWrapper;

import java.util.List;

/**
 * One half of a fused ring. Right before its glint layer is created, it tells Rings of Ascension's
 * GlintHandler which ring is being drawn, so the glint uses that ring's colour.
 */
public class HalfPass extends BakedModelWrapper<BakedModel> {

    private final ItemStack ring;

    public HalfPass(BakedModel half, ItemStack ring) {
        super(half);
        this.ring = ring;
    }

    @Override
    public List<RenderType> getRenderTypes(ItemStack stack, boolean fabulous) {
        GlintHandler.setStack(ring);
        return super.getRenderTypes(stack, fabulous);
    }
}

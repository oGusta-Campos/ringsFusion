package com.gusta.ringsfusion.mixin;

import com.gusta.ringsfusion.item.ItemFusedRing;
import net.minecraft.client.gui.screens.inventory.AnvilScreen;
import net.minecraft.client.gui.screens.inventory.MenuAccess;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

/**
 * Vanilla's anvil screen shows "Too Expensive!" for any cost >= 40 in survival.
 * Forge's AnvilUpdateEvent already bypasses that cap on the server, so for fused rings
 * (which can cost up to 50 levels) we only lift the cap in the label.
 * Optional (require = 0): if it can't apply, it is skipped instead of crashing.
 */
@Mixin(AnvilScreen.class)
public abstract class AnvilScreenMixin {

    @ModifyConstant(method = "renderLabels", constant = @Constant(intValue = 40), require = 0)
    private int ringsfusion$fusedRingNoCap(int original) {
        ItemStack result = ((MenuAccess<?>) (Object) this).getMenu().getSlot(2).getItem();
        return result.getItem() instanceof ItemFusedRing ? Integer.MAX_VALUE : original;
    }
}

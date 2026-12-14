package com.gusta.ringsfusion.compat.emi;

import com.gusta.ringsfusion.FusionRecipes;
import dev.emi.emi.api.EmiEntrypoint;
import dev.emi.emi.api.EmiPlugin;
import dev.emi.emi.api.EmiRegistry;

/**
 * EMI integration: every possible fusion shows up as an anvil recipe, with its XP cost.
 * Only loaded by EMI (via @EmiEntrypoint), so the mod works fine without EMI installed.
 */
@EmiEntrypoint
public class RingsFusionEmiPlugin implements EmiPlugin {

    @Override
    public void register(EmiRegistry registry) {
        for (FusionRecipes.Fusion fusion : FusionRecipes.all()) {
            registry.addRecipe(new FusionEmiRecipe(fusion));
        }
    }
}

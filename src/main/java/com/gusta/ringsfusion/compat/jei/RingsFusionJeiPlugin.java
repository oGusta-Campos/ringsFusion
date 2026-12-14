package com.gusta.ringsfusion.compat.jei;

import com.gusta.ringsfusion.FusionRecipes;
import com.gusta.ringsfusion.RingsFusion;
import mezz.jei.api.IModPlugin;
import mezz.jei.api.JeiPlugin;
import mezz.jei.api.constants.RecipeTypes;
import mezz.jei.api.recipe.vanilla.IJeiAnvilRecipe;
import mezz.jei.api.recipe.vanilla.IVanillaRecipeFactory;
import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.resources.ResourceLocation;

import java.util.ArrayList;
import java.util.List;

/**
 * JEI integration: every possible fusion shows up as an anvil recipe.
 * Press U on a ring to see what it fuses with, or R on a Fused Ring to see all fusions.
 * JEI computes the anvil cost by simulating a real anvil, so it shows this mod's real cost.
 * Only loaded by JEI (via @JeiPlugin), so the mod works fine without JEI installed.
 */
@JeiPlugin
public class RingsFusionJeiPlugin implements IModPlugin {

    private static final ResourceLocation UID = new ResourceLocation(RingsFusion.MODID, "jei_plugin");

    @Override
    public ResourceLocation getPluginUid() {
        return UID;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void registerRecipes(IRecipeRegistration registration) {
        IVanillaRecipeFactory factory = registration.getVanillaRecipeFactory();
        List<IJeiAnvilRecipe> recipes = new ArrayList<>();
        boolean withUid = true;
        for (FusionRecipes.Fusion fusion : FusionRecipes.all()) {
            ResourceLocation uid = new ResourceLocation(RingsFusion.MODID, "fusion/" + fusion.id());
            IJeiAnvilRecipe recipe = null;
            if (withUid) {
                try {
                    recipe = factory.createAnvilRecipe(fusion.left(), List.of(fusion.right()), List.of(fusion.output()), uid);
                } catch (LinkageError olderJei) {
                    withUid = false; // JEI < 15.5 has no uid overload
                }
            }
            if (recipe == null) {
                recipe = factory.createAnvilRecipe(fusion.left(), List.of(fusion.right()), List.of(fusion.output()));
            }
            recipes.add(recipe);
        }
        registration.addRecipes(RecipeTypes.ANVIL, recipes);
    }
}

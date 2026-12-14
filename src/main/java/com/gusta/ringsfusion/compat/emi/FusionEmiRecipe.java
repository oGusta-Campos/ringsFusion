package com.gusta.ringsfusion.compat.emi;

import com.gusta.ringsfusion.FusionRecipes;
import com.gusta.ringsfusion.RingsFusion;
import dev.emi.emi.api.recipe.EmiRecipe;
import dev.emi.emi.api.recipe.EmiRecipeCategory;
import dev.emi.emi.api.recipe.VanillaEmiRecipeCategories;
import dev.emi.emi.api.render.EmiTexture;
import dev.emi.emi.api.stack.EmiIngredient;
import dev.emi.emi.api.stack.EmiStack;
import dev.emi.emi.api.widget.TextWidget;
import dev.emi.emi.api.widget.WidgetHolder;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;

import java.util.List;

/** One fusion shown in EMI's anvil category, laid out like EMI's own anvil recipes, plus the XP cost. */
public class FusionEmiRecipe implements EmiRecipe {

    private static final int COST_COLOR = 0x80FF20; // same green the anvil uses

    private final ResourceLocation id;
    private final EmiStack left;
    private final EmiStack right;
    private final EmiStack output;
    private final int cost;

    public FusionEmiRecipe(FusionRecipes.Fusion fusion) {
        this.id = new ResourceLocation(RingsFusion.MODID, "/fusion/" + fusion.id());
        this.left = EmiStack.of(fusion.left());
        this.right = EmiStack.of(fusion.right());
        this.output = EmiStack.of(fusion.output());
        this.cost = fusion.cost();
    }

    @Override
    public EmiRecipeCategory getCategory() {
        return VanillaEmiRecipeCategories.ANVIL_REPAIRING;
    }

    @Override
    public ResourceLocation getId() {
        return id;
    }

    @Override
    public List<EmiIngredient> getInputs() {
        return List.of(left, right);
    }

    @Override
    public List<EmiStack> getOutputs() {
        return List.of(output);
    }

    @Override
    public int getDisplayWidth() {
        return 125;
    }

    @Override
    public int getDisplayHeight() {
        return 30;
    }

    @Override
    public void addWidgets(WidgetHolder widgets) {
        widgets.addTexture(EmiTexture.PLUS, 27, 3);
        widgets.addTexture(EmiTexture.EMPTY_ARROW, 75, 1);
        widgets.addSlot(left, 0, 0);
        widgets.addSlot(right, 49, 0);
        widgets.addSlot(output, 107, 0).recipeContext(this);
        TextWidget text = widgets.addText(Component.translatable("container.repair.cost", cost), 62, 21, COST_COLOR, true);
        try {
            text.horizontalAlign(TextWidget.Alignment.CENTER);
        } catch (LinkageError olderEmi) {
            // very old EMI without text alignment: text just starts at x = 62
        }
    }
}

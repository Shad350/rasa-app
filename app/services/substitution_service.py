import os
from typing import List, Optional
from pydantic import BaseModel, Field

class IngredientSwap(BaseModel):
    original_ingredient: str
    substitute_name: str
    ratio_multiplier: float
    culinary_reasoning: str
    step_modifications: str

class SubstitutionResponse(BaseModel):
    dish_context: str
    swaps: List[IngredientSwap]
    authenticity_rating_out_of_10: int
    pro_tip: str

CURATED_SWAPS = {
    "tamarind": IngredientSwap(
        original_ingredient="Tamarind",
        substitute_name="Amchur (Dry Mango Powder) OR Lime Juice + Pinch of Jaggery",
        ratio_multiplier=0.75,
        culinary_reasoning="Replicates the tart malic and tartaric acid profile of tamarind.",
        step_modifications="If using lime juice, add AFTER turning off the stove. If using amchur, boil with the veggies."
    ),
    "sambar onions": IngredientSwap(
        original_ingredient="Sambar Onions (Shallots)",
        substitute_name="French Shallots or Red Pearl Onions",
        ratio_multiplier=1.0,
        culinary_reasoning="Provides mild sweetness and whole-bite texture without overpowering the sambar broth.",
        step_modifications="Sauté halved onions in ghee for 3 minutes before adding water/dal."
    ),
    "curry leaves": IngredientSwap(
        original_ingredient="Curry Leaves",
        substitute_name="Lime Zest Strips + Crushed Fresh Cilantro Stems",
        ratio_multiplier=0.5,
        culinary_reasoning="Lime zest delivers the bright, citrusy-herbal resin note characteristic of curry leaves.",
        step_modifications="Add into hot oil/ghee tempering (tadka) for just 10 seconds so it doesn't burn."
    ),
    "fresh coconut": IngredientSwap(
        original_ingredient="Fresh Grated Coconut",
        substitute_name="Unsweetened Desiccated Coconut soaked in Warm Water/Milk",
        ratio_multiplier=0.8,
        culinary_reasoning="Warm rehydration restores the natural fat emulsion for chutneys and kurmas.",
        step_modifications="Soak desiccated coconut in warm water for 10 minutes before grinding."
    ),
    "drumstick": IngredientSwap(
        original_ingredient="Drumstick (Murungakkai)",
        substitute_name="Celery Stems or Zucchini / Chayote Squash",
        ratio_multiplier=1.0,
        culinary_reasoning="Celery replicates the fibrous, vegetal broth aroma that drumstick provides to sambars.",
        step_modifications="Cut into 2-inch batons and simmer in sambar for 8-10 minutes."
    )
}

def get_diaspora_swap(missing_ingredient: str, dish_context: str, available_pantry: Optional[List[str]] = None) -> SubstitutionResponse:
    query = missing_ingredient.lower().strip()
    matched = None
    for k, v in CURATED_SWAPS.items():
        if k in query or query in k:
            matched = v
            break
    if not matched:
        matched = IngredientSwap(
            original_ingredient=missing_ingredient,
            substitute_name="Lemon Juice (for sourness) / Sliced Shallots (for alliums) / Cumin-Coriander blend",
            ratio_multiplier=1.0,
            culinary_reasoning=f"Standard flavor balancing equivalent for {missing_ingredient} in {dish_context}.",
            step_modifications="Add in small amounts and simmer for 2 minutes before tasting."
        )
    return SubstitutionResponse(
        dish_context=dish_context,
        swaps=[matched],
        authenticity_rating_out_of_10=8,
        pro_tip="Running on Rasa's offline culinary food-science engine."
    )

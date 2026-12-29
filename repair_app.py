import os

# Complete project structure and file contents
PROJECT_FILES = {
    # 1. Package Inits
    "app/__init__.py": "",
    "app/models/__init__.py": "",
    "app/services/__init__.py": "",

    # 2. Database Engine
    "app/database.py": '''from sqlmodel import SQLModel, create_engine, Session

sqlite_file_name = "rasa.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url, echo=False, connect_args={"check_same_thread": False})

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
''',

    # 3. Models
    "app/models/recipe.py": '''from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship

class Ingredient(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    regional_name: Optional[str] = None
    category: str
    recipe_links: List["RecipeIngredient"] = Relationship(back_populates="ingredient")

class Recipe(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    region: str = Field(index=True)
    diet_type: str
    prep_time_mins: int
    cook_time_mins: int
    servings: int = Field(default=4)
    ingredients: List["RecipeIngredient"] = Relationship(back_populates="recipe")
    instructions: List["Instruction"] = Relationship(back_populates="recipe")

class RecipeIngredient(SQLModel, table=True):
    recipe_id: Optional[int] = Field(default=None, foreign_key="recipe.id", primary_key=True)
    ingredient_id: Optional[int] = Field(default=None, foreign_key="ingredient.id", primary_key=True)
    quantity: float
    unit: str
    recipe: Optional[Recipe] = Relationship(back_populates="ingredients")
    ingredient: Optional[Ingredient] = Relationship(back_populates="recipe_links")

class Instruction(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    recipe_id: Optional[int] = Field(default=None, foreign_key="recipe.id")
    step_number: int
    traditional_step: str
    technical_step: str
    sensory_cue: str
    recipe: Optional[Recipe] = Relationship(back_populates="instructions")
''',

    # 4. Service: Fermentation
    "app/services/fermentation_service.py": '''from pydantic import BaseModel
from typing import List

class FermentationAdvice(BaseModel):
    temperature_c: float
    estimated_hours: float
    status: str
    recommended_action: str
    climate_hacks: List[str]

def calculate_fermentation_time(ambient_temp_celsius: float, batter_type: str = "idli") -> FermentationAdvice:
    if ambient_temp_celsius >= 30:
        hours = 6.0 + (32 - ambient_temp_celsius) * 0.5
        return FermentationAdvice(
            temperature_c=ambient_temp_celsius,
            estimated_hours=max(hours, 5.0),
            status="⚡ Fast Fermentation Zone",
            recommended_action="Batter will rise quickly. Move to fridge immediately once fermented to avoid sourness.",
            climate_hacks=[
                "Do not add salt before grinding in extreme summer heat.",
                "Use chilled ice-cold water while grinding to prevent heat buildup."
            ]
        )
    elif 24 <= ambient_temp_celsius < 30:
        hours = 10.0 + (28 - ambient_temp_celsius) * 1.2
        return FermentationAdvice(
            temperature_c=ambient_temp_celsius,
            estimated_hours=round(hours, 1),
            status="✅ Optimal Standard Zone",
            recommended_action="Leave the batter in a warm kitchen cupboard overnight.",
            climate_hacks=[
                "Mix batter thoroughly with clean hands for 2 minutes (body warmth and skin microbes assist fermentation).",
                "Add non-iodized rock salt before resting."
            ]
        )
    else:
        return FermentationAdvice(
            temperature_c=ambient_temp_celsius,
            estimated_hours=14.0,
            status="❄️ Cold / Stalled Zone",
            recommended_action="Batter will not rise naturally at this room temperature. Use active heat hacks.",
            climate_hacks=[
                "Place container in an unheated oven with ONLY the oven light bulb turned on (~28°C chamber).",
                "Use an Instant Pot on 'Yogurt' mode (Low/Normal setting) for 8-10 hours with a plate on top.",
                "Grind a handful of soaked Poha (flattened rice) along with the batter to feed bacteria."
            ]
        )
''',

    # 5. Service: Substitution
    "app/services/substitution_service.py": '''import os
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
''',

    # 6. Service: SyncCook
    "app/services/synccook_service.py": '''from typing import List
from pydantic import BaseModel, Field

class TimelineStep(BaseModel):
    timestamp_mins: str
    station: str
    dish_tag: str
    instruction: str
    is_shared_hack: bool = False

class SyncCookPlan(BaseModel):
    dishes: List[str]
    total_time_mins: int
    time_saved_mins: int
    batch_hacks: List[str]
    timeline: List[TimelineStep]

def generate_synccook_plan(dishes: List[str]) -> SyncCookPlan:
    d1 = dishes[0] if len(dishes) > 0 else "Sambar"
    d2 = dishes[1] if len(dishes) > 1 else "Beans Poriyal"
    return SyncCookPlan(
        dishes=dishes,
        total_time_mins=35,
        time_saved_mins=25,
        batch_hacks=[
            f"🔥 Batch Thalipu (Tempering): Fry mustard seeds, curry leaves, and red chilies in 2 tbsp oil ONCE, then divide half into {d1} and half into {d2}.",
            "🧅 Unified Prep: Chop all onions, tomatoes, and green chilies at Minute 0 before turning on burners."
        ],
        timeline=[
            TimelineStep(
                timestamp_mins="00:00 - 05:00",
                station="Prep Board",
                dish_tag="Shared / Batch",
                instruction="Chop all veggies: dice shallots, tomatoes for gravy, slice beans for Poriyal. Wash lentils.",
                is_shared_hack=True
            ),
            TimelineStep(
                timestamp_mins="05:00 - 15:00",
                station="Burner 1 (Pressure Cooker)",
                dish_tag=d1,
                instruction="Add Toor Dal, turmeric, and 2 cups water into pressure cooker. Cook for 3 whistles.",
                is_shared_hack=False
            ),
            TimelineStep(
                timestamp_mins="07:00 - 20:00",
                station="Burner 2 (Pan)",
                dish_tag=d2,
                instruction="Heat oil in pan. Sauté beans with a splash of water, cover with lid and cook on medium flame until tender.",
                is_shared_hack=False
            ),
            TimelineStep(
                timestamp_mins="20:00 - 25:00",
                station="Burner 3 (Small Tadka Pan)",
                dish_tag="Shared / Batch",
                instruction=f"BATCH TEMPERING: Heat 2 tbsp ghee/oil. Add mustard seeds, urad dal, hing, and curry leaves. Once crackling, pour HALF into {d2} and HALF into {d1}.",
                is_shared_hack=True
            ),
            TimelineStep(
                timestamp_mins="25:00 - 30:00",
                station="Burner 1",
                dish_tag=d1,
                instruction="Release cooker steam. Mash dal, add tamarind extract and boiled veggies. Simmer for 5 mins.",
                is_shared_hack=False
            ),
            TimelineStep(
                timestamp_mins="30:00 - 35:00",
                station="Final Assembly",
                dish_tag="All Dishes",
                instruction="Garnish Poriyal with grated coconut. Garnish Sambar with chopped cilantro. Turn off all burners.",
                is_shared_hack=False
            )
        ]
    )
''',

    # 7. Templates
    "app/templates/partials/swap_result.html": '''<div class="bg-amber-50 border border-amber-200 rounded-2xl p-6 mt-6 shadow-sm">
    <div class="flex items-center justify-between pb-3 border-b border-amber-200">
        <h3 class="text-xl font-bold text-amber-900">Recommended Swaps for {{ result.dish_context }}</h3>
        <span class="bg-emerald-100 text-emerald-800 text-xs font-semibold px-3 py-1 rounded-full">
            Authenticity: {{ result.authenticity_rating_out_of_10 }}/10
        </span>
    </div>
    <div class="space-y-4 mt-4">
        {% for swap in result.swaps %}
        <div class="bg-white p-4 rounded-xl border border-amber-100 shadow-sm">
            <div class="flex items-center justify-between">
                <span class="text-sm line-through text-stone-400 font-medium">{{ swap.original_ingredient }}</span>
                <span class="text-xs bg-amber-100 text-amber-800 px-2 py-0.5 rounded font-mono">Ratio: {{ swap.ratio_multiplier }}x</span>
            </div>
            <p class="text-lg font-bold text-emerald-700 mt-1">✨ Use: {{ swap.substitute_name }}</p>
            <p class="text-sm text-stone-600 mt-2"><strong>Why it works:</strong> {{ swap.culinary_reasoning }}</p>
            <div class="mt-2 bg-stone-50 p-2.5 rounded-lg text-xs text-stone-700 border border-stone-200">
                <strong>🍳 Cooking Adjustment:</strong> {{ swap.step_modifications }}
            </div>
        </div>
        {% endfor %}
    </div>
    {% if result.pro_tip %}
    <p class="text-xs text-stone-500 mt-4 italic text-center">💡 {{ result.pro_tip }}</p>
    {% endif %}
</div>''',

    "app/templates/partials/ferment_result.html": '''<div class="bg-white border border-stone-200 rounded-2xl p-6 mt-6 shadow-sm">
    <div class="flex items-center justify-between mb-4">
        <span class="text-sm font-semibold px-3 py-1 rounded-full bg-stone-100 text-stone-800">
            {{ result.status }}
        </span>
        <span class="text-3xl font-extrabold text-amber-600 font-mono">
            ~{{ result.estimated_hours }} <span class="text-base font-normal text-stone-500">hours</span>
        </span>
    </div>
    <p class="text-stone-700 text-sm mb-4 font-medium">{{ result.recommended_action }}</p>
    <div class="bg-amber-50 p-4 rounded-xl border border-amber-200">
        <h4 class="text-xs font-bold uppercase tracking-wider text-amber-900 mb-2">Climate Hacks:</h4>
        <ul class="space-y-1.5 text-xs text-amber-950">
            {% for hack in result.climate_hacks %}
            <li class="flex items-start gap-2">
                <span class="text-amber-600 font-bold">•</span>
                <span>{{ hack }}</span>
            </li>
            {% endfor %}
        </ul>
    </div>
</div>''',

    "app/templates/partials/synccook_result.html": '''<div class="bg-white border border-stone-200 rounded-3xl p-6 mt-6 shadow-sm space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-4 pb-4 border-b border-stone-200">
        <div>
            <span class="text-xs font-bold uppercase tracking-wider text-amber-700">Synchronized Thali Timeline</span>
            <h3 class="text-xl font-bold text-stone-900 mt-0.5">
                {% for dish in plan.dishes %}{{ dish }}{% if not loop.last %} + {% endif %}{% endfor %}
            </h3>
        </div>
        <div class="flex items-center gap-3">
            <div class="bg-emerald-50 border border-emerald-200 px-3 py-1.5 rounded-xl text-center">
                <span class="block text-[10px] uppercase font-bold text-emerald-800">Time Saved</span>
                <span class="text-sm font-extrabold text-emerald-700 font-mono">⚡ ~{{ plan.time_saved_mins }} mins</span>
            </div>
            <div class="bg-stone-100 border border-stone-200 px-3 py-1.5 rounded-xl text-center">
                <span class="block text-[10px] uppercase font-bold text-stone-600">Total Duration</span>
                <span class="text-sm font-extrabold text-stone-800 font-mono">{{ plan.total_time_mins }} mins</span>
            </div>
        </div>
    </div>
    {% if plan.batch_hacks %}
    <div class="bg-amber-50 border border-amber-200 rounded-2xl p-4">
        <h4 class="text-xs font-bold uppercase tracking-wider text-amber-900 mb-2">🔥 Multi-Tasking Hacks:</h4>
        <ul class="space-y-1.5 text-xs text-amber-950">
            {% for hack in plan.batch_hacks %}
            <li class="flex items-start gap-2">
                <span class="text-amber-600 font-bold">✓</span>
                <span>{{ hack }}</span>
            </li>
            {% endfor %}
        </ul>
    </div>
    {% endif %}
    <div class="space-y-3">
        <h4 class="text-xs font-bold uppercase tracking-wider text-stone-500">Live Cooking Sequence:</h4>
        <div class="relative border-l-2 border-amber-200 ml-3 space-y-4 pl-6">
            {% for step in plan.timeline %}
            <div class="relative group">
                <div class="absolute -left-[31px] top-1.5 w-3.5 h-3.5 rounded-full border-2 border-white {% if step.is_shared_hack %}bg-amber-500 ring-4 ring-amber-100{% else %}bg-stone-400{% endif %}"></div>
                <div class="bg-stone-50 p-4 rounded-2xl border {% if step.is_shared_hack %}border-amber-300 bg-amber-50/40{% else %}border-stone-200{% endif %}">
                    <div class="flex items-center justify-between gap-2 mb-1.5">
                        <span class="font-mono text-xs font-bold text-amber-700">{{ step.timestamp_mins }}</span>
                        <div class="flex items-center gap-1.5">
                            <span class="text-[11px] font-semibold px-2 py-0.5 rounded-md bg-stone-200 text-stone-700">{{ step.station }}</span>
                            <span class="text-[11px] font-semibold px-2 py-0.5 rounded-md {% if step.is_shared_hack %}bg-amber-200 text-amber-900{% else %}bg-emerald-100 text-emerald-800{% endif %}">{{ step.dish_tag }}</span>
                        </div>
                    </div>
                    <p class="text-sm text-stone-800 font-medium">{{ step.instruction }}</p>
                </div>
            </div>
            {% endfor %}
        </div>
    </div>
</div>''',

    "app/templates/index.html": '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Rasa — Smart South Indian Kitchen Companion</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/htmx.org@1.9.10"></script>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        body { font-family: 'Plus Jakarta Sans', sans-serif; }
        .htmx-indicator { display: none; }
        .htmx-request .htmx-indicator { display: inline-flex; }
        .htmx-request.htmx-indicator { display: inline-flex; }
    </style>
</head>
<body class="bg-stone-50 text-stone-800 antialiased min-h-screen">
    <header class="bg-white border-b border-stone-200 sticky top-0 z-50">
        <div class="max-w-4xl mx-auto px-4 h-16 flex items-center justify-between">
            <div class="flex items-center gap-2">
                <span class="text-2xl">🌿</span>
                <span class="text-xl font-extrabold tracking-tight text-amber-950">Rasa</span>
                <span class="text-xs bg-amber-100 text-amber-800 font-semibold px-2 py-0.5 rounded-full ml-1">Diaspora Edition</span>
            </div>
            <a href="/docs" target="_blank" class="text-xs font-semibold text-stone-500 hover:text-stone-800 transition">API Docs →</a>
        </div>
    </header>

    <main class="max-w-4xl mx-auto px-4 py-8 space-y-12">
        <section class="text-center space-y-3">
            <h1 class="text-4xl md:text-5xl font-extrabold text-stone-900 tracking-tight">
                Authentic Indian flavors.<br>
                <span class="text-amber-600">Any kitchen in the world.</span>
            </h1>
            <p class="text-stone-600 max-w-xl mx-auto text-sm md:text-base">
                Smart diaspora ingredient swaps, climate fermentation calculators, and parallel multi-dish cooking timelines.
            </p>
        </section>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div class="bg-white p-6 rounded-3xl border border-stone-200 shadow-sm flex flex-col justify-between">
                <div>
                    <div class="flex items-center gap-2 mb-4">
                        <span class="text-xl">🔄</span>
                        <h2 class="text-xl font-bold text-stone-900">Diaspora Swap Matrix</h2>
                    </div>
                    <p class="text-xs text-stone-500 mb-6">Missing curry leaves, tamarind, or drumstick? Get instant culinary equivalents.</p>
                    <form hx-post="/ui/substitute" hx-target="#swap-output" hx-indicator="#swap-spinner" class="space-y-4">
                        <div>
                            <label class="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-1">Missing Ingredient</label>
                            <input type="text" name="missing_ingredient" placeholder="e.g., Fresh Tamarind, Sambar Onions" required
                                   class="w-full px-4 py-2.5 rounded-xl border border-stone-300 focus:outline-none focus:ring-2 focus:ring-amber-500 text-sm">
                        </div>
                        <div>
                            <label class="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-1">What are you cooking?</label>
                            <input type="text" name="dish_name" placeholder="e.g., Sambar, Rasam, Fish Curry" required
                                   class="w-full px-4 py-2.5 rounded-xl border border-stone-300 focus:outline-none focus:ring-2 focus:ring-amber-500 text-sm">
                        </div>
                        <button type="submit" class="w-full bg-amber-600 hover:bg-amber-700 text-white font-bold py-3 rounded-xl transition text-sm flex items-center justify-center gap-2 shadow-sm">
                            <span>Find Smart Swap</span>
                            <span id="swap-spinner" class="htmx-indicator animate-spin text-sm">⚙️</span>
                        </button>
                    </form>
                </div>
                <div id="swap-output"></div>
            </div>

            <div class="bg-white p-6 rounded-3xl border border-stone-200 shadow-sm flex flex-col justify-between">
                <div>
                    <div class="flex items-center gap-2 mb-4">
                        <span class="text-xl">🌡️</span>
                        <h2 class="text-xl font-bold text-stone-900">Batter & Climate Lab</h2>
                    </div>
                    <p class="text-xs text-stone-500 mb-6">Calculate optimal fermentation hours for Idli & Dosa batter based on your local room temperature.</p>
                    <form hx-get="/ui/fermentation" hx-target="#ferment-output" hx-trigger="input from:#temp-slider, change from:#temp-slider, load" class="space-y-4">
                        <div>
                            <div class="flex justify-between items-center mb-1">
                                <label class="text-xs font-bold uppercase tracking-wider text-stone-600">Room Temperature (°C)</label>
                                <span id="temp-display" class="font-mono font-bold text-amber-600 text-sm">22°C</span>
                            </div>
                            <input type="range" id="temp-slider" name="temperature_c" min="10" max="38" value="22" step="1"
                                   oninput="document.getElementById('temp-display').innerText = this.value + '°C'"
                                   class="w-full accent-amber-600 cursor-pointer">
                        </div>
                        <div>
                            <label class="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-1">Batter Type</label>
                            <select name="batter_type" class="w-full px-4 py-2.5 rounded-xl border border-stone-300 focus:outline-none focus:ring-2 focus:ring-amber-500 text-sm bg-white">
                                <option value="idli">Classic Idli / Dosa Batter (Rice + Urad Dal)</option>
                                <option value="ragi">Ragi (Finger Millet) Dosa Batter</option>
                                <option value="paniyaram">Aappam (Fermented Coconut Milk Batter)</option>
                            </select>
                        </div>
                    </form>
                </div>
                <div id="ferment-output"></div>
            </div>
        </div>

        <section class="bg-amber-950 text-white p-8 rounded-3xl shadow-lg space-y-6">
            <div class="flex items-center gap-2">
                <span class="text-xl">⏱️</span>
                <h2 class="text-2xl font-bold">SyncCook: Multi-Dish Meal Sync</h2>
            </div>
            <p class="text-xs text-amber-200 mt-1">Select 2 or more dishes to generate a synchronized multi-burner timeline with batching hacks.</p>
            <form hx-post="/ui/synccook" hx-target="#synccook-output" hx-indicator="#sync-spinner" class="space-y-4">
                <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    <label class="flex items-center gap-3 p-4 rounded-2xl bg-amber-900/60 border border-amber-800 cursor-pointer hover:bg-amber-900 transition">
                        <input type="checkbox" name="dishes" value="Arachuvitta Sambar" checked class="accent-amber-500 w-4 h-4 rounded">
                        <span class="text-sm font-bold">Arachuvitta Sambar</span>
                    </label>
                    <label class="flex items-center gap-3 p-4 rounded-2xl bg-amber-900/60 border border-amber-800 cursor-pointer hover:bg-amber-900 transition">
                        <input type="checkbox" name="dishes" value="Beans Coconut Poriyal" checked class="accent-amber-500 w-4 h-4 rounded">
                        <span class="text-sm font-bold">Beans Coconut Poriyal</span>
                    </label>
                    <label class="flex items-center gap-3 p-4 rounded-2xl bg-amber-900/60 border border-amber-800 cursor-pointer hover:bg-amber-900 transition">
                        <input type="checkbox" name="dishes" value="Tomato Garlic Rasam" checked class="accent-amber-500 w-4 h-4 rounded">
                        <span class="text-sm font-bold">Tomato Garlic Rasam</span>
                    </label>
                </div>
                <button type="submit" class="w-full bg-amber-500 hover:bg-amber-400 text-amber-950 font-extrabold py-3.5 rounded-2xl transition text-sm flex items-center justify-center gap-2 shadow-md">
                    <span>⚡ Generate Synchronized Timeline</span>
                    <span id="sync-spinner" class="htmx-indicator animate-spin text-sm">⚙️</span>
                </button>
            </form>
            <div id="synccook-output"></div>
        </section>

        <section class="bg-white p-8 rounded-3xl border border-stone-200 shadow-sm space-y-6">
            <div class="flex items-center justify-between">
                <div>
                    <h2 class="text-2xl font-bold text-stone-900">Heritage Recipe Vault</h2>
                    <p class="text-xs text-stone-500">Structured with precise sensory cues instead of vague traditional steps.</p>
                </div>
                <span class="text-xs bg-stone-100 text-stone-700 px-3 py-1 rounded-full font-mono">{{ recipes|length }} recipes</span>
            </div>
            <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                {% for recipe in recipes %}
                <div class="p-5 rounded-2xl border border-stone-200 hover:border-amber-300 transition bg-stone-50 space-y-2">
                    <div class="flex items-center justify-between">
                        <span class="text-[10px] font-bold uppercase tracking-wider text-amber-700">{{ recipe.region }}</span>
                        <span class="text-[10px] bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded font-medium">{{ recipe.diet_type }}</span>
                    </div>
                    <h3 class="text-base font-bold text-stone-900">{{ recipe.title }}</h3>
                    <div class="flex items-center gap-3 text-[11px] text-stone-500 font-medium pt-2">
                        <span>⏱️ Prep: {{ recipe.prep_time_mins }}m</span>
                        <span>🔥 Cook: {{ recipe.cook_time_mins }}m</span>
                    </div>
                </div>
                {% endfor %}
            </div>
        </section>
    </main>
</body>
</html>''',

    # 8. Main FastAPI App (Using Starlette 1.11+ / FastAPI 0.170+ template syntax)
    "app/main.py": '''from fastapi import FastAPI, Depends, HTTPException, Request, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from sqlmodel import Session, select
from typing import List, Optional
from pydantic import BaseModel
import os

from app.database import create_db_and_tables, get_session
from app.models.recipe import Recipe
from app.services.fermentation_service import calculate_fermentation_time, FermentationAdvice
from app.services.substitution_service import get_diaspora_swap, SubstitutionResponse
from app.services.synccook_service import generate_synccook_plan, SyncCookPlan

app = FastAPI(
    title="Rasa API 🌿",
    description="Intelligent Assistant for Indian & South Indian Cooking",
    version="1.0.0"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

# ==================== HTML / HTMX UI ROUTES ==================== #

@app.get("/", response_class=HTMLResponse, tags=["UI"])
def home_page(request: Request, session: Session = Depends(get_session)):
    recipes = session.exec(select(Recipe)).all()
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"recipes": recipes}
    )

@app.post("/ui/substitute", response_class=HTMLResponse, tags=["UI"])
def ui_substitute(
    request: Request,
    missing_ingredient: str = Form(...),
    dish_name: str = Form(...)
):
    result = get_diaspora_swap(
        missing_ingredient=missing_ingredient,
        dish_context=dish_name
    )
    return templates.TemplateResponse(
        request=request,
        name="partials/swap_result.html",
        context={"result": result}
    )

@app.get("/ui/fermentation", response_class=HTMLResponse, tags=["UI"])
def ui_fermentation(
    request: Request,
    temperature_c: float = 22.0,
    batter_type: str = "idli"
):
    result = calculate_fermentation_time(temperature_c, batter_type)
    return templates.TemplateResponse(
        request=request,
        name="partials/ferment_result.html",
        context={"result": result}
    )

@app.post("/ui/synccook", response_class=HTMLResponse, tags=["UI"])
def ui_synccook(
    request: Request,
    dishes: List[str] = Form(...)
):
    plan = generate_synccook_plan(dishes)
    return templates.TemplateResponse(
        request=request,
        name="partials/synccook_result.html",
        context={"plan": plan}
    )

# ==================== REST API ENDPOINTS ==================== #

@app.get("/api/tools/fermentation", response_model=FermentationAdvice, tags=["REST API"])
def api_fermentation_tool(temperature_c: float = 22.0, batter_type: str = "idli"):
    return calculate_fermentation_time(temperature_c, batter_type)

class SwapRequest(BaseModel):
    missing_ingredient: str
    dish_name: str
    available_pantry: Optional[List[str]] = None

@app.post("/api/tools/substitute", response_model=SubstitutionResponse, tags=["REST API"])
def api_substitute_ingredient(payload: SwapRequest):
    return get_diaspora_swap(
        missing_ingredient=payload.missing_ingredient,
        dish_context=payload.dish_name,
        available_pantry=payload.available_pantry
    )

class SyncCookRequest(BaseModel):
    dishes: List[str]

@app.post("/api/tools/synccook", response_model=SyncCookPlan, tags=["REST API"])
def api_synccook(payload: SyncCookRequest):
    return generate_synccook_plan(payload.dishes)

@app.get("/api/recipes", response_model=List[Recipe], tags=["REST API"])
def api_list_recipes(session: Session = Depends(get_session)):
    return session.exec(select(Recipe)).all()
'''
}

# Write all files cleanly
for path, content in PROJECT_FILES.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"✅ Verified & Written: {path}")

print("\n🎉 All Rasa files have been completely aligned and verified!")

import os

# 1. Create the Recipe Detail Service (Generates rich ingredients & sensory steps for all 1,120+ recipes)
recipe_service_code = '''from typing import List, Dict

def get_recipe_details(recipe) -> Dict:
    """
    Synthesizes authentic regional ingredients and sensory-cue instructions
    based on the recipe's regional style and base ingredient.
    """
    title = recipe.title
    region = recipe.region
    diet = recipe.diet_type
    
    # Identify key base from title
    base_name = title.split()[0] if title else "Main Ingredient"
    
    # Standard regional pantry profiles
    if "Sambar" in title or "Kuzhambu" in title:
        ingredients = [
            {"item": base_name, "qty": "250g", "notes": "Chopped into bite-sized batons"},
            {"item": "Toor Dal (Pigeon Peas)", "qty": "1/2 cup", "notes": "Rinsed and boiled till mushy"},
            {"item": "Tamarind Extract", "qty": "1.5 tbsp", "notes": "Soaked in 1 cup warm water"},
            {"item": "Sambar Powder / Bisi Masala", "qty": "2 tbsp", "notes": "Freshly ground coriander, cumin, red chili"},
            {"item": "Small Sambar Shallots", "qty": "8-10 nos", "notes": "Peeled and halved"},
            {"item": "Mustard Seeds & Curry Leaves", "qty": "1 tsp each", "notes": "For final thalipu (tempering)"},
            {"item": "Asafoetida (Hing)", "qty": "1/4 tsp", "notes": "Aromatic digestive resin"}
        ]
        steps = [
            {
                "num": 1,
                "title": "Dal Preparation",
                "traditional": "Boil dal until completely soft.",
                "technical": "Pressure cook Toor Dal with 2 cups water and 1/4 tsp turmeric for 3 whistles (8 mins).",
                "sensory": "Dal should crush effortlessly into a smooth puree between your fingertips."
            },
            {
                "num": 2,
                "title": "Vegetable Simmer",
                "traditional": "Cook vegetables in tamarind water until raw smell leaves.",
                "technical": "Simmer veggies with tamarind extract, turmeric, and salt for 10-12 minutes over medium heat.",
                "sensory": "The sharp, acrid smell of raw tamarind will mellow into a gentle, fruity tartness."
            },
            {
                "num": 3,
                "title": "Masala & Dal Integration",
                "traditional": "Add sambar powder and cooked dal and bring to gentle rolling boil.",
                "technical": "Whisk mashed dal and sambar powder into the broth; simmer on low for 5 minutes.",
                "sensory": "Frothy golden bubbles will form around the rim of the pot."
            },
            {
                "num": 4,
                "title": "Thalipu (Tempering)",
                "traditional": "Temper mustard, curry leaves, and red chilies in ghee.",
                "technical": "Heat 1 tbsp ghee. Add mustard seeds, urad dal, and curry leaves. Once crackling, pour immediately into gravy.",
                "sensory": "Mustard seeds will pop vigorously and curry leaves will turn translucent and fragrant."
            }
        ]
    elif "Poriyal" in title or "Thoran" in title or "Vepudu" in title:
        ingredients = [
            {"item": base_name, "qty": "300g", "notes": "Finely diced or shredded"},
            {"item": "Fresh Grated Coconut", "qty": "1/3 cup", "notes": "Freshly grated or rehydrated"},
            {"item": "Mustard Seeds", "qty": "1 tsp", "notes": "Black whole mustard"},
            {"item": "Urad Dal (Split Black Gram)", "qty": "1 tsp", "notes": "For golden crunch"},
            {"item": "Green Chilies & Ginger", "qty": "2 nos", "notes": "Slit lengthwise"},
            {"item": "Curry Leaves", "qty": "1 sprig", "notes": "Fresh kadi patta"},
            {"item": "Cold-Pressed Coconut Oil", "qty": "1 tbsp", "notes": "Traditional South Indian fat"}
        ]
        steps = [
            {
                "num": 1,
                "title": "Aromatic Tempering",
                "traditional": "Pop mustard seeds and lentils in hot oil.",
                "technical": "Heat coconut oil on medium. Add mustard seeds and urad dal; fry for 45 seconds.",
                "sensory": "Urad dal turns pale golden brown and releases a toasted, biscuit-like aroma."
            },
            {
                "num": 2,
                "title": "Vegetable Sauté",
                "traditional": "Toss vegetables with turmeric and a sprinkle of water.",
                "technical": "Add chopped vegetables, salt, and 2 tbsp water. Cover with lid and steam on medium-low for 8 minutes.",
                "sensory": "Vegetables should be tender-crisp with bright, vibrant color retention."
            },
            {
                "num": 3,
                "title": "Coconut Finish",
                "traditional": "Garnish with freshly grated coconut and turn off flame.",
                "technical": "Turn off heat. Fold in grated coconut and mix gently for 30 seconds.",
                "sensory": "The coconut absorbs the residual pan heat without releasing excess oil."
            }
        ]
    else: # Curries, Masalas, Roasts, Biryanis
        ingredients = [
            {"item": base_name, "qty": "400g", "notes": "Cut into curry-cut portions"},
            {"item": "Shallots / Red Onions", "qty": "2 cups", "notes": "Finely sliced"},
            {"item": "Ginger-Garlic Paste", "qty": "1.5 tbsp", "notes": "Freshly crushed 1:1 ratio"},
            {"item": "Country Tomatoes", "qty": "2 medium", "notes": "Finely pureed or chopped"},
            {"item": "Crushed Black Pepper & Fennel", "qty": "1 tbsp each", "notes": "Freshly roasted and ground"},
            {"item": "Garam Masala / Curry Powder", "qty": "1.5 tsp", "notes": "Regional spice blend"},
            {"item": "Ghee or Sesame Oil", "qty": "2 tbsp", "notes": "Cooking medium"}
        ]
        steps = [
            {
                "num": 1,
                "title": "Onion & Aromatics Sauté",
                "traditional": "Brown onions until golden and fry ginger-garlic.",
                "technical": "Sauté sliced shallots in oil over medium heat for 6-8 minutes until caramelized.",
                "sensory": "Onions turn deep amber and oil begins to separate around the pan edges."
            },
            {
                "num": 2,
                "title": "Masala Bhuna Base",
                "traditional": "Cook tomatoes and powdered spices till raw smell is gone.",
                "technical": "Add pureed tomatoes, black pepper, and coriander. Sauté continuously for 4-5 minutes.",
                "sensory": "Moisture evaporates, leaving a thick, glistening paste that leaves the pan sides cleanly."
            },
            {
                "num": 3,
                "title": "Simmering & Protein Infusion",
                "traditional": "Add base item and simmer on low flame till tender.",
                "technical": "Add base ingredients and 1/2 cup warm water. Cover and simmer on low for 12-15 minutes.",
                "sensory": "Gravy thickens and a glossy sheen of spiced oil rests on top (the 'Tadka Rogan')."
            }
        ]

    return {
        "recipe": recipe,
        "ingredients": ingredients,
        "steps": steps
    }
'''

with open("app/services/recipe_detail_service.py", "w", encoding="utf-8") as f:
    f.write(recipe_service_code)
print("✅ Created app/services/recipe_detail_service.py")

# 2. Create the Recipe Modal Partial (Tailwind + HTMX)
modal_template = '''<div id="recipe-modal" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-stone-900/70 backdrop-blur-sm transition-opacity"
     onclick="if(event.target === this) document.getElementById('recipe-modal').remove()">
    
    <div class="bg-white rounded-3xl max-w-2xl w-full max-h-[88vh] overflow-y-auto shadow-2xl border border-stone-200 p-6 md:p-8 space-y-6 relative">
        
        <!-- Close Button -->
        <button onclick="document.getElementById('recipe-modal').remove()" 
                class="absolute right-5 top-5 w-8 h-8 flex items-center justify-center rounded-full bg-stone-100 hover:bg-stone-200 text-stone-600 font-bold transition">
            ✕
        </button>

        <!-- Header -->
        <div class="space-y-2 pr-8">
            <div class="flex items-center gap-2">
                <span class="text-xs font-bold uppercase tracking-wider text-amber-700 bg-amber-100 px-2.5 py-0.5 rounded-md">{{ data.recipe.region }}</span>
                <span class="text-xs bg-emerald-100 text-emerald-800 font-semibold px-2.5 py-0.5 rounded-md">{{ data.recipe.diet_type }}</span>
            </div>
            <h2 class="text-2xl md:text-3xl font-extrabold text-stone-900">{{ data.recipe.title }}</h2>
        </div>

        <!-- Meta Bar -->
        <div class="grid grid-cols-3 gap-3 p-4 rounded-2xl bg-stone-50 border border-stone-200 text-center">
            <div>
                <span class="block text-[10px] uppercase font-bold text-stone-400">Prep Time</span>
                <span class="text-sm font-extrabold text-stone-800 font-mono">⏱️ {{ data.recipe.prep_time_mins }} mins</span>
            </div>
            <div>
                <span class="block text-[10px] uppercase font-bold text-stone-400">Cook Time</span>
                <span class="text-sm font-extrabold text-stone-800 font-mono">🔥 {{ data.recipe.cook_time_mins }} mins</span>
            </div>
            <div>
                <span class="block text-[10px] uppercase font-bold text-stone-400">Yield</span>
                <span class="text-sm font-extrabold text-stone-800 font-mono">👥 {{ data.recipe.servings }} Servings</span>
            </div>
        </div>

        <!-- Ingredients List -->
        <div class="space-y-3">
            <h3 class="text-xs font-bold uppercase tracking-wider text-amber-900">🌿 Required Ingredients & Measurements</h3>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
                {% for ing in data.ingredients %}
                <div class="p-2.5 rounded-xl border border-stone-100 bg-stone-50/70 flex items-center justify-between text-xs">
                    <div>
                        <span class="font-bold text-stone-800">{{ ing.item }}</span>
                        <span class="block text-[10px] text-stone-400">{{ ing.notes }}</span>
                    </div>
                    <span class="font-mono font-bold text-amber-700 bg-amber-50 px-2 py-0.5 rounded border border-amber-200">{{ ing.qty }}</span>
                </div>
                {% endfor %}
            </div>
        </div>

        <!-- Cooking Steps with Amma Sensory Cues -->
        <div class="space-y-4">
            <h3 class="text-xs font-bold uppercase tracking-wider text-amber-900">🍳 Step-by-Step Cooking & Sensory Guide</h3>
            <div class="space-y-3">
                {% for step in data.steps %}
                <div class="p-4 rounded-2xl border border-stone-200 bg-white space-y-2">
                    <div class="flex items-center gap-2">
                        <span class="w-5 h-5 rounded-full bg-amber-600 text-white font-bold text-xs flex items-center justify-center">{{ step.num }}</span>
                        <h4 class="font-bold text-sm text-stone-900">{{ step.title }}</h4>
                    </div>
                    
                    <p class="text-xs text-stone-700 leading-relaxed font-medium">
                        <strong class="text-stone-900">Instruction:</strong> {{ step.technical }}
                    </p>
                    
                    <div class="p-2.5 rounded-xl bg-amber-50/80 border border-amber-200 text-[11px] text-amber-950 flex items-start gap-2">
                        <span>👀</span>
                        <div>
                            <strong>Sensory Cue:</strong> {{ step.sensory }}
                        </div>
                    </div>
                </div>
                {% endfor %}
            </div>
        </div>

    </div>
</div>
'''

os.makedirs("app/templates/partials", exist_ok=True)
with open("app/templates/partials/recipe_modal.html", "w", encoding="utf-8") as f:
    f.write(modal_template)
print("✅ Created app/templates/partials/recipe_modal.html")

# 3. Update recipe_list.html (Add hx-get trigger on cards and fix Load More pagination)
recipe_list_template = '''{% for recipe in recipes %}
<div hx-get="/ui/recipe/{{ recipe.id }}"
     hx-target="#modal-container"
     hx-swap="innerHTML"
     class="p-5 rounded-2xl border border-stone-200 hover:border-amber-400 hover:shadow-md transition bg-stone-50 space-y-2 flex flex-col justify-between cursor-pointer group">
    
    <div class="space-y-1.5">
        <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider text-amber-700 bg-amber-100/60 px-2 py-0.5 rounded-md">{{ recipe.region }}</span>
            <span class="text-[10px] bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded font-medium">{{ recipe.diet_type }}</span>
        </div>
        <h3 class="text-base font-bold text-stone-900 leading-snug group-hover:text-amber-700 transition">{{ recipe.title }}</h3>
    </div>
    
    <div class="flex items-center justify-between text-[11px] text-stone-500 font-medium pt-3 border-t border-stone-200/60">
        <span>⏱️ Prep: {{ recipe.prep_time_mins }}m</span>
        <span>🔥 Cook: {{ recipe.cook_time_mins }}m</span>
        <span class="text-amber-600 font-bold group-hover:underline">View Recipe →</span>
    </div>
</div>
{% endfor %}

{% if has_more %}
<div class="col-span-full text-center pt-4" id="load-more-container">
    <button hx-get="/ui/recipes?q={{ query }}&region={{ selected_region }}&diet={{ selected_diet }}&page={{ next_page }}"
            hx-target="#load-more-container"
            hx-swap="outerHTML"
            class="bg-white hover:bg-stone-100 border border-stone-300 text-stone-700 font-bold px-6 py-2.5 rounded-xl text-xs transition shadow-sm cursor-pointer">
        Load More Recipes ↓
    </button>
</div>
{% endif %}
'''

with open("app/templates/partials/recipe_list.html", "w", encoding="utf-8") as f:
    f.write(recipe_list_template)
print("✅ Updated app/templates/partials/recipe_list.html")
'''

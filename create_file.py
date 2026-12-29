import os

content = """{% for recipe in recipes %}
<div class="p-5 rounded-2xl border border-stone-200 hover:border-amber-400 hover:shadow-md transition bg-stone-50 space-y-2 flex flex-col justify-between">
    <div class="space-y-1.5">
        <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider text-amber-700 bg-amber-100/60 px-2 py-0.5 rounded-md">{{ recipe.region }}</span>
            <span class="text-[10px] bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded font-medium">{{ recipe.diet_type }}</span>
        </div>
        <h3 class="text-base font-bold text-stone-900 leading-snug">{{ recipe.title }}</h3>
    </div>
    <div class="flex items-center justify-between text-[11px] text-stone-500 font-medium pt-3 border-t border-stone-200/60">
        <span>⏱️ Prep: {{ recipe.prep_time_mins }}m</span>
        <span>🔥 Cook: {{ recipe.cook_time_mins }}m</span>
        <span>👥 {{ recipe.servings }} Servings</span>
    </div>
</div>
{% endfor %}

{% if has_more %}
<div class="col-span-full text-center pt-4" id="load-more-container">
    <button hx-get="/ui/recipes?q={{ query }}&region={{ selected_region }}&diet={{ selected_diet }}&page={{ next_page }}"
            hx-target="#recipe-grid"
            hx-swap="beforeend"
            hx-indicator="#search-spinner"
            hx-select="#recipe-grid > *"
            class="bg-white hover:bg-stone-100 border border-stone-300 text-stone-700 font-bold px-6 py-2.5 rounded-xl text-xs transition shadow-sm cursor-pointer">
        Load More Recipes ↓
    </button>
</div>
{% endif %}"""

os.makedirs("app/templates/partials", exist_ok=True)
with open("app/templates/partials/recipe_list.html", "w", encoding="utf-8") as f:
    f.write(content)

print("✅ Successfully created app/templates/partials/recipe_list.html!")

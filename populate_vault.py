import random
from sqlmodel import Session, select, delete
from app.database import engine, create_db_and_tables
from app.models.recipe import Recipe

# ==================== BASES & INGREDIENTS ==================== #

NON_VEG_BASES = [
    "Chettinad Country Chicken (Nattu Kozhi)",
    "Tender Mutton (Lamb)",
    "Vanjaram / Kingfish",
    "Malabar Tiger Prawns",
    "Boiled Egg",
    "Mud Crab (Nandu)",
    "Boneless Chicken",
    "Spicy Minced Keema",
    "Pomfret Fish",
    "Squid (Koonthal)",
    "Bone-in Mutton Chops"
]

VEG_DAIRY_BASES = [
    "Malai Paneer",
    "Mushroom & Baby Corn",
    "Soya Chunks (Mealmaker)",
    "Lotus Stem (Kamal Kakdi)"
]

VEGAN_VEGETABLE_BASES = [
    "Tender Drumstick (Murungakkai)",
    "Raw Banana (Vazhaikkai)",
    "Ash Gourd (Pusanikai)",
    "Chayote Squash (Chow-Chow)",
    "French Beans & Carrot",
    "Baby Potato (Urulaikizhangu)",
    "Crispy Okra (Vendakkai)",
    "Brinjal / Eggplant (Kathirikai)",
    "Elephant Foot Yam (Senaikilangu)",
    "Colocasia / Arbi (Seppankilangu)",
    "Cauliflower & Green Peas",
    "Snake Gourd (Pudalangai)",
    "Bitter Gourd (Pavakkai)",
    "Palak & Fenugreek Greens",
    "Sweet Pumpkin (Parangikai)"
]

# ==================== REGIONAL STYLES & DISH VARIATIONS ==================== #

REGIONAL_PREPARATIONS = [
    # TAMIL NADU & CHETTINAD
    ("Milagu Masala (Black Pepper Gravy)", "Chettinad", 15, 25),
    ("Arachuvitta Sambar / Kuzhambu", "Tamil Nadu", 15, 20),
    ("Puli Kuzhambu (Tangy Tamarind Stew)", "Tamil Nadu", 10, 25),
    ("Sukka Fry (Dry Roasted with Fennel & Curry Leaves)", "Chettinad", 10, 20),
    ("Karuveppilai (Curry Leaf) Thokku", "Tamil Nadu", 10, 15),
    ("Poriyal (Tempered Coconut Stir-Fry)", "Tamil Nadu", 8, 12),
    ("Kootu (Lentil & Coconut Simmer)", "Tamil Nadu", 12, 18),
    ("Madurai Street-Style Salna", "Tamil Nadu", 15, 30),

    # KERALA & MALABAR
    ("Varutharacha Curry (Toasted Coconut & Spices)", "Kerala", 20, 25),
    ("Malabar Roast with Shallots & Green Chili", "Malabar", 15, 22),
    ("Nadan Stew (Ishtu) with Coconut Milk", "Kerala", 10, 20),
    ("Meen Pollichathu (Banana Leaf Pan-Seared)", "Kerala", 15, 18),
    ("Thoran (Dry Sauté with Coconut & Cumin)", "Kerala", 10, 12),
    ("Moru Curry (Spiced Buttermilk Tempering)", "Kerala", 5, 10),
    ("Avial (Curd & Coconut Medley)", "Kerala", 15, 15),

    # ANDHRA PRADESH & TELANGANA
    ("Gongura (Sorrel Leaf) Spicy Curry", "Andhra Pradesh", 15, 28),
    ("Guntur Mirchi Roast (Fiery Red Chili Fry)", "Andhra Pradesh", 10, 20),
    ("Vepudu (Crispy Garlic Spiced Dry Fry)", "Andhra Pradesh", 10, 18),
    ("Rayalaseema Iguru (Rich Semi-Gravy)", "Telangana", 15, 25),
    ("Pulusu (Tangy Onion & Fenugreek Broth)", "Andhra Pradesh", 10, 22),

    # KARNATAKA & MANGALORE
    ("Kundapura Ghee Roast", "Karnataka", 15, 22),
    ("Mangalorean Gassi (Coconut Coriander Curry)", "Konkan", 15, 25),
    ("Udupi Sukka with Freshly Ground Masala", "Udupi", 12, 18),
    ("Saaru (Peppery Tomato Lentil Extract)", "Karnataka", 5, 12),

    # HYDERABADI & MUGHLAI
    ("Dum Biryani with Fried Onions & Mint", "Hyderabadi", 30, 40),
    ("Korma with Cashew Poppy Paste", "Hyderabadi", 20, 30),
    ("Nizami Handi Gravy", "Hyderabadi", 15, 25),

    # NORTH INDIAN / PAN-INDIAN
    ("Tikka Masala in Charred Tomato Cream", "North Indian", 20, 25),
    ("Kadai Masala with Crushed Coriander & Bell Peppers", "North Indian", 15, 20),
    ("Dhaba Style Bhuna Masala", "North Indian", 15, 25),
    ("Saagwala (Spiced Pureed Greens Base)", "North Indian", 15, 20),
    ("Makhani Butter Gravy", "North Indian", 20, 30),

    # BENGALI & GOAN COASTAL
    ("Shorshe Jhol (Pungent Mustard & Green Chili)", "Bengali", 12, 18),
    ("Goan Caldine (Mild Coconut Milk Stew)", "Goan", 10, 18),
    ("Goan Xacuti with Roasted Coconut & Star Anise", "Goan", 20, 28),
]

def populate_database():
    create_db_and_tables()

    with Session(engine) as session:
        # 1. Clear any existing test recipes so we have a clean slate
        session.exec(delete(Recipe))
        session.commit()
        print("🧹 Cleaned old recipe entries.")

        all_recipes = []

        # 2. Build Non-Vegetarian Recipes (approx 400+)
        for base in NON_VEG_BASES:
            for dish_style, region, prep, cook in REGIONAL_PREPARATIONS:
                # Filter out pure-veg style names that don't match meats
                if "Sambar" in dish_style or "Avial" in dish_style or "Kootu" in dish_style:
                    continue
                title = f"{base} {dish_style}"
                all_recipes.append(Recipe(
                    title=title,
                    region=region,
                    diet_type="Non-Veg",
                    prep_time_mins=prep + random.randint(2, 6),
                    cook_time_mins=cook + random.randint(5, 12),
                    servings=random.choice([2, 4, 6])
                ))

        # 3. Build Vegetarian (Dairy/Paneer) Recipes (approx 150+)
        for base in VEG_DAIRY_BASES:
            for dish_style, region, prep, cook in REGIONAL_PREPARATIONS:
                if "Pollichathu" in dish_style or "Jhol" in dish_style:
                    continue
                title = f"{base} {dish_style}"
                all_recipes.append(Recipe(
                    title=title,
                    region=region,
                    diet_type="Vegetarian",
                    prep_time_mins=prep + random.randint(0, 4),
                    cook_time_mins=cook + random.randint(0, 6),
                    servings=4
                ))

        # 4. Build Vegan (Vegetable / Plant-Based) Recipes (approx 550+)
        for base in VEGAN_VEGETABLE_BASES:
            for dish_style, region, prep, cook in REGIONAL_PREPARATIONS:
                if "Pollichathu" in dish_style or "Biryani" in dish_style:
                    continue
                title = f"{base} {dish_style}"
                all_recipes.append(Recipe(
                    title=title,
                    region=region,
                    diet_type="Vegan",
                    prep_time_mins=prep + random.randint(-2, 3),
                    cook_time_mins=cook + random.randint(-2, 5),
                    servings=random.choice([2, 4])
                ))

        # 5. Bulk insert all recipes in one fast transaction
        session.add_all(all_recipes)
        session.commit()

        # Count verification
        total = len(session.exec(select(Recipe)).all())
        non_veg = len(session.exec(select(Recipe).where(Recipe.diet_type == "Non-Veg")).all())
        veg = len(session.exec(select(Recipe).where(Recipe.diet_type == "Vegetarian")).all())
        vegan = len(session.exec(select(Recipe).where(Recipe.diet_type == "Vegan")).all())

        print(f"\n🎉 Successfully loaded {total} Authentic Regional Recipes!")
        print(f"   🍖 Non-Veg Recipes:    {non_veg}")
        print(f"   🧀 Vegetarian Recipes: {veg}")
        print(f"   🌿 Vegan Recipes:      {vegan}")

if __name__ == "__main__":
    populate_database()

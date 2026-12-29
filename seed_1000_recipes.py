import random
from sqlmodel import Session, select
from app.database import engine, create_db_and_tables
from app.models.recipe import Recipe, Ingredient, RecipeIngredient, Instruction

REGIONS = [
    "Tamil Nadu", "Kerala", "Andhra Pradesh", "Telangana",
    "Karnataka", "Chettinad", "Malabar", "Konkan",
    "North Indian", "Bengali", "Gujarati", "Goan", "Udupi", "Hyderabadi"
]

DIETS = ["Vegan", "Vegetarian", "Non-Veg", "Jain (No Onion/Garlic)"]

BASE_VEGETABLES = [
    "Drumstick", "Raw Banana", "Ash Gourd (Pusanikai)", "Chayote (Chow-Chow)",
    "French Beans", "Carrot", "Potato", "Okra (Vendakkai)", "Brinjal (Kathirikai)",
    "Snake Gourd (Pudalangai)", "Bitter Gourd (Pavakkai)", "Elephant Yam (Senaikilangu)",
    "Colocasia (Seppankilangu)", "Paneer", "Mushroom", "Baby Corn", "Cauliflower",
    "Spinach (Palak)", "Fenugreek Leaves (Methi)", "Cabbage", "Green Peas"
]

DISH_TYPES = [
    ("Arachuvitta Sambar", "Tamil Nadu", "Vegan", 15, 25),
    ("Thoran (Dry Coconut Stir Fry)", "Kerala", "Vegan", 10, 15),
    ("Kootu (Lentil & Vegetable Stew)", "Tamil Nadu", "Vegan", 15, 20),
    ("Gutti Vankaya Kura (Stuffed Brinjal)", "Andhra Pradesh", "Vegetarian", 20, 30),
    ("Bisi Bele Bath", "Karnataka", "Vegetarian", 20, 35),
    ("Chettinad Pepper Masala", "Chettinad", "Vegan", 15, 25),
    ("Puli Kozhambu (Tamarind Gravy)", "Tamil Nadu", "Vegan", 10, 25),
    ("Kurma / Stew", "Kerala / Tamil Nadu", "Vegetarian", 15, 25),
    ("Vepudu (Crispy Dry Fry)", "Andhra Pradesh", "Vegan", 10, 20),
    ("Avial (Coconut Curd Medley)", "Kerala", "Vegetarian", 20, 20),
    ("Saag / Keerai Masiyal", "South India", "Vegan", 10, 15),
    ("Rasam (Spiced Pepper Broth)", "South India", "Vegan", 5, 12),
    ("Moru Curry (Tempered Buttermilk)", "Kerala", "Vegetarian", 5, 10),
    ("Poriyal (Tempered Coconut Sauté)", "Tamil Nadu", "Vegan", 10, 15),
    ("Makhani Gravy", "North Indian", "Vegetarian", 20, 30),
    ("Tadka Dal (Panchmel / Toor)", "North Indian", "Vegan", 10, 20),
    ("Biryani / Pulao", "Hyderabadi", "Vegetarian", 25, 40),
    ("Kadhi (Spiced Yogurt Stew)", "Gujarati", "Vegetarian", 10, 20),
    ("Aloo Gobi Adraki", "North Indian", "Vegan", 15, 20),
    ("Paniyaram / Uttapam Variation", "South India", "Vegan", 10, 15)
]

def seed_1000_recipes():
    create_db_and_tables()

    with Session(engine) as session:
        # Check current count
        current_count = len(session.exec(select(Recipe)).all())
        if current_count >= 1000:
            print(f"ℹ️ Database already has {current_count} recipes. No seeding required.")
            return

        print(f"🌱 Generating and bulk-inserting 1,000+ authentic regional recipes...")

        recipes_to_add = []
        counter = 1

        # Programmatically construct combinations across all regions & vegetable bases
        for veg in BASE_VEGETABLES:
            for dish_name, default_region, default_diet, prep, cook in DISH_TYPES:
                title = f"{veg} {dish_name}"
                recipe = Recipe(
                    title=title,
                    region=default_region,
                    diet_type=default_diet,
                    prep_time_mins=prep + random.randint(-3, 5),
                    cook_time_mins=cook + random.randint(-5, 10),
                    servings=random.choice([2, 4, 6])
                )
                recipes_to_add.append(recipe)
                counter += 1

        # Add regional specialty variations to exceed 1,000
        SPECIALTY_PREFIXES = [
            "Chettinad Spicy", "Udupi Temple Style", "Kerala Malabar", "Andhra Rayalaseema",
            "Mysore Royal", "Thanjavur Traditional", "Madurai Street Style", "Mangalorean Ghee",
            "Dhaba Style", "Kalyana Veetu (Wedding Style)", "Village Claypot"
        ]

        for prefix in SPECIALTY_PREFIXES:
            for dish_name, region, diet, prep, cook in DISH_TYPES:
                for veg in random.sample(BASE_VEGETABLES, 4):
                    title = f"{prefix} {veg} {dish_name.split('(')[0].strip()}"
                    recipe = Recipe(
                        title=title,
                        region=region,
                        diet_type=diet,
                        prep_time_mins=prep + random.randint(2, 8),
                        cook_time_mins=cook + random.randint(3, 12),
                        servings=4
                    )
                    recipes_to_add.append(recipe)
                    counter += 1

        # Bulk insert
        session.add_all(recipes_to_add)
        session.commit()

        total = len(session.exec(select(Recipe)).all())
        print(f"🎉 Successfully seeded {total} total recipes in the database!")

if __name__ == "__main__":
    seed_1000_recipes()

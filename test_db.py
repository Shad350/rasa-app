from sqlmodel import Session, select
from app.database import engine, create_db_and_tables
from app.models.recipe import Recipe, Ingredient, RecipeIngredient, Instruction

def setup_and_seed():
    # 1. Create the database tables
    create_db_and_tables()

    # 2. Add Data
    with Session(engine) as session:
        # Create Ingredients
        tamarind = Ingredient(name="Tamarind", regional_name="Puli", category="Souring Agent")
        toor_dal = Ingredient(name="Toor Dal", regional_name="Thuvaram Paruppu", category="Dal")
        
        # Create a Recipe
        sambar = Recipe(
            title="Traditional Arachuvitta Sambar",
            region="Tamil Nadu",
            diet_type="Vegan",
            prep_time_mins=15,
            cook_time_mins=30,
            servings=4
        )
        
        # Add them to the session
        session.add(tamarind)
        session.add(toor_dal)
        session.add(sambar)
        session.commit()
        session.refresh(sambar)
        session.refresh(tamarind)
        session.refresh(toor_dal)

        # Create the Links (Quantities)
        link1 = RecipeIngredient(recipe_id=sambar.id, ingredient_id=toor_dal.id, quantity=0.5, unit="cup")
        link2 = RecipeIngredient(recipe_id=sambar.id, ingredient_id=tamarind.id, quantity=1.0, unit="small lime-sized ball")
        
        # Add Instructions
        step1 = Instruction(
            recipe_id=sambar.id,
            step_number=1,
            traditional_step="Cook the dal until mushy.",
            technical_step="Pressure cook dal with 2 cups water for exactly 10 minutes.",
            sensory_cue="The dal should easily mash between your fingers."
        )

        session.add(link1)
        session.add(link2)
        session.add(step1)
        session.commit()

    # 3. Verify Data
    with Session(engine) as session:
        statement = select(Recipe).where(Recipe.title == "Traditional Arachuvitta Sambar")
        result = session.exec(statement).first()
        print(f"✅ Successfully created recipe: {result.title} ({result.region})")

if __name__ == "__main__":
    setup_and_seed()

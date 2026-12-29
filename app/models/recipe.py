from typing import Optional, List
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

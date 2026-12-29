from fastapi import FastAPI, Depends, HTTPException, Request, Form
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
from fastapi import FastAPI, Depends, HTTPException, Request, Form, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from sqlmodel import Session, select, col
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
    description="Intelligent Assistant for Indian & South Indian Cooking (1,000+ Recipes)",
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

PAGE_SIZE = 12

@app.get("/", response_class=HTMLResponse, tags=["UI"])
def home_page(request: Request, session: Session = Depends(get_session)):
    total_count = len(session.exec(select(Recipe.id)).all())
    initial_recipes = session.exec(select(Recipe).limit(PAGE_SIZE)).all()
    
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "recipes": initial_recipes,
            "total_count": total_count,
            "has_more": total_count > PAGE_SIZE,
            "next_page": 2,
            "query": "",
            "selected_region": "",
            "selected_diet": ""
        }
    )

@app.get("/ui/recipes", response_class=HTMLResponse, tags=["UI"])
def ui_filter_recipes(
    request: Request,
    q: Optional[str] = "",
    region: Optional[str] = "",
    diet: Optional[str] = "",
    page: int = 1,
    session: Session = Depends(get_session)
):
    """Dynamic HTMX endpoint for instant live search and multi-filtering."""
    query = select(Recipe)

    if q and q.strip():
        query = query.where(col(Recipe.title).ilike(f"%{q.strip()}%"))
    if region and region.strip():
        query = query.where(Recipe.region == region.strip())
    if diet and diet.strip():
        query = query.where(Recipe.diet_type == diet.strip())

    offset = (page - 1) * PAGE_SIZE
    paginated_query = query.offset(offset).limit(PAGE_SIZE)
    recipes = session.exec(paginated_query).all()
    
    # Check if there are more items after this page
    more_count = len(session.exec(query.offset(offset + PAGE_SIZE).limit(1)).all())

    return templates.TemplateResponse(
        request=request,
        name="partials/recipe_list.html",
        context={
            "recipes": recipes,
            "has_more": more_count > 0,
            "next_page": page + 1,
            "query": q or "",
            "selected_region": region or "",
            "selected_diet": diet or ""
        }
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

@app.get("/api/recipes", response_model=List[Recipe], tags=["REST API"])
def api_list_recipes(
    skip: int = 0,
    limit: int = 20,
    search: Optional[str] = None,
    region: Optional[str] = None,
    diet: Optional[str] = None,
    session: Session = Depends(get_session)
):
    """Query 1,000+ recipes with pagination and filtering."""
    stmt = select(Recipe)
    if search:
        stmt = stmt.where(col(Recipe.title).ilike(f"%{search}%"))
    if region:
        stmt = stmt.where(Recipe.region == region)
    if diet:
        stmt = stmt.where(Recipe.diet_type == diet)
    return session.exec(stmt.offset(skip).limit(limit)).all()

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

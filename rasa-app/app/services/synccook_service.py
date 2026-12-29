import os
import logging
from typing import List
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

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
    return SyncCookPlan(
        dishes=dishes,
        total_time_mins=35,
        time_saved_mins=25,
        batch_hacks=[
            "🔥 Batch Thalipu (Tempering): Fry mustard seeds, curry leaves, and red chilies in 2 tbsp oil ONCE, then divide half into Sambar and half into Poriyal.",
            "🧅 Unified Prep: Chop all onions, tomatoes, and green chilies at Minute 0 before touching the stove."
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
                dish_tag=dishes[0] if len(dishes) > 0 else "Sambar",
                instruction="Add Toor Dal, turmeric, and 2 cups water into pressure cooker. Put lid on; cook for 3 whistles.",
                is_shared_hack=False
            ),
            TimelineStep(
                timestamp_mins="07:00 - 20:00",
                station="Burner 2 (Pan)",
                dish_tag=dishes[1] if len(dishes) > 1 else "Beans Poriyal",
                instruction="Heat oil in pan. Sauté beans with a splash of water, cover with lid and cook on medium flame until tender.",
                is_shared_hack=False
            ),
            TimelineStep(
                timestamp_mins="20:00 - 25:00",
                station="Burner 3 (Small Tadka Pan)",
                dish_tag="Shared / Batch",
                instruction="BATCH TEMPERING: Heat 2 tbsp ghee/oil. Add mustard seeds, urad dal, hing, and curry leaves. Once crackling, pour HALF into Poriyal and HALF into Sambar/Rasam.",
                is_shared_hack=True
            ),
            TimelineStep(
                timestamp_mins="25:00 - 30:00",
                station="Burner 1",
                dish_tag=dishes[0] if len(dishes) > 0 else "Sambar",
                instruction="Release pressure cooker steam. Mash dal, add tamarind extract and boiled veggies. Simmer for 5 mins.",
                is_shared_hack=False
            ),
            TimelineStep(
                timestamp_mins="30:00 - 35:00",
                station="Final Assembly",
                dish_tag="All Dishes",
                instruction="Garnish Poriyal with grated coconut. Garnish Sambar with chopped cilantro. Turn off all flames.",
                is_shared_hack=False
            )
        ]
    )
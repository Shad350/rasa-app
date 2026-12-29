from pydantic import BaseModel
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

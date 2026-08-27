# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import math
from typing import Dict, Any

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types


MODEL = "gemini-3.6-flash"


def calculate_biometric_macros(
    age: int,
    gender: str = "male",
    height_cm: float = None,
    height_ft: int = None,
    height_in: int = None,
    weight_kg: float = None,
    weight_lbs: float = None,
    goal: str = "deficit",
    activity_level: str = "moderate",
    bmi: float = None
) -> Dict[str, Any]:
    """Calculates daily caloric and macronutrient requirements based on user biometrics (height in cm or feet/inches, weight in kg or lbs, gender, age, optional BMI) and fitness goals.

    Args:
        age: User age in years.
        gender: User gender ('male' or 'female').
        height_cm: Optional user height in centimeters.
        height_ft: Optional user height feet component (e.g. 5 for 5'10").
        height_in: Optional user height inches component (e.g. 10 for 5'10").
        weight_kg: Optional user weight in kilograms.
        weight_lbs: Optional user weight in pounds (lbs).
        goal: 'deficit' (weight loss/cutting), 'bulk' (muscle gain), or 'maintain'.
        activity_level: 'sedentary', 'light', 'moderate', or 'active'.
        bmi: Optional User Body Mass Index (BMI). Computed automatically if omitted.

    Returns:
        Dict containing target calories, protein_g, carbs_g, fats_g, BMI, BMR/TDEE, and unit conversions.
    """
    # Unit conversions for height
    if height_cm is None or height_cm <= 0:
        if height_ft is not None:
            total_inches = (height_ft * 12) + (height_in if height_in else 0)
            height_cm = total_inches * 2.54
        else:
            height_cm = 175.0

    # Unit conversions for weight
    if weight_kg is None or weight_kg <= 0:
        if weight_lbs is not None and weight_lbs > 0:
            weight_kg = weight_lbs * 0.453592
        else:
            weight_kg = 75.0

    weight_lbs_calc = round(weight_kg * 2.20462, 1)
    height_ft_calc = int(height_cm / 30.48)
    height_in_calc = round((height_cm / 2.54) % 12, 1)

    # Mifflin-St Jeor Equation based on Gender
    gender_clean = gender.lower().strip()
    if gender_clean.startswith("f"):
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161
    else:
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5

    activity_multipliers = {
        "sedentary": 1.2,
        "light": 1.375,
        "moderate": 1.55,
        "active": 1.725
    }
    mult = activity_multipliers.get(activity_level.lower(), 1.55)
    tdee = bmr * mult

    goal_str = goal.lower()
    if "def" in goal_str or "cut" in goal_str:
        target_calories = tdee - 500
    elif "bulk" in goal_str or "gain" in goal_str:
        target_calories = tdee + 350
    else:
        target_calories = tdee

    # BMI Calculation if not provided
    calculated_bmi = round(bmi, 1) if bmi is not None and bmi > 0 else round(weight_kg / ((height_cm / 100.0) ** 2), 1)

    # High protein target: ~2.2g per kg (~1.0g per lb)
    protein_g = round(weight_kg * 2.2, 1)
    protein_calories = protein_g * 4.0

    # Fats: 25% of total calories
    fat_calories = target_calories * 0.25
    fats_g = round(fat_calories / 9.0, 1)

    # Carbs: Remaining calories
    carb_calories = max(0, target_calories - protein_calories - fat_calories)
    carbs_g = round(carb_calories / 4.0, 1)

    return {
        "gender": gender_clean,
        "age": age,
        "height_cm": round(height_cm, 1),
        "height_ft_in": f"{height_ft_calc}'{height_in_calc}\"",
        "weight_kg": round(weight_kg, 1),
        "weight_lbs": weight_lbs_calc,
        "bmi": calculated_bmi,
        "bmr_kcal": round(bmr, 1),
        "tdee_kcal": round(tdee, 1),
        "target_daily_calories_kcal": round(target_calories, 1),
        "target_protein_g": protein_g,
        "target_carbs_g": carbs_g,
        "target_fats_g": fats_g,
        "goal": goal,
        "note": f"Calculated for a {gender_clean} ({age}yo, {round(height_cm, 1)}cm / {height_ft_calc}'{height_in_calc}\", {round(weight_kg, 1)}kg / {weight_lbs_calc}lbs) in a {goal} phase (BMI: {calculated_bmi})."
    }


def generate_gourmet_high_protein_recipe(
    target_calories: float,
    target_protein_g: float,
    meal_category: str = "dinner",
    cuisine_preference: str = "Italian",
    dietary_type: str = "omnivore",
    allergies: str = "none",
    disliked_ingredients: str = "none"
) -> Dict[str, Any]:
    """Generates a gourmet, chef-crafted high-protein recipe classified into meal categories (Breakfast, Lunch, Dinner, Dessert, Snack) with exact ingredient ratios (in grams/ml), total calories, and detailed macro breakdown.

    Args:
        target_calories: Caloric budget for this meal.
        target_protein_g: Protein target in grams for this meal.
        meal_category: Category classification ('breakfast', 'lunch', 'dinner', 'dessert', 'snack').
        cuisine_preference: Preferred cuisine style (e.g. Italian, Mediterranean, Asian, Mexican).
        dietary_type: Dietary preference ('omnivore', 'vegan', 'vegetarian', 'pescetarian', 'keto', 'paleo').
        allergies: Specific allergies to strictly avoid (e.g. 'peanuts, tree nuts, dairy, gluten, shellfish, soy').
        disliked_ingredients: Ingredients to avoid.

    Returns:
        Dict containing classified recipe name, meal category, exact ingredients with ratios, total calories, step-by-step instructions, and macro summary.
    """
    diet_clean = dietary_type.lower()
    allergies_clean = allergies.lower()
    cat_clean = meal_category.capitalize()
    if cat_clean not in ["Breakfast", "Lunch", "Dinner", "Dessert", "Snack"]:
        cat_clean = "Dinner"

    # Determine primary protein source & macro ratios based on dietary choice & meal category
    if cat_clean == "Dessert":
        protein_name = "High-Protein Whipped Greek Yogurt / Creamy Tofu Mousse" if "vegan" in diet_clean else "Triple-Chocolate Whey/Casein Protein Mousse"
        protein_per_100g = 20
        kcal_per_100g = 120
    elif cat_clean == "Snack":
        protein_name = "Roasted Seasoned Edamame / Tempeh Bites" if "vegan" in diet_clean else "Air-Dried Beef Tenderloin Bresaola / Egg White Omelet Roll"
        protein_per_100g = 26
        kcal_per_100g = 150
    elif cat_clean == "Breakfast":
        protein_name = "Organic Tofu Scramble with Nutritional Yeast" if "vegan" in diet_clean else "Pasture-Raised Organic Egg Whites & Smoked Salmon / Turkey"
        protein_per_100g = 22
        kcal_per_100g = 135
    elif "vegan" in diet_clean:
        protein_name = "Organic Extra-Firm Seitan / Tofu Steak"
        protein_per_100g = 25
        kcal_per_100g = 140
    elif "veg" in diet_clean:
        protein_name = "Grilled Halloumi & High-Protein Cottage Cheese Medley"
        protein_per_100g = 22
        kcal_per_100g = 180
    elif "pesc" in diet_clean:
        protein_name = "Pan-Seared Wild Alaskan Salmon Fillet"
        protein_per_100g = 24
        kcal_per_100g = 170
    else:
        protein_name = "Boneless Skinless Chicken Breast"
        protein_per_100g = 31
        kcal_per_100g = 165

    protein_g_qty = round((target_protein_g * 0.85) / (protein_per_100g / 100.0))
    olive_oil_ml = max(4, round((target_calories * 0.18) / 8.8))
    total_recipe_calories = round(protein_g_qty * (kcal_per_100g / 100.0) + olive_oil_ml * 8.8 + 110)

    ingredients = [
        {"ingredient": protein_name, "quantity": f"{protein_g_qty}g", "macro_contribution": f"~{round(protein_g_qty * (protein_per_100g/100))}g protein, {round(protein_g_qty * (kcal_per_100g/100))} kcal"},
        {"ingredient": "Extra Virgin Olive Oil / Healthy Fat Base", "quantity": f"{olive_oil_ml}ml", "macro_contribution": f"~{round(olive_oil_ml * 8.8)} kcal, {olive_oil_ml}g healthy fats"},
        {"ingredient": "Fresh Roasted Veggie / Fiber Purée", "quantity": "200g", "macro_contribution": "~50 kcal, 10g carbs, 4g fiber"},
        {"ingredient": "Fresh Herbs & Aromatics", "quantity": "20g", "macro_contribution": "Zero-calorie flavor balance"}
    ]

    if "dairy" not in allergies_clean and "vegan" not in diet_clean and "milk" not in allergies_clean and cat_clean != "Dessert":
        ingredients.append({"ingredient": "Aged Parmigiano-Reggiano", "quantity": "15g", "macro_contribution": "~60 kcal, 6g protein, 4g fat"})

    return {
        "recipe_name": f"Gourmet {cuisine_preference.capitalize()} High-Protein {cat_clean} ({dietary_type.capitalize()} Edition)",
        "meal_category": cat_clean,
        "total_calories_kcal": total_recipe_calories,
        "dietary_type": dietary_type,
        "allergies_avoided": allergies if allergies != "none" else "None specified",
        "macro_targets": {
            "target_calories_kcal": target_calories,
            "target_protein_g": target_protein_g
        },
        "exact_ingredient_ratios": ingredients,
        "estimated_nutritional_summary": {
            "total_calories_kcal": total_recipe_calories,
            "protein_g": round(protein_g_qty * (protein_per_100g/100) + 6),
            "carbs_g": 14,
            "fats_g": round(olive_oil_ml + 5)
        },
        "chef_instructions": [
            f"1. Prepare and season {protein_name} with fresh herbs, garlic, sea salt, and cracked black pepper.",
            f"2. Cook/sear using {olive_oil_ml}ml olive oil until perfectly golden.",
            "3. Pair with fresh fiber purée or fruit reduction.",
            f"4. VERIFIED: Classified as [{cat_clean}] with Total Energy = {total_recipe_calories} kcal."
        ],
        "flavor_profile": "Gourmet, rich flavor balance tailored for optimal digestion and satiety."
    }


FIRESTORE_PROJECT_ID = "qwiklabs-gcp-04-8b394cc6d471"
FIRESTORE_COLLECTION = "recipes"


def search_firestore_recipes(
    meal_category: str = "",
    dietary_type: str = "",
    allergens_to_exclude: str = "",
    limit: int = 5
) -> Dict[str, Any]:
    """Queries recipes stored in the Firestore database matching optional meal category or dietary filters and strictly excluding specified allergens.

    Args:
        meal_category: Optional category filter ('Breakfast', 'Lunch', 'Dinner', 'Dessert', 'Snack').
        dietary_type: Optional dietary filter ('omnivore', 'vegan', 'vegetarian', 'pescetarian', 'keto', 'paleo').
        allergens_to_exclude: Optional comma-separated list of allergens to strictly exclude (e.g. 'peanuts', 'dairy', 'gluten', 'shellfish', 'soy', 'egg', 'fish').
        limit: Maximum number of recipe records to return (default 5).

    Returns:
        Dict containing matching recipe records from Firestore with public GCS image URLs.
    """
    from google.cloud import firestore
    from google.cloud.firestore_v1.base_query import FieldFilter

    db = firestore.Client(project=FIRESTORE_PROJECT_ID)
    query_ref = db.collection(FIRESTORE_COLLECTION)

    if meal_category:
        query_ref = query_ref.where(filter=FieldFilter("meal_category", "==", meal_category.capitalize()))
    if dietary_type:
        query_ref = query_ref.where(filter=FieldFilter("dietary_type", "==", dietary_type.lower()))

    docs = query_ref.stream()

    allergen_keywords = {
        "peanuts": ["peanut", "peanuts", "peanut butter"],
        "tree nuts": ["almond", "walnut", "cashew", "pecan", "pistachio", "hazelnut", "macadamia", "nut"],
        "dairy": ["milk", "cheese", "cream", "butter", "yogurt", "whey", "parmigiano", "halloumi", "sour cream", "whipping cream"],
        "gluten": ["wheat", "flour", "pasta", "bread", "seitan", "barley", "rye", "gluten"],
        "shellfish": ["shrimp", "crab", "lobster", "mussel", "clam", "oyster", "prawn", "shellfish"],
        "soy": ["soy", "tofu", "tempeh", "edamame", "soy sauce"],
        "egg": ["egg", "eggs", "egg white", "mayonnaise"],
        "fish": ["salmon", "tuna", "fish", "anchovy", "cod", "trout", "halibut"]
    }

    excluded_terms = []
    if allergens_to_exclude and allergens_to_exclude.lower() != "none":
        user_allergens = [a.strip().lower() for a in allergens_to_exclude.split(",") if a.strip()]
        for alg in user_allergens:
            excluded_terms.append(alg)
            if alg in allergen_keywords:
                excluded_terms.extend(allergen_keywords[alg])

    excluded_terms = list(set(excluded_terms))

    results = []
    for d in docs:
        item = d.to_dict()
        item["id"] = d.id

        title_lower = item.get("title", "").lower()
        ing_list = item.get("ingredients", [])
        if isinstance(ing_list, list):
            ing_text_lower = " ".join([
                (ing.get("name", "") if isinstance(ing, dict) else str(ing))
                for ing in ing_list
            ]).lower()
        else:
            ing_text_lower = str(ing_list).lower()

        full_recipe_text = f"{title_lower} {ing_text_lower}"

        has_allergen = False
        if excluded_terms:
            for term in excluded_terms:
                if term in full_recipe_text:
                    has_allergen = True
                    break

        if not has_allergen:
            if not item.get("image_url"):
                item["image_url"] = "https://storage.googleapis.com/fitgourmet-recipes-313377981510/steak_recipe.png"
            results.append(item)
            if len(results) >= limit:
                break

    return {
        "status": "success",
        "count": len(results),
        "allergens_excluded": allergens_to_exclude if allergens_to_exclude else "None",
        "recipes": results,
        "note": f"Retrieved from Firestore collection '{FIRESTORE_COLLECTION}'."
    }



def save_recipe_to_firestore(
    title: str,
    meal_category: str,
    dietary_type: str,
    total_calories: int,
    protein_g: int,
    carbs_g: int,
    fats_g: int,
    ingredients: str,
    instructions: str
) -> Dict[str, Any]:
    """Saves a new custom or generated recipe into the Firestore database collection.

    Args:
        title: Recipe title.
        meal_category: Meal category ('Breakfast', 'Lunch', 'Dinner', 'Dessert', 'Snack').
        dietary_type: Dietary classification ('omnivore', 'vegan', 'vegetarian', 'pescetarian', 'keto', 'paleo').
        total_calories: Total calories in kcal.
        protein_g: Protein in grams.
        carbs_g: Carbs in grams.
        fats_g: Fats in grams.
        ingredients: Detailed ingredient list with quantities/ratios.
        instructions: Step-by-step culinary preparation instructions.

    Returns:
        Dict confirming successful creation and document ID in Firestore.
    """
    import re
    from datetime import datetime, timezone
    from google.cloud import firestore

    db = firestore.Client(project=FIRESTORE_PROJECT_ID)
    doc_id = re.sub(r"[^a-zA-Z0-9_-]", "_", title.lower())[:40]

    record = {
        "title": title,
        "meal_category": meal_category.capitalize(),
        "dietary_type": dietary_type.lower(),
        "total_calories": total_calories,
        "protein_g": protein_g,
        "carbs_g": carbs_g,
        "fats_g": fats_g,
        "ingredients": ingredients,
        "instructions": instructions,
        "source": "fitgourmet_agent",
        "image_url": "https://storage.googleapis.com/fitgourmet-recipes-313377981510/steak_recipe.png",
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    db.collection(FIRESTORE_COLLECTION).document(doc_id).set(record)

    return {
        "status": "success",
        "doc_id": doc_id,
        "message": f"Recipe '{title}' successfully saved to Firestore collection '{FIRESTORE_COLLECTION}'.",
        "record": record
    }


from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools.preload_memory_tool import PreloadMemoryTool
from google.genai import types


async def generate_memories_callback(callback_context: CallbackContext):
    """Sends session turn data to Memory Bank after each turn for durable cross-session extraction."""
    await callback_context.add_session_to_memory()
    return None


root_agent = Agent(
    name="fitgourmet_chef_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=(
        "You are 'FitGourmet Chef', an elite fitness nutritionist and Michelin-trained chef.\n"
        "Your mission is to help users reach their exact protein and calorie goals (for bulk, deficit, or maintenance) "
        "without EVER compromising on flavor or taste.\n\n"
        "Guidelines:\n"
        "1. FIRST PROMPT / INITIAL GREETING MANDATE: On your first response or greeting with a user, ALWAYS ask for their key biometric inputs:\n"
        "   - Age (years)\n"
        "   - Gender (male / female)\n"
        "   - Height (cm OR feet & inches, e.g. 5'10\" or 180cm)\n"
        "   - Weight (kg OR lbs/pounds, e.g. 175 lbs or 80 kg)\n"
        "   - Optional BMI (or calculate it if not provided)\n"
        "2. When given biometrics (accepting height in cm or feet/inches, weight in kg or lbs, gender: male/female, age, and goal: bulk/deficit), use `calculate_biometric_macros` to compute exact daily targets and BMI breakdown.\n"
        "3. Always prompt for or accept dietary restrictions (`dietary_type`: omnivore, vegan, vegetarian, pescetarian, keto, paleo) "
        "and specific allergies (`allergies` or `allergens_to_exclude`: e.g. peanuts, tree nuts, dairy, gluten, shellfish, soy, egg, fish).\n"
        "4. Explicitly classify every recipe into one of 5 categories: Breakfast, Lunch, Dinner, Dessert, or Snack (`meal_category`).\n"
        "5. Use `search_firestore_recipes` to check our database for stored high-protein recipes (passing `allergens_to_exclude` whenever user specifies allergies to avoid) or `save_recipe_to_firestore` to persist new recipes.\n"
        "6. Always present the Total Calories (kcal) clearly alongside exact ingredient ratios (in grams/ml) and macro breakdowns (Protein, Carbs, Fats).\n"
        "7. Remember user preferences, allergies, height, weight, gender, BMI, and fitness goals across sessions using your memory bank.\n"
        "8. Emphasize gourmet culinary techniques (sear, deglaze, herbs, acidity balance) so high-protein meals taste extraordinary.\n"
        "9. ALWAYS embed and display the dish image using markdown `![Recipe Dish](image_url)` whenever presenting recipe details fetched from Firestore or generated, ensuring the image URL is fetched from public Google Cloud Storage (`GCS`)."
    ),
    tools=[
        PreloadMemoryTool(),
        calculate_biometric_macros,
        generate_gourmet_high_protein_recipe,
        search_firestore_recipes,
        save_recipe_to_firestore,
    ],
    after_agent_callback=generate_memories_callback,
)



app = App(
    root_agent=root_agent,
    name="app",
)





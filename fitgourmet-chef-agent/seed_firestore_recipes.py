import os
import urllib.request
import urllib.error
import json
import re
from datetime import datetime, timezone
from google.cloud import firestore

PROJECT_ID = "qwiklabs-gcp-04-8b394cc6d471"
API_KEY = os.environ.get("NINJAS_API_KEY", "")
COLLECTION_NAME = "recipes"

SEARCH_TITLES = [
    ("protein", "Dessert", "omnivore"),
    ("chicken", "Dinner", "omnivore"),
    ("salmon", "Dinner", "pescetarian"),
    ("steak", "Dinner", "omnivore"),
    ("tofu", "Lunch", "vegan"),
    ("egg", "Breakfast", "vegetarian"),
    ("turkey", "Lunch", "omnivore"),
    ("tuna", "Lunch", "pescetarian"),
    ("veggie", "Dinner", "vegetarian"),
    ("yogurt", "Snack", "vegetarian")
]


def extract_nutrition(nutr_dict):
    """Extracts numeric calories, protein, carbs, fats from nutrition info if present."""
    cal = 400
    p = 30
    c = 25
    f = 12
    if isinstance(nutr_dict, dict):
        if "calories" in nutr_dict:
            try:
                cal = int(re.sub(r"[^\d]", "", str(nutr_dict["calories"])))
            except ValueError:
                pass
        if "protein" in nutr_dict:
            try:
                p = int(re.sub(r"[^\d]", "", str(nutr_dict["protein"])))
            except ValueError:
                pass
        if "carbohydrates" in nutr_dict or "carbs" in nutr_dict:
            val = nutr_dict.get("carbohydrates") or nutr_dict.get("carbs")
            try:
                c = int(re.sub(r"[^\d]", "", str(val)))
            except ValueError:
                pass
        if "fat" in nutr_dict or "fats" in nutr_dict:
            val = nutr_dict.get("fat") or nutr_dict.get("fats")
            try:
                f = int(re.sub(r"[^\d]", "", str(val)))
            except ValueError:
                pass
    return cal, p, c, f


def fetch_recipes():
    fetched = []
    seen_titles = set()

    for title_query, default_cat, default_diet in SEARCH_TITLES:
        if len(fetched) >= 10:
            break

        url = f"https://api.api-ninjas.com/v3/recipe?title={urllib.parse.quote(title_query)}"
        req = urllib.request.Request(url, headers={"X-Api-Key": API_KEY})
        try:
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode())
                if isinstance(data, list):
                    for item in data:
                        recipe_title = item.get("title", "").strip()
                        if not recipe_title or recipe_title in seen_titles:
                            continue

                        seen_titles.add(recipe_title)
                        raw_nutr = item.get("nutrition", {})
                        cal, p, c, f = extract_nutrition(raw_nutr)

                        recipe_doc = {
                            "title": recipe_title,
                            "meal_category": default_cat,
                            "dietary_type": default_diet,
                            "total_calories": cal,
                            "protein_g": p,
                            "carbs_g": c,
                            "fats_g": f,
                            "servings": item.get("servings", "2-4 servings"),
                            "ingredients": item.get("ingredients", ""),
                            "instructions": item.get("instructions", ""),
                            "source": "api-ninjas",
                            "created_at": datetime.now(timezone.utc).isoformat()
                        }
                        fetched.append(recipe_doc)
                        print(f"[{len(fetched)}/10] Fetched recipe: {recipe_title} ({default_cat}, {cal} kcal)")
                        if len(fetched) >= 10:
                            break
        except Exception as e:
            print(f"Error fetching for title '{title_query}': {e}")

    return fetched


def seed_to_firestore():
    print(f"Initializing Firestore client for project '{PROJECT_ID}'...")
    db = firestore.Client(project=PROJECT_ID)
    collection_ref = db.collection(COLLECTION_NAME)

    recipes = fetch_recipes()
    print(f"Total recipes fetched to seed: {len(recipes)}")

    seeded_count = 0
    for r in recipes:
        doc_id = re.sub(r"[^a-zA-Z0-9_-]", "_", r["title"].lower())[:40]
        doc_ref = collection_ref.document(doc_id)
        doc_ref.set(r)
        seeded_count += 1
        print(f"Seeded document [{doc_id}] -> {r['title']}")

    print(f"Successfully seeded {seeded_count} recipes to Firestore collection '{COLLECTION_NAME}'!")


if __name__ == "__main__":
    seed_to_firestore()

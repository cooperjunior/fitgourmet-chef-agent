# FitGourmet Chef Agent - Skills & Capabilities Specification

## Overview
The **FitGourmet Chef Agent** is a high-performance fitness nutrition assistant and gourmet culinary AI. It calculates exact caloric and macronutrient targets based on biometric input and generates chef-crafted recipes with exact ingredient ratios.

---

## 🍴 Recipe Meal Classification
Every generated recipe is explicitly classified into one of **5 Meal Categories**:

1. **Breakfast**: High-protein morning fuel (e.g. Pasture-Raised Egg White & Smoked Salmon Frittata, Tofu Scramble with Roasted Aromatics).
2. **Lunch**: Sustained midday energy bowls (e.g. Pan-Seared Salmon with Lemon Herb Risotto, Grilled Chicken Cobb).
3. **Dinner**: Gourmet evening dining (e.g. Tuscan Garlic Herb Steak, Seitan Steak Medley with Cauliflower Purée).
4. **Dessert**: Guilt-free, high-protein sweets (e.g. Triple-Chocolate Protein Mousse, Creamy Berry Greek Yogurt Parfait).
5. **Snack**: Quick macro-boosting bites (e.g. Roasted Spiced Edamame, Air-Dried Bresaola Roll-Ups).

---

## 🔥 Total Calories & Macro Calculation Rules

### 1. Daily Biometric Targets (`calculate_biometric_macros`)
Uses the **Mifflin-St Jeor Equation** to calculate:
- **BMR (Basal Metabolic Rate)**:
  - Male: \(10 \times \text{weight\_kg} + 6.25 \times \text{height\_cm} - 5 \times \text{age} + 5\)
  - Female: \(10 \times \text{weight\_kg} + 6.25 \times \text{height\_cm} - 5 \times \text{age} - 161\)
- **TDEE (Total Daily Energy Expenditure)**: \(\text{BMR} \times \text{Activity Multiplier}\) (Sedentary 1.2, Light 1.375, Moderate 1.55, Active 1.725)
- **Goal Offsets**:
  - **Cutting Deficit**: \(\text{TDEE} - 500\text{ kcal}\)
  - **Lean Bulk Surplus**: \(\text{TDEE} + 350\text{ kcal}\)
  - **Maintenance**: \(\text{TDEE}\)

### 2. Recipe Caloric Breakdown (`generate_gourmet_high_protein_recipe`)
- **Total Calories**: Explicitly computed and returned for every recipe as `total_calories_kcal`.
- **Exact Ingredient Ratios**: Ingredients specified in grams (`g`) or milliliters (`ml`).
- **Safety Enforcement**: Strictly excludes forbidden allergens (`peanuts`, `dairy`, `gluten`, `shellfish`, `soy`, etc.) and respects `dietary_type` (`omnivore`, `vegan`, `vegetarian`, `pescetarian`, `keto`, `paleo`).

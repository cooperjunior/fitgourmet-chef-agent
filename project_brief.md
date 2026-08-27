# My agent: Gourmet Protein Chef ("FitGourmet Agent")
One-liner: A conversational fitness chef agent that calculates total calories and generates delicious, gourmet high-protein recipes classified into Breakfast, Lunch, Dinner, Dessert, and Snack categories tailored to users' physical stats, target phase (bulk vs. deficit), dietary restrictions, and taste preferences without compromising flavor.

Meal Classifications:
- 🍳 **Breakfast**: Morning protein boost
- 🥗 **Lunch**: Midday high-protein energy
- 🥩 **Dinner**: Gourmet evening meals
- 🍨 **Dessert**: Guilt-free, high-protein sweet treats
- 🥨 **Snack**: On-the-go macro bites

Tool coverage:
- Memory: Remembers user profile (height, weight, age, gender, bulk/deficit goals, dietary restrictions, allergies, favorite cuisines, macro history).
- Tools: Calculates TDEE/BMR & total daily protein/calorie targets, searches/composes gourmet recipes with total calories and exact ingredient ratios in grams/ml.
- Catalog/UI: Recipe cards (ingredients, total calories, macros, step-by-step cooking steps) and daily macro progress tables (A2UI).
- Image gen: Generates mouth-watering, realistic photo previews of generated gourmet meals.
- Sandbox: Exact calculation of daily caloric needs (Mifflin-St Jeor) and macronutrient ratios (protein/carbs/fats).

Core rails: memory, tools, eval, deploy, frontend
Stretch menu: A2UI (recipe & macro cards), Image Gen (gourmet dish previews), Sandbox (precise TDEE & macro math)
First eval question: "Calculate daily macros for a 28-year-old male, 180cm, 80kg in a 500-calorie deficit, and suggest a 50g protein Italian dinner under 650 total calories with rich flavors."

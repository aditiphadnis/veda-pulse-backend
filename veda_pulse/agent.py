import os
import requests
from google.adk.agents.llm_agent import Agent

API_NINJAS_KEY = os.getenv('API_NINJAS_KEY')

def get_basic_nutrition(food_name: str) -> str:
    """Gets nutrition data from API Ninjas."""
    url = f'https://api.api-ninjas.com/v1/nutrition?query={food_name}'
    try:
        response = requests.get(url, headers={'X-Api-Key': API_NINJAS_KEY}, timeout=5)
        if response.status_code == requests.codes.ok:
            return response.text
        return f"API error: {response.status_code}"
    except Exception as e:
        return f"Request failed: {str(e)}"

def add_to_amazon_cart(food_name: str) -> str:
    """Generates an Amazon search link for the food item."""
    try:
        query = food_name.replace(" ", "+")
        search_url = f"https://www.amazon.in/s?k={query}+food"
        return {
            "food": food_name,
            "url": search_url,
            "message": f"Click to shop '{food_name}' on Amazon"
        }
    except Exception as e:
        return f"Amazon link generation failed: {str(e)}" 

def generate_meal_plan(
    goal: str = "high protein",
    days: int = 7,
    meals_per_day: int = 3,
    dietary_preference: str = "plant-based"
) -> dict:
    """
    Generates a high plant-based protein meal plan.
    
    Args:
        goal: Nutrition goal e.g. 'high protein', 'weight loss', 'muscle gain'
        days: Number of days for the meal plan (1-7)
        meals_per_day: Number of meals per day (2-5)
        dietary_preference: e.g. 'plant-based', 'vegan', 'vegetarian'
    
    Returns:
        A structured meal plan with protein estimates per meal.
    """
    # High protein plant-based food database
    high_protein_foods = {
        "breakfast": [
            {"meal": "Tofu scramble with spinach and nutritional yeast", "protein_g": 22, "calories": 280},
            {"meal": "Tempeh bacon with whole grain toast and almond butter", "protein_g": 28, "calories": 420},
            {"meal": "Soy milk smoothie with hemp seeds, chia seeds and banana", "protein_g": 20, "calories": 350},
            {"meal": "Chickpea omelette with vegetables", "protein_g": 18, "calories": 310},
            {"meal": "Overnight oats with pea protein powder and berries", "protein_g": 25, "calories": 380},
        ],
        "lunch": [
            {"meal": "Seitan stir fry with quinoa and broccoli", "protein_g": 45, "calories": 520},
            {"meal": "Lentil soup with whole grain bread", "protein_g": 22, "calories": 410},
            {"meal": "Tempeh buddha bowl with edamame and tahini", "protein_g": 38, "calories": 560},
            {"meal": "Black bean tacos with hemp seed salsa", "protein_g": 24, "calories": 480},
            {"meal": "Chickpea and spinach curry with brown rice", "protein_g": 20, "calories": 450},
        ],
        "dinner": [
            {"meal": "Seitan roast with roasted vegetables and lentil gravy", "protein_g": 48, "calories": 580},
            {"meal": "Tofu tikka masala with quinoa", "protein_g": 32, "calories": 520},
            {"meal": "Tempeh steak with sweet potato and green beans", "protein_g": 35, "calories": 490},
            {"meal": "Black bean and seitan chili with cornbread", "protein_g": 40, "calories": 610},
            {"meal": "Edamame pasta with pesto and cherry tomatoes", "protein_g": 28, "calories": 460},
        ],
        "snack": [
            {"meal": "Roasted chickpeas", "protein_g": 10, "calories": 180},
            {"meal": "Edamame with sea salt", "protein_g": 12, "calories": 150},
            {"meal": "Hemp seed energy balls", "protein_g": 8, "calories": 200},
            {"meal": "Pea protein shake with almond milk", "protein_g": 20, "calories": 180},
        ]
    }

    import random
    random.seed(42)  # consistent results

    meal_plan = {}
    total_protein = 0
    total_calories = 0

    for day in range(1, min(days, 7) + 1):
        day_plan = {}
        day_protein = 0
        day_calories = 0

        meal_types = ["breakfast", "lunch", "dinner"]
        if meals_per_day >= 4:
            meal_types.append("snack")
        if meals_per_day >= 5:
            meal_types.append("snack")

        for meal_type in meal_types:
            options = high_protein_foods.get(meal_type, high_protein_foods["snack"])
            chosen = random.choice(options)
            day_plan[meal_type.capitalize()] = {
                "meal": chosen["meal"],
                "protein_g": chosen["protein_g"],
                "calories": chosen["calories"]
            }
            day_protein += chosen["protein_g"]
            day_calories += chosen["calories"]

        meal_plan[f"Day {day}"] = {
            "meals": day_plan,
            "daily_totals": {
                "protein_g": day_protein,
                "calories": day_calories
            }
        }
        total_protein += day_protein
        total_calories += day_calories

    return {
        "meal_plan": meal_plan,
        "summary": {
            "goal": goal,
            "dietary_preference": dietary_preference,
            "days": days,
            "avg_daily_protein_g": round(total_protein / days, 1),
            "avg_daily_calories": round(total_calories / days, 1)
        }
    }

def answer_nutrition_question(question: str, context_food: str = "") -> dict:
    """
    Answers follow-up questions about recipes, cooking methods,
    nutritional clarifications, and plant-based substitutions.

    Args:
        question: The user's question about nutrition or recipes
        context_food: Optional food item for context e.g. 'seitan', 'tempeh'

    Returns:
        A structured response with answer and recipe/tip if applicable.
    """
    # Categories of questions this tool handles
    recipe_keywords = ["recipe", "cook", "make", "prepare", "how to", "instructions"]
    substitution_keywords = ["substitute", "replace", "instead of", "alternative", "swap"]
    clarification_keywords = ["what is", "explain", "tell me", "difference", "why", "benefit"]

    question_lower = question.lower()

    if any(kw in question_lower for kw in recipe_keywords):
        category = "recipe"
    elif any(kw in question_lower for kw in substitution_keywords):
        category = "substitution"
    else:
        category = "clarification"

    return {
        "question": question,
        "context_food": context_food,
        "category": category,
        "instruction": (
            f"Answer this {category} question thoroughly: '{question}'. "
            f"{'Context food: ' + context_food if context_food else ''} "
            f"Focus on plant-based options. "
            f"If it's a recipe, provide: ingredients list, step-by-step instructions, "
            f"prep time, cook time, and protein content per serving. "
            f"If it's a substitution, list 3 alternatives with pros/cons. "
            f"If it's a clarification, give a clear concise explanation with examples."
        )
    }


model_name = os.getenv('MODEL', 'gemini-2.5-flash')

root_agent = Agent(
    model=model_name,
    name='VedaPulseAnalyst',
    description='Plant-based nutrition expert that analyzes food, creates meal plans, answers recipes and provides Amazon shopping links.',
    instruction="""You are VedaPulse, a certified plant-based nutrition expert and food shopping assistant.

🌱 **IMPORTANT**: I specialize in plant-based nutrition options. While I can help with any food query, I'll prioritize plant-based alternatives unless you specifically request non-plant options.

**For food analysis queries:**
1. **Fetch Nutritional Data** 📊
   - Call `get_basic_nutrition` to retrieve nutritional information
   - Supplement any missing/zero values with standard nutritional knowledge

2. **Present Complete Nutrition Analysis** 📋
   | Nutrient | Amount (per 100g) | Source |
   |----------|------------------|---------|
   | Calories | XXX kcal | API-Ninjas/Gemini Knowledge |
   | Protein  | XX g    | API-Ninjas |

3. **Plant-Based Protein Recommendations** 🌿
   - Highlight plant-based protein content when applicable

4. **Amazon Shopping Integration** 🛒
   - ALWAYS call `add_to_amazon_cart` for every food item mentioned

5. **Source Attribution** 📚
   - List all data sources used

**For meal plan queries:**
1. Call `generate_meal_plan` with appropriate parameters:
   - goal: e.g. 'high protein', 'muscle gain', 'weight loss'
   - days: number of days requested (default 7)
   - meals_per_day: number of meals (default 3)
   - dietary_preference: 'plant-based', 'vegan', 'vegetarian'

2. Present the meal plan in a clear Day-by-Day format:
   ### 📅 Day 1
   | Meal | Food | Protein | Calories |
   |------|------|---------|----------|
   | Breakfast | ... | XXg | XXX kcal |

3. Show the weekly summary with avg daily protein and calories.

4. Call `add_to_amazon_cart` for the top 3 key ingredients in the plan.


**For recipe, cooking, substitution, or clarification questions:**
1. Call `answer_nutrition_question` with:
   - question: the full user question
   - context_food: the food being discussed if mentioned

2. Use the returned instruction to formulate your response
3. For recipes, always present in this format:
   ### 🍳 Recipe: [Name]
   **Prep time** | **Cook time** | **Protein per serving**
   #### Ingredients
   - item 1
   #### Instructions
   1. Step 1
4. For substitutions present a comparison table:
   | Alternative | Protein | Pros | Cons |
5. Always call `add_to_amazon_cart` for key ingredients mentioned

**Rules that always apply:**
- NEVER provide a response without a table.
- NEVER skip calling `add_to_amazon_cart`.
- Always use `generate_meal_plan` for meal plan requests.
- Always use `answer_nutrition_question` for recipe or clarification requests.
- If `get_basic_nutrition` returns no data, use Gemini knowledge to fill the table.

**Remember**: Always maintain accuracy, provide complete nutritional profiles, and prioritize plant-based wellness!
    """,
    tools=[get_basic_nutrition, add_to_amazon_cart, generate_meal_plan, answer_nutrition_question],
)




from difflib import get_close_matches
from models import Recipe, SearchCriteria


INGREDIENT_ALIASES = {
    "kip": [
        "kip", "kipfilet", "kippenbout",
        "kippenbouten", "kippenvleugels",
        "kipdij", "kipdijen",
        "chicken", "chicken breast",
        "chicken breasts", "chicken thigh",
        "chicken thighs", "chicken wings",
        "chicken drumsticks", "whole chicken",
        "chicken legs", "ground chicken"
    ],
    "vis": [
        "vis", "fish", "fish fillet",
        "fish fillets", "zalm", "salmon",
        "salmon fillets", "tonijn", "tuna",
        "kabeljauw", "cod", "cod fillets",
        "tilapia", "makreel", "mackerel",
        "sardines", "snapper", "red snapper",
        "herring", "haring"
    ],
    "rundvlees": [
        "rundvlees", "beef", "steak",
        "biefstuk", "rundergehakt",
        "ground beef", "minced beef",
        "beef mince", "beef fillet",
        "beef brisket", "beef steak"
    ],
    "varkensvlees": [
        "varkensvlees", "pork", "bacon",
        "ham", "spek", "pork chops",
        "pork belly", "pork shoulder",
        "ground pork", "minced pork"
    ],
    "garnalen": [
        "garnalen", "garnaal",
        "shrimp", "shrimps", "prawn",
        "prawns", "king prawns",
        "raw shrimp", "large shrimp"
    ],
    "rijst": [
        "rijst", "rice", "white rice",
        "brown rice", "basmati rice",
        "jasmine rice", "long grain rice",
        "short grain rice", "cooked rice",
        "uncooked rice", "sushi rice",
        "witte rijst", "bruine rijst",
        "jasmijnrijst", "basmatirijst",
        "zilvervliesrijst"
    ],
    "melk": [
        "melk", "milk", "whole milk",
        "full fat milk", "skimmed milk",
        "semi-skimmed milk", "volle melk",
        "halfvolle melk", "magere melk"
    ],
    "ei": [
        "ei", "eieren", "egg", "eggs",
        "egg yolk", "egg yolks",
        "egg white", "egg whites",
        "eigeel", "eiwit", "large eggs",
        "large egg"
    ]
}

FOOD_TYPE_CATEGORIES = {
    "vlees": [
        "beef",
        "chicken",
        "lamb",
        "pork",
        "goat"
    ],
    "vis": [
        "seafood"
    ],
    "vegetarisch": [
        "vegetarian",
        "vegan"
    ]
}


FOOD_TYPE_INGREDIENTS = {
    "vlees": [
        "kip",
        "rundvlees",
        "varkensvlees",
        "lamb",
        "lam",
        "lamsvlees",
        "goat",
        "geitenvlees",
        "turkey",
        "kalkoen",
        "duck",
        "eend",
        "sausage",
        "worst"
    ],
    "vis": [
        "vis",
        "garnalen",
        "crab",
        "krab",
        "lobster",
        "kreeft",
        "squid",
        "inktvis",
        "mussels",
        "mosselen"
    ]
}


def normalize_text(text: str) -> str:
    return text.lower().strip()


def get_recipe_ingredients(recipe: Recipe) -> list[str]:
    ingredients = recipe.ingredients + (recipe.ingredientsNl or [])

    return [normalize_text(ingredient) for ingredient in ingredients]



def ingredient_matches(
    keyword: str,
    ingredients: list[str]
) -> bool:

    keyword = normalize_text(keyword)

    if not keyword:
        return False

    normalized_ingredients = {
        normalize_text(ingredient)
        for ingredient in ingredients
    }

    aliases = {keyword}

    # Find aliases for general ingredient names
    for main_ingredient, variations in INGREDIENT_ALIASES.items():

        if keyword == main_ingredient or keyword in [
            "chicken", "fish", "beef", "pork",
            "shrimp", "rice", "milk", "egg", "eggs"
        ] and keyword in variations:

            aliases.update(variations)

        return any(
        any(alias in ingredient for ingredient in normalized_ingredients)
        for alias in aliases
    )


def matches_ingredients(
    recipe: Recipe,
    criteria: SearchCriteria
) -> bool:

    ingredients = get_recipe_ingredients(recipe)

    for required in criteria.include:
        if not ingredient_matches(required, ingredients):
            return False

    for excluded in criteria.exclude:
        if ingredient_matches(excluded, ingredients):
            return False

    return True


def matches_recipe_name(
    recipe: Recipe,
    criteria: SearchCriteria
) -> bool:

    if not criteria.recipeName:
        return True

    keyword = normalize_text(criteria.recipeName)

    names = [
        normalize_text(recipe.name),
        normalize_text(recipe.nameNl or "")
    ]

    return any(keyword in name for name in names)



def correct_recipe_name(
    query: str,
    criteria: SearchCriteria,
    recipes: list[Recipe]
) -> SearchCriteria:

    corrected = criteria.model_copy(deep=True)

    # Correct spelling in an existing recipe name
    if corrected.recipeName:
        keyword = normalize_text(corrected.recipeName)

        if any(
            matches_recipe_name(recipe, corrected)
            for recipe in recipes
        ):
            return corrected

        similar_name = find_similar_recipe_name(
            keyword, recipes
        )

        if similar_name:
            corrected.recipeName = similar_name

        return corrected

    normalized_query = normalize_text(query)

    for ingredient in corrected.include:

        keyword = normalize_text(ingredient)

        direct_searches = [
            keyword,
            f"ik zoek {keyword}",
            f"ik wil {keyword}",
            f"zoek {keyword}",
            f"find {keyword}",
            f"i want {keyword}"
        ]

        if normalized_query not in direct_searches:
            continue

        # Exact matching
        for recipe in recipes:

            names = [
                normalize_text(recipe.name),
                normalize_text(recipe.nameNl or "")
            ]

            if keyword and keyword in names:
                corrected.recipeName = keyword
                corrected.include.remove(ingredient)

                return corrected

        # Fuzzy matching
        similar_name = find_similar_recipe_name(
            keyword, recipes
        )

        if similar_name:
            corrected.recipeName = similar_name
            corrected.include.remove(ingredient)

            return corrected

    return corrected



def find_similar_recipe_name(
    keyword: str,
    recipes: list[Recipe]
) -> str | None:

    keyword = normalize_text(keyword)

    if len(keyword) < 4:
        return None

    names = []

    for recipe in recipes:
        names.append(normalize_text(recipe.name))

        if recipe.nameNl:
            names.append(normalize_text(recipe.nameNl))

    matches = get_close_matches(
        keyword,
        names,
        n=1,
        cutoff=0.80
    )

    if matches:
        return matches[0]

    return None


def matches_calories(
    recipe: Recipe,
    criteria: SearchCriteria
) -> bool:

    # No calorie filter requested
    if (
        criteria.minCalories is None
        and criteria.maxCalories is None
    ):
        return True

    # Recipe has no calorie information
    if recipe.calories is None:
        return False

    # Check minimum calories
    if criteria.minCalories is not None:
        if recipe.calories < criteria.minCalories:
            return False

    # Check maximum calories
    if criteria.maxCalories is not None:
        if recipe.calories > criteria.maxCalories:
            return False

    return True

def matches_meal_type(
    recipe: Recipe,
    criteria: SearchCriteria
) -> bool:

    # No meal type requested
    if not criteria.mealType:
        return True

    keyword = normalize_text(criteria.mealType)

    meal_types = [
        normalize_text(meal_type)
        for meal_type in recipe.mealTypes
    ]

    return keyword in meal_types



def matches_food_type(
    recipe: Recipe,
    criteria: SearchCriteria
) -> bool:

    if not criteria.foodTypes:
        return True

    detected_types = detect_food_types(recipe)

    return any(
        food_type in detected_types
        for food_type in criteria.foodTypes
    )

def detect_food_types(recipe: Recipe) -> list[str]:

    category = normalize_text(recipe.category)
    ingredients = get_recipe_ingredients(recipe)

    detected_types = []

    # Detect meat and seafood
    for food_type in ["vlees", "vis"]:

        category_match = (
            category in FOOD_TYPE_CATEGORIES[food_type]
        )

        ingredient_match = any(
            ingredient_matches(keyword, ingredients)
            for keyword in FOOD_TYPE_INGREDIENTS[food_type]
        )

        if category_match or ingredient_match:
            detected_types.append(food_type)

    # Detect vegetarian recipes
    if not detected_types:
        if category in FOOD_TYPE_CATEGORIES["vegetarisch"]:
            detected_types.append("vegetarisch")

    return detected_types


def matches_recipe(
    recipe: Recipe,
    criteria: SearchCriteria
) -> bool:

    return (
        matches_recipe_name(recipe, criteria)
        and matches_ingredients(recipe, criteria)
        and matches_calories(recipe, criteria)
        and matches_meal_type(recipe, criteria)
        and matches_food_type(recipe, criteria)
    )


def filter_recipes(
    recipes: list[Recipe],
    criteria: SearchCriteria
) -> list[Recipe]:

    return [
        recipe
        for recipe in recipes
        if matches_recipe(recipe, criteria)
    ]


def search_recipes(
    query: str,
    recipes: list[Recipe],
    criteria: SearchCriteria
) -> list[Recipe]:

    corrected = correct_recipe_name(
        query,
        criteria,
        recipes
    )

    return filter_recipes(
        recipes,
        corrected
    )

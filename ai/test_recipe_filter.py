from models import Recipe, SearchCriteria
from recipe_filter import matches_ingredients


recipe = Recipe(
    id="1",
    name="Chicken and Rice",
    nameNl="Kip met rijst",
    category="Chicken",
    mealTypes=["lunch", "avondeten"],
    calories=450,
    ingredients=["Chicken", "Rice", "Garlic"],
    ingredientsNl=["Kip", "Rijst", "Knoflook"]
)


test_cases = [
    SearchCriteria(include=["kip"]),
    SearchCriteria(include=["chicken"]),
    SearchCriteria(include=["kip", "rijst"]),
    SearchCriteria(include=["vis"]),
    SearchCriteria(exclude=["kip"]),
    SearchCriteria(exclude=["vis"]),
    SearchCriteria(include=["kip"], exclude=["vis"]),
    SearchCriteria(include=["KIP"])
]


for index, criteria in enumerate(test_cases, start=1):
    result = matches_ingredients(recipe, criteria)
    print(f"Test {index}: {result}")


from recipe_filter import ingredient_matches

print("\n--- Ingredient Alias Tests ---")

print("Test 9:", ingredient_matches(
    "kip", ["chicken breast", "rice"]
))

print("Test 10:", ingredient_matches(
    "kip", ["kipfilet", "rijst"]
))

print("Test 11:", ingredient_matches(
    "vis", ["salmon", "garlic"]
))

print("Test 12:", ingredient_matches(
    "rundvlees", ["beef", "onion"]
))

print("Test 13:", ingredient_matches(
    "vis", ["chicken", "rice"]
))

print("Test 14:", ingredient_matches(
    "knoflook", ["kip", "knoflook"]
))


from recipe_filter import matches_recipe_name

print("\n--- Recipe Name Tests ---")

name_test_cases = [
    SearchCriteria(recipeName="kip"),
    SearchCriteria(recipeName="chicken"),
    SearchCriteria(recipeName="kip met rijst"),
    SearchCriteria(recipeName="RIJST"),
    SearchCriteria(recipeName="lasagne"),
    SearchCriteria(recipeName="pom"),
    SearchCriteria()
]

for index, criteria in enumerate(name_test_cases, start=15):
    result = matches_recipe_name(recipe, criteria)
    print(f"Test {index}: {result}")


from recipe_filter import correct_recipe_name

print("\n--- AI Correction Tests ---")

lasagne = Recipe(
    id="2",
    name="Lasagna",
    nameNl="Lasagne",
    category="Pasta",
    mealTypes=["avondeten"],
    calories=550,
    ingredients=["Pasta", "Beef", "Cheese"],
    ingredientsNl=["Pasta", "Rundvlees", "Kaas"]
)

recipes = [recipe, lasagne]

correction_tests = [
    ("Ik zoek lasagne", SearchCriteria(include=["lasagne"])),
    ("Ik zoek lasagna", SearchCriteria(include=["lasagna"])),
    ("Ik zoek gerechten met kip", SearchCriteria(include=["kip"])),
    ("Ik zoek lasagne", SearchCriteria(recipeName="lasagne")),
    ("Ik zoek pom", SearchCriteria(include=["pom"])),
    ("Ik wil lasagne", SearchCriteria(include=["lasagne"]))
]

for index, (query, criteria) in enumerate(
    correction_tests, start=22
):
    result = correct_recipe_name(query, criteria, recipes)

    print(f"\nTest {index}: {query}")
    print("Include:", result.include)
    print("RecipeName:", result.recipeName)


from recipe_filter import find_similar_recipe_name

print("\n--- Fuzzy Matching Tests ---")

fuzzy_tests = [
    "lasanga",
    "lasgne",
    "lasagña",
    "lasagne",
    "chiken and rice",
    "kip met rjst",
    "pizza",
    "pom"
]

for index, keyword in enumerate(fuzzy_tests, start=28):

    result = find_similar_recipe_name(keyword, recipes)

    print(f"Test {index}: {keyword} -> {result}")


print("\n--- Fuzzy AI Correction Tests ---")

integration_tests = [
    (
        "Ik zoek lasanga",
        SearchCriteria(include=["lasanga"])
    ),
    (
        "Ik zoek lasgne",
        SearchCriteria(recipeName="lasgne")
    ),
    (
        "Ik zoek chiken and rice",
        SearchCriteria(include=["chiken and rice"])
    ),
    (
        "Ik zoek kip met rjst",
        SearchCriteria(recipeName="kip met rjst")
    ),
    (
        "Ik zoek gerechten met kip",
        SearchCriteria(include=["kip"])
    ),
    (
        "Ik zoek pizza",
        SearchCriteria(include=["pizza"])
    ),
    (
        "Ik zoek lasagne",
        SearchCriteria(recipeName="lasagne")
    )
]

for index, (query, criteria) in enumerate(
    integration_tests, start=36
):

    result = correct_recipe_name(
        query, criteria, recipes
    )

    print(f"\nTest {index}: {query}")
    print("Include:", result.include)
    print("RecipeName:", result.recipeName)


from recipe_filter import matches_calories

print("\n--- Calorie Filter Tests ---")

calorie_tests = [
    SearchCriteria(maxCalories=500),
    SearchCriteria(maxCalories=400),
    SearchCriteria(minCalories=300),
    SearchCriteria(minCalories=500),
    SearchCriteria(minCalories=300, maxCalories=600),
    SearchCriteria(minCalories=500, maxCalories=700),
    SearchCriteria(maxCalories=450),
    SearchCriteria(minCalories=450),
    SearchCriteria(minCalories=450, maxCalories=450),
    SearchCriteria()
]

for index, criteria in enumerate(
    calorie_tests, start=43
):
    result = matches_calories(recipe, criteria)

    print(f"Test {index}: {result}")


# Test a recipe without calorie information
unknown_calorie_recipe = recipe.model_copy(
    update={"calories": None}
)

print("Test 53:", matches_calories(
    unknown_calorie_recipe,
    SearchCriteria(maxCalories=500)
))

print("Test 54:", matches_calories(
    unknown_calorie_recipe,
    SearchCriteria()
))


from recipe_filter import matches_meal_type

print("\n--- Meal Type Filter Tests ---")

meal_type_tests = [
    SearchCriteria(mealType="lunch"),
    SearchCriteria(mealType="avondeten"),
    SearchCriteria(mealType="ontbijt"),
    SearchCriteria(mealType="dessert"),
    SearchCriteria(mealType="middagmaaltijd"),
    SearchCriteria(mealType="LUNCH"),
    SearchCriteria(mealType=" lunch "),
    SearchCriteria()
]

for index, criteria in enumerate(
    meal_type_tests, start=55
):
    result = matches_meal_type(recipe, criteria)

    print(f"Test {index}: {result}")


# Test a recipe without meal types
unknown_meal_recipe = recipe.model_copy(
    update={"mealTypes": []}
)

print("Test 63:", matches_meal_type(
    unknown_meal_recipe,
    SearchCriteria(mealType="lunch")
))

print("Test 64:", matches_meal_type(
    unknown_meal_recipe,
    SearchCriteria()
))


from recipe_filter import matches_food_type

print("\n--- Food Type Filter Tests ---")

food_type_tests = [
    SearchCriteria(foodTypes=["vlees"]),
    SearchCriteria(foodTypes=["vis"]),
    SearchCriteria(foodTypes=["vegetarisch"]),
    SearchCriteria(foodTypes=["vlees", "vis"]),
    SearchCriteria(foodTypes=["vis", "vegetarisch"]),
    SearchCriteria()
]

for index, criteria in enumerate(
    food_type_tests, start=65
):
    result = matches_food_type(recipe, criteria)

    print(f"Test {index}: {result}")


fish_recipe = recipe.model_copy(
    update={"category": "Seafood"}
)


vegetarian_recipe = recipe.model_copy(
    update={
        "category": "Vegetarian",
        "ingredients": ["Rice", "Eggs", "Carrots"],
        "ingredientsNl": ["Rijst", "Eieren", "Wortels"]
    }
)

vegan_recipe = recipe.model_copy(
    update={
        "category": "Vegan",
        "ingredients": ["Rice", "Carrots", "Beans"],
        "ingredientsNl": ["Rijst", "Wortels", "Bonen"]
    }
)


print("Test 71:", matches_food_type(
    fish_recipe,
    SearchCriteria(foodTypes=["vis"])
))

print("Test 72:", matches_food_type(
    vegetarian_recipe,
    SearchCriteria(foodTypes=["vegetarisch"])
))

print("Test 73:", matches_food_type(
    vegan_recipe,
    SearchCriteria(foodTypes=["vegetarisch"])
))

print("Test 74:", matches_food_type(
    lasagne,
    SearchCriteria(foodTypes=["vlees"])
))

print("Test 75:", matches_food_type(
    lasagne,
    SearchCriteria()
))


from recipe_filter import detect_food_types

print("\n--- Food Type Detection Tests ---")

salmon_pasta = Recipe(
    id="3",
    name="Salmon Pasta",
    nameNl="Pasta met zalm",
    category="Pasta",
    ingredients=["Pasta", "Salmon"],
    ingredientsNl=["Pasta", "Zalm"]
)

mixed_recipe = Recipe(
    id="4",
    name="Chicken and Shrimp",
    nameNl="Kip met garnalen",
    category="Pasta",
    ingredients=["Chicken", "Shrimp"],
    ingredientsNl=["Kip", "Garnalen"]
)

incorrect_vegetarian = recipe.model_copy(
    update={"category": "Vegetarian"}
)

unknown_food_recipe = Recipe(
    id="5",
    name="Chocolate Cake",
    nameNl="Chocoladetaart",
    category="Dessert",
    ingredients=["Chocolate", "Flour", "Sugar"]
)

detection_tests = [
    recipe,
    lasagne,
    salmon_pasta,
    mixed_recipe,
    vegetarian_recipe,
    vegan_recipe,
    incorrect_vegetarian,
    unknown_food_recipe
]

for index, test_recipe in enumerate(
    detection_tests, start=76
):
    result = detect_food_types(test_recipe)

    print(f"Test {index}: {test_recipe.name} -> {result}")


from recipe_filter import (
    matches_recipe,
    filter_recipes,
    search_recipes
)


print("\n--- Combined Recipe Filter Tests ---")

test_recipes = [
    Recipe(
        id="101",
        name="Chicken and Rice",
        nameNl="Kip met rijst",
        category="Chicken",
        mealTypes=["lunch", "avondeten"],
        calories=450,
        ingredients=["Chicken", "Rice", "Garlic"]
    ),
    Recipe(
        id="102",
        name="Lasagna",
        nameNl="Lasagne",
        category="Pasta",
        mealTypes=["avondeten"],
        calories=650,
        ingredients=["Pasta", "Beef", "Cheese"]
    ),
    Recipe(
        id="103",
        name="Salmon and Rice",
        nameNl="Zalm met rijst",
        category="Seafood",
        mealTypes=["avondeten"],
        calories=380,
        ingredients=["Salmon", "Rice"]
    ),
    Recipe(
        id="104",
        name="Vegetable Curry",
        nameNl="Groentecurry",
        category="Vegetarian",
        mealTypes=["lunch", "avondeten"],
        calories=320,
        ingredients=["Carrots", "Potatoes", "Rice"]
    ),
    Recipe(
        id="105",
        name="Omelette",
        nameNl="Omelet",
        category="Vegetarian",
        mealTypes=["ontbijt"],
        calories=250,
        ingredients=["Eggs", "Milk"]
    )
]

combined_tests = [
    SearchCriteria(),

    SearchCriteria(
        foodTypes=["vlees"]
    ),

    SearchCriteria(
        foodTypes=["vlees"],
        maxCalories=500
    ),

    SearchCriteria(
        foodTypes=["vis"],
        maxCalories=400
    ),

    SearchCriteria(
        foodTypes=["vegetarisch"],
        exclude=["melk"]
    ),

    SearchCriteria(
        include=["rijst"],
        maxCalories=400
    ),

    SearchCriteria(
        mealType="ontbijt",
        foodTypes=["vegetarisch"]
    ),

    SearchCriteria(
        foodTypes=["vlees", "vis"],
        maxCalories=500
    ),

    SearchCriteria(
        recipeName="lasagne"
    ),

    SearchCriteria(
        foodTypes=["vis"],
        include=["kip"]
    )
]

for index, criteria in enumerate(
    combined_tests, start=131
):

    results = filter_recipes(
        test_recipes,
        criteria
    )

    names = [
        recipe.nameNl or recipe.name
        for recipe in results
    ]

    print(f"\nTest {index}:")
    print(f"Results: {names}")
    print(f"Total: {len(results)}")


print("\n--- Search Integration Tests ---")

results = search_recipes(
    "Ik zoek lasanga",
    test_recipes,
    SearchCriteria(include=["lasanga"])
)

print("\nTest 141:")
print("Results:", [
    recipe.nameNl or recipe.name
    for recipe in results
])


results = search_recipes(
    "Ik zoek gerechten met kip",
    test_recipes,
    SearchCriteria(include=["kip"])
)

print("\nTest 142:")
print("Results:", [
    recipe.nameNl or recipe.name
    for recipe in results
])

print("\n--- Improved Ingredient Matching Tests ---")

print("Test 197:", ingredient_matches(
    "kip", ["Chicken Thighs"]
))

print("Test 198:", ingredient_matches(
    "rijst", ["Jasmine Rice"]
))

print("Test 199:", ingredient_matches(
    "rice", ["Jasmine Rice"]
))

print("Test 200:", ingredient_matches(
    "chicken", ["Chicken Breast"]
))

print("Test 201:", ingredient_matches(
    "ei", ["Aardbei"]
))

print("Test 202:", ingredient_matches(
    "melk", ["Coconut Milk"]
))

print("Test 203:", ingredient_matches(
    "jasmine rice", ["Brown Rice"]
))

print("Test 204:", ingredient_matches(
    "rijst", ["Basmati Rice"]
))

print("Test 205:", ingredient_matches(
    "vis", ["Salmon Fillets"]
))

print("Test 206:", ingredient_matches(
    "garnalen", ["King Prawns"]
))

print("Test 207:", ingredient_matches(
    "  KIP  ", ["  CHICKEN THIGHS  "]
))

print("Test 208:", ingredient_matches(
    "", ["Chicken"]
))

print("Test 209:", ingredient_matches(
    "kip", []
))
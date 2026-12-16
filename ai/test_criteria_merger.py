from models import SearchCriteria, ManualFilters
from criteria_merger import merge_search_criteria
from criteria_validator import validate_search_criteria


print("\n--- Search Criteria Merge Tests ---")

merge_tests = [
    (
        SearchCriteria(),
        ManualFilters()
    ),
    (
        SearchCriteria(maxCalories=699),
        ManualFilters(maxCalories=500)
    ),
    (
        SearchCriteria(maxCalories=400),
        ManualFilters(maxCalories=600)
    ),
    (
        SearchCriteria(minCalories=200),
        ManualFilters(minCalories=300)
    ),
    (
        SearchCriteria(minCalories=400),
        ManualFilters(minCalories=200)
    ),
    (
        SearchCriteria(minCalories=200),
        ManualFilters(maxCalories=500)
    ),
    (
        SearchCriteria(minCalories=700),
        ManualFilters(maxCalories=300)
    ),
    (
        SearchCriteria(
            include=["kip"],
            exclude=["vis"],
            mealType="avondeten",
            maxCalories=699
        ),
        ManualFilters(
            minCalories=200,
            maxCalories=500
        )
    ),
    (
        SearchCriteria(
            recipeName="roti"
        ),
        ManualFilters(maxCalories=600)
    ),
    (
        SearchCriteria(),
        ManualFilters(minCalories=0)
    )
]

for index, (criteria, filters) in enumerate(
    merge_tests, start=157
):

    result = merge_search_criteria(
        criteria, filters
    )

    errors = validate_search_criteria(result)

    print(f"\nTest {index}:")
    print(f"Min Calories: {result.minCalories}")
    print(f"Max Calories: {result.maxCalories}")
    print(f"Include: {result.include}")
    print(f"Exclude: {result.exclude}")
    print(f"Meal Type: {result.mealType}")
    print(f"Recipe Name: {result.recipeName}")
    print(f"Valid: {len(errors) == 0}")
    print(f"Errors: {errors}")


from models import Recipe
from recipe_filter import matches_food_type
from criteria_merger import matches_manual_food_types


print("\n--- Combined Food Type Tests ---")

chicken = Recipe(
    id="1",
    name="Chicken",
    category="Chicken",
    ingredients=["Chicken"]
)

fish = Recipe(
    id="2",
    name="Salmon",
    category="Seafood",
    ingredients=["Salmon"]
)

mixed = Recipe(
    id="3",
    name="Chicken and Shrimp",
    category="Chicken",
    ingredients=["Chicken", "Shrimp"]
)

vegetarian = Recipe(
    id="4",
    name="Vegetable Curry",
    category="Vegetarian",
    ingredients=["Carrots", "Rice"]
)

food_type_tests = [
    (chicken, ["vlees"], ["vlees"]),
    (chicken, ["vlees"], ["vis"]),
    (fish, ["vlees", "vis"], ["vis"]),
    (mixed, ["vlees"], ["vis"]),
    (vegetarian, ["vegetarisch"], ["vlees"]),
    (vegetarian, [], ["vegetarisch"]),
    (chicken, ["vlees"], []),
    (chicken, [], [])
]

for index, (recipe, ai_types, manual_types) in enumerate(
    food_type_tests, start=167
):

    criteria = SearchCriteria(
        foodTypes=ai_types
    )

    filters = ManualFilters(
        foodTypes=manual_types
    )

    result = (
        matches_food_type(recipe, criteria)
        and matches_manual_food_types(recipe, filters)
    )

    print(f"\nTest {index}:")
    print(f"Recipe: {recipe.name}")
    print(f"AI Food Types: {ai_types}")
    print(f"Manual Food Types: {manual_types}")
    print(f"Matches: {result}")

print("\n--- Manual Ingredient Merge Tests ---")

ingredient_tests = [
    (
        SearchCriteria(include=["kip"]),
        ManualFilters(ingredients=["rijst"]),
        ["kip", "rijst"],
        True
    ),
    (
        SearchCriteria(include=["kip"]),
        ManualFilters(ingredients=["Kip", "rijst"]),
        ["kip", "rijst"],
        True
    ),
    (
        SearchCriteria(),
        ManualFilters(ingredients=["garnalen"]),
        ["garnalen"],
        True
    ),
    (
        SearchCriteria(maxCalories=499),
        ManualFilters(ingredients=["kip", "rijst"]),
        ["kip", "rijst"],
        True
    ),
    (
        SearchCriteria(exclude=["kip"]),
        ManualFilters(ingredients=["kip"]),
        ["kip"],
        False
    ),
    (
        SearchCriteria(),
        ManualFilters(ingredients=[" Kip ", "", " ", "RIJST"]),
        ["kip", "rijst"],
        True
    ),
    (
        SearchCriteria(include=["vis"]),
        ManualFilters(),
        ["vis"],
        True
    ),
    (
        SearchCriteria(),
        ManualFilters(),
        [],
        True
    )
]

for index, (
    criteria,
    filters,
    expected_include,
    expected_valid
) in enumerate(ingredient_tests, start=210):

    result = merge_search_criteria(criteria, filters)
    errors = validate_search_criteria(result)

    valid = len(errors) == 0

    passed = (
        result.include == expected_include
        and valid == expected_valid
    )

    print(f"\nTest {index}:")
    print(f"AI Ingredients: {criteria.include}")
    print(f"Manual Ingredients: {filters.ingredients}")
    print(f"Merged Ingredients: {result.include}")
    print(f"Expected Ingredients: {expected_include}")
    print(f"Valid: {valid}")
    print(f"Errors: {errors}")
    print(f"Passed: {passed}")

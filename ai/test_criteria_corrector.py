from models import SearchCriteria
from criteria_corrector import correct_food_types


print("\n--- Food Type Correction Tests ---")

test_cases = [
    (
        "Ik zoek visgerechten zonder garnalen.",
        SearchCriteria(
            include=["vis"],
            exclude=["garnalen"],
            foodTypes=["vis"]
        )
    ),
    (
        "Ik wil vleesgerechten met rijst.",
        SearchCriteria(
            include=["rijst", "vlees"]
        )
    ),
    (
        "Show me fish recipes under 400 calories.",
        SearchCriteria(
            include=["vis"],
            maxCalories=400
        )
    ),
    (
        "Ik wil vegetarische gerechten.",
        SearchCriteria(
            include=["vegetarisch"]
        )
    ),
    (
        "Ik zoek gerechten met vis.",
        SearchCriteria(
            include=["vis"],
            foodTypes=["vis"]
        )
    ),
    (
        "Ik wil gerechten met kip.",
        SearchCriteria(
            include=["kip"]
        )
    ),
    (
        "Show me meat or fish recipes.",
        SearchCriteria(
            foodTypes=["vlees", "vis"]
        )
    ),
    (
        "Ik wil geen visgerechten.",
        SearchCriteria()
    )
]

for index, (query, criteria) in enumerate(
    test_cases, start=101
):

    result = correct_food_types(query, criteria)

    print(f"\nTest {index}: {query}")
    print(f"Include: {result.include}")
    print(f"Exclude: {result.exclude}")
    print(f"Food Types: {result.foodTypes}")


from criteria_corrector import correct_calorie_criteria


print("\n--- Calorie Correction Tests ---")

calorie_tests = [
    (
        "Ik wil gerechten onder de 500 calorieën.",
        SearchCriteria(minCalories=300, maxCalories=500)
    ),
    (
        "Show me fish recipes under 400 calories.",
        SearchCriteria(maxCalories=400)
    ),
    (
        "Ik wil minimaal 200 calorieën.",
        SearchCriteria(minCalories=200, maxCalories=600)
    ),
    (
        "Ik zoek recepten tussen 300 en 600 calorieën.",
        SearchCriteria()
    ),
    (
        "Ik wil meer dan 300 calorieën.",
        SearchCriteria(minCalories=300)
    ),
    (
        "Ik wil maximaal 700 calorieën.",
        SearchCriteria(maxCalories=699)
    ),
    (
        "Ik zoek gerechten met precies 450 calorieën.",
        SearchCriteria(maxCalories=450)
    ),
    (
        "Ik zoek gerechten met kip.",
        SearchCriteria(minCalories=300, maxCalories=500)
    ),
    (
        "Show me recipes with at least 200 calories.",
        SearchCriteria()
    ),
    (
        "Ik wil minder dan 600 kcal.",
        SearchCriteria(maxCalories=600)
    ),
    (
        "Ik wil minimaal 300 en maximaal 600 calorieën.",
        SearchCriteria()
    ),
    (
        "Ik wil vegetarische gerechten onder de 500 calorieën.",
        SearchCriteria(
            minCalories=300,
            maxCalories=499,
            foodTypes=["vegetarisch"]
        )
    )
]

for index, (query, criteria) in enumerate(
    calorie_tests, start=109
):

    result = correct_calorie_criteria(query, criteria)

    print(f"\nTest {index}: {query}")
    print(f"Min Calories: {result.minCalories}")
    print(f"Max Calories: {result.maxCalories}")
    print(f"Food Types: {result.foodTypes}")

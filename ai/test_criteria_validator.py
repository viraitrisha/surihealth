
from models import SearchCriteria
from criteria_validator import validate_search_criteria


print("\n--- Search Criteria Validation Tests ---")

validation_tests = [
    SearchCriteria(),

    SearchCriteria(
        minCalories=300,
        maxCalories=600
    ),

    SearchCriteria(
        minCalories=700,
        maxCalories=300
    ),

    SearchCriteria(
        include=["kip"],
        exclude=["kip"]
    ),

    SearchCriteria(
        include=["kip"],
        exclude=["chicken"]
    ),

    SearchCriteria(
        include=["kip"],
        exclude=["vis"]
    ),

    SearchCriteria(
        mealType="avondeten"
    ),

    SearchCriteria(
        mealType="pizza"
    ),

    SearchCriteria(
        mealType="LUNCH"
    ),

    SearchCriteria(
        minCalories=450,
        maxCalories=450
    ),

    SearchCriteria(
        minCalories=700,
        maxCalories=300,
        include=["kip"],
        exclude=["kip"],
        mealType="pizza"
    ),

    SearchCriteria(
        foodTypes=["vlees", "vis"]
    )
]

for index, criteria in enumerate(
    validation_tests, start=143
):

    errors = validate_search_criteria(criteria)

    print(f"\nTest {index}:")
    print(f"Valid: {len(errors) == 0}")
    print(f"Errors: {errors}")


negative_min = SearchCriteria().model_copy(
    update={"minCalories": -100}
)

errors = validate_search_criteria(negative_min)

print("\nTest 155:")
print(f"Valid: {len(errors) == 0}")
print(f"Errors: {errors}")


negative_max = SearchCriteria().model_copy(
    update={"maxCalories": -1}
)

errors = validate_search_criteria(negative_max)

print("\nTest 156:")
print(f"Valid: {len(errors) == 0}")
print(f"Errors: {errors}")

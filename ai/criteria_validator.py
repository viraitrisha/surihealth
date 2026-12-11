from models import SearchCriteria
from recipe_filter import normalize_text, ingredient_matches


VALID_MEAL_TYPES = {
    "ontbijt",
    "lunch",
    "middagmaaltijd",
    "avondeten",
    "dessert"
}


def validate_search_criteria(
    criteria: SearchCriteria
) -> list[str]:

    errors = []

    # Validate negative calorie boundaries
    if (
        criteria.minCalories is not None
        and criteria.minCalories < 0
    ):
        errors.append(
            "Minimum calorieën mogen niet negatief zijn."
        )

    if (
        criteria.maxCalories is not None
        and criteria.maxCalories < 0
    ):
        errors.append(
            "Maximum calorieën mogen niet negatief zijn."
        )

    # Validate calorie range
    if (
        criteria.minCalories is not None
        and criteria.maxCalories is not None
    ):
        if criteria.minCalories > criteria.maxCalories:
            errors.append(
                "Minimum calorieën mogen niet hoger "
                "zijn dan maximum calorieën."
            )

    # Validate meal type
    if criteria.mealType is not None:

        meal_type = normalize_text(criteria.mealType)

        if meal_type not in VALID_MEAL_TYPES:
            errors.append(
                f"Ongeldig maaltijdtype: {criteria.mealType}"
            )

    # Validate conflicting ingredients
    for required in criteria.include:

        for excluded in criteria.exclude:

            required_name = normalize_text(required)
            excluded_name = normalize_text(excluded)

            if (
                ingredient_matches(
                    required_name, [excluded_name]
                )
                or ingredient_matches(
                    excluded_name, [required_name]
                )
            ):
                errors.append(
                    f"Tegenstrijdige ingrediënten: "
                    f"{required} en {excluded}."
                )

    return errors

from models import Recipe
from recipe_filter import matches_food_type
from models import SearchCriteria, ManualFilters


def merge_search_criteria(
    criteria: SearchCriteria,
    filters: ManualFilters
) -> SearchCriteria:

    merged = criteria.model_copy(deep=True)
   
    # Combine AI and manual ingredients
    merged.include = list(dict.fromkeys(
    ingredient.strip().lower()
    for ingredient in criteria.include + filters.ingredients
    if ingredient.strip()
))

    # Combine minimum calories
    minimum_values = [
        value
        for value in [
            criteria.minCalories,
            filters.minCalories
        ]
        if value is not None
    ]

    merged.minCalories = (
        max(minimum_values)
        if minimum_values
        else None
    )

    # Combine maximum calories
    maximum_values = [
        value
        for value in [
            criteria.maxCalories,
            filters.maxCalories
        ]
        if value is not None
    ]

    merged.maxCalories = (
        min(maximum_values)
        if maximum_values
        else None
    )

    return merged


def matches_manual_food_types(
    recipe: Recipe,
    filters: ManualFilters
) -> bool:

    manual_criteria = SearchCriteria(
        foodTypes=filters.foodTypes
    )

    return matches_food_type(
        recipe,
        manual_criteria
    )


from schema import GenerateRecipeRequest
def validate_ingredient(request: GenerateRecipeRequest) -> str:
    """
    Controleert of het geselecteerde ingrediënt
    voorkomt in de top 10 van de frontend.
    """

    selected_ingredient = request.ingredient.strip()

    top_ingredients = [
        ingredient.strip()
        for ingredient in request.top_ingredients
        if ingredient.strip()
    ]

    allowed_ingredients = {
        ingredient.casefold()
        for ingredient in top_ingredients
    }

    if selected_ingredient.casefold() not in allowed_ingredients:
        raise ValueError(
            "Dit ingrediënt komt niet voor in de top 10 "
            "van meest gebruikte ingrediënten."
        )

    return selected_ingredient

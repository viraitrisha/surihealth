
from pydantic import BaseModel, Field, ConfigDict, field_validator
class GenerateRecipeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ingredient: str = Field(min_length=1)

    top_ingredients: list[str] = Field(
        min_length=1,
        max_length=10
    )

    meal_type: str = Field(min_length=1)

    @field_validator("ingredient")
    @classmethod
    def validate_ingredient_name(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Het ingrediënt mag niet leeg zijn.")

        return value

    @field_validator("top_ingredients")
    @classmethod
    def validate_top_ingredients(cls, values):
        values = [value.strip() for value in values]

        if any(not value for value in values):
            raise ValueError(
                "De lijst mag geen lege ingrediënten bevatten."
            )

        return values

class GeneratedRecipe(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    nameNl: str = Field(min_length=1)

    category: str = Field(min_length=1)
    mealTypes: list[str] = Field(min_length=1)

    area: str = Field(min_length=1)

    instructions: str = Field(min_length=1)
    instructionsNl: str = Field(min_length=1)

    imageUrl: str = ""

    calories: int = Field(ge=0)

    ingredients: list[str] = Field(min_length=1)
    ingredientsNl: list[str] = Field(min_length=1)

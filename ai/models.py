from typing import Literal
from pydantic import BaseModel, Field


class SearchCriteria(BaseModel):
    include: list[str] = Field(default_factory=list)
    exclude: list[str] = Field(default_factory=list)
    minCalories: int | None = Field(default=None, ge=0)
    maxCalories: int | None = Field(default=None, ge=0)
    mealType: str | None = None
    recipeName: str | None = None
    foodTypes: list[Literal["vlees", "vis", "vegetarisch"]] = Field(default_factory=list)


class Recipe(BaseModel):
    id: str
    name: str
    nameNl: str | None = None
    category: str
    mealTypes: list[str] = Field(default_factory=list)
    calories: int | None = None
    ingredients: list[str]
    ingredientsNl: list[str] | None = None


class ManualFilters(BaseModel):
    minCalories: int | None = Field(
        default=None, ge=0
    )

    maxCalories: int | None = Field(
        default=None, ge=0
    )

    foodTypes: list[
        Literal["vlees", "vis", "vegetarisch"]
    ] = Field(default_factory=list)
    ingredients: list[str] = Field(default_factory=list)


class SearchRequest(BaseModel):
    query: str = Field(
        default="",
        max_length=500
    )

    recipes: list[Recipe]

    filters: ManualFilters = Field(
        default_factory=ManualFilters
    )

class SearchResponse(BaseModel):
    criteria: SearchCriteria

    manualFoodTypes: list[
        Literal["vlees", "vis", "vegetarisch"]
    ] = Field(default_factory=list)

    recipeIds: list[str]

    total: int = Field(ge=0)


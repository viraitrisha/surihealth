from pydantic import BaseModel, Field


class SearchCriteria(BaseModel):
    include: list[str] = Field(default_factory=list)
    exclude: list[str] = Field(default_factory=list)
    minCalories: int | None = Field(default=None, ge=0)
    maxCalories: int | None = Field(default=None, ge=0)
    mealType: str | None = None
    recipeName: str | None = None

import re

from models import SearchCriteria


FOOD_TYPE_PATTERNS = {
    "vlees": [
        r"\bvleesgerechten\b",
        r"\bvleesrecepten\b",
        r"\bmeat recipes\b",
        r"\bmeat dishes\b"
    ],
    "vis": [
        r"\bvisgerechten\b",
        r"\bvisrecepten\b",
        r"\bfish recipes\b",
        r"\bfish dishes\b",
        r"\bseafood recipes\b"
    ],
    "vegetarisch": [
        r"\bvegetarisch\b",
        r"\bvegetarische\b",
        r"\bvegetarian\b"
    ]
}


CALORIE_PATTERNS = {
    "range": (
        r"\b(?:tussen|between)\s+(\d+)\s+"
        r"(?:en|and)\s+(\d+)\b"
    ),
    "max_inclusive": (
        r"\b(?:maximaal|maximum|hoogstens|"
        r"at most|up to)\s+(\d+)\b"
    ),
    "max_exclusive": (
        r"\b(?:onder(?: de)?|minder dan|"
        r"under|below|less than)\s+(\d+)\b"
    ),
    "min_inclusive": (
        r"\b(?:minimaal|minimum|minstens|"
        r"at least)\s+(\d+)\b"
    ),
    "min_exclusive": (
        r"\b(?:meer dan|boven(?: de)?|"
        r"more than|over|above)\s+(\d+)\b"
    ),
    "exact": (
        r"\b(?:precies|exact|exactly)\s+(\d+)\b"
    )
}



def detect_requested_food_types(query: str) -> list[str]:

    detected = []

    for food_type, patterns in FOOD_TYPE_PATTERNS.items():

        if any(
            re.search(pattern, query, re.IGNORECASE)
            for pattern in patterns
        ):
            detected.append(food_type)

    return detected


def correct_food_types(
    query: str,
    criteria: SearchCriteria
) -> SearchCriteria:

    corrected = criteria.model_copy(deep=True)
    query = query.lower().strip()

    # Avoid automatic correction of negated food types
    if re.search(
        r"\b(geen|zonder|niet|no|without|not)\s+"
        r"(vleesgerechten|visgerechten|vleesrecepten|"
        r"visrecepten|vegetarisch\w*|vegetarian|"
        r"fish recipes|meat recipes|fish dishes|"
        r"meat dishes|seafood recipes)\b",
        query
    ):
        return corrected

    detected = detect_requested_food_types(query)

    # Correct general food types
    for food_type in detected:

        if food_type not in corrected.foodTypes:
            corrected.foodTypes.append(food_type)

        if food_type in corrected.include:
            corrected.include.remove(food_type)

    # Correct explicitly requested ingredients
    for ingredient in ["vis", "vlees"]:

        pattern = rf"\bmet\s+{ingredient}\b"

        if re.search(pattern, query):

            if ingredient not in detected:

                if ingredient in corrected.foodTypes:
                    corrected.foodTypes.remove(ingredient)

            if ingredient not in corrected.include:
                corrected.include.append(ingredient)

    return corrected


def correct_calorie_criteria(
    query: str,
    criteria: SearchCriteria
) -> SearchCriteria:

    corrected = criteria.model_copy(deep=True)
    query = query.lower().strip()

    # Check if calories are mentioned
    if not re.search(
        r"\b(?:calorieën|calorieen|calories|"
        r"calorie|kcal)\b",
        query
    ):
        corrected.minCalories = None
        corrected.maxCalories = None
        return corrected

    # Check for a calorie range
    match = re.search(
        CALORIE_PATTERNS["range"], query
    )

    if match:
        corrected.minCalories = int(match.group(1))
        corrected.maxCalories = int(match.group(2))
        return corrected

    # Check for an exact calorie amount
    match = re.search(
        CALORIE_PATTERNS["exact"], query
    )

    if match:
        value = int(match.group(1))
        corrected.minCalories = value
        corrected.maxCalories = value
        return corrected

    # Detect individual calorie boundaries
    min_calories = None
    max_calories = None
    recognized = False

    for pattern_name in [
        "max_inclusive",
        "max_exclusive",
        "min_inclusive",
        "min_exclusive"
    ]:

        match = re.search(
            CALORIE_PATTERNS[pattern_name],
            query
        )

        if not match:
            continue

        recognized = True
        value = int(match.group(1))

        if pattern_name == "max_inclusive":
            max_calories = value

        elif pattern_name == "max_exclusive":
            max_calories = value - 1

        elif pattern_name == "min_inclusive":
            min_calories = value

        elif pattern_name == "min_exclusive":
            min_calories = value + 1

    if recognized:
        corrected.minCalories = min_calories
        corrected.maxCalories = max_calories

    return corrected

def correct_search_criteria(
    query: str,
    criteria: SearchCriteria
) -> SearchCriteria:

    corrected = correct_food_types(query, criteria)

    corrected = correct_calorie_criteria(
        query, corrected
    )

    return corrected

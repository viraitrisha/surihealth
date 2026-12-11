
# SuriHealth – Advanced Recipe Search

## Overview

The Advanced Recipe Search feature extends the existing
SuriHealth recipe search functionality using Artificial
Intelligence and rule-based filtering.

The AI service allows users to search for recipes using
natural language in Dutch and English, combined with
manual search filters.

The service is implemented as a separate Python backend
without modifying the existing SuriHealth backend.

## Features

- Natural language recipe search
- Dutch and English search queries
- Ingredient inclusion and exclusion
- Ingredient aliases
- Minimum and maximum calorie filters
- Meat, fish and vegetarian filters
- Meal type filtering
- Recipe name search
- Fuzzy matching for spelling mistakes
- AI-generated search criteria correction
- Search criteria validation
- Combination of AI and manual filters
- API error handling
- CORS configuration

## Technologies

- Python
- FastAPI
- Uvicorn
- Ollama
- Qwen2.5:3b
- Pydantic
- Postman
- Swagger UI

## Architecture

The existing SuriHealth backend retrieves recipes from
PostgreSQL and provides them to the frontend.

The frontend sends the search query, available recipes
and manual filters to the Python AI API.

Ollama interprets the natural language query and converts
it into structured search criteria.

The Python backend corrects and validates these criteria
before applying deterministic filtering to the recipes.

The API returns the IDs of matching recipes.

The AI does not generate new recipes or calorie values.

## Project Structure

```text
ai/
├── .gitignore
├── main.py
├── models.py
├── ollama_service.py
├── recipe_filter.py
├── criteria_corrector.py
├── criteria_validator.py
├── criteria_merger.py
├── requirements.txt
├── test_recipe_filter.py
├── test_criteria_corrector.py
├── test_criteria_validator.py
├── test_criteria_merger.py
├── SuriHealth_AI_API.postman_collection.json
└── README.md
```

## File Responsibilities

| File                  | Responsibility                                |
| --------------------- | --------------------------------------------- |
| main.py               | FastAPI endpoints, CORS and error handling    |
| models.py             | Request, response and validation models       |
| ollama_service.py     | AI model integration and query interpretation |
| recipe_filter.py      | Recipe filtering and fuzzy matching           |
| criteria_corrector.py | Rule-based correction of AI output            |
| criteria_validator.py | Search criteria validation                    |
| criteria_merger.py    | Combination of AI and manual filters          |
| requirements.txt      | Python dependencies                           |

## Prerequisites

Make sure the following software is installed:

- Python (developed using Python 3.14.2)
- Ollama
- Git
- Postman (optional)

## Installation

Navigate to the AI directory:

```powershell
cd ai
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```powershell
pip install -r requirements.txt
```

Download the AI model:

```powershell
ollama pull qwen2.5:3b
```

Verify that the model is available:

```powershell
ollama list
```

Make sure the Ollama service is running.

## Running the API

From the ai directory, run:

```powershell
python -m uvicorn main:app --reload --port 8000
```

The API will be available at:

http://127.0.0.1:8000

Swagger documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description                            |
| ------ | -------- | -------------------------------------- |
| GET    | /health  | Checks whether the API is running      |
| POST   | /search  | Searches and filters available recipes |

## Example Search Request

POST /search

Content-Type: application/json

```json
{
  "query": "Ik wil gerechten met kip onder de 500 calorieën.",
  "recipes": [
    {
      "id": "101",
      "name": "Chicken and Rice",
      "nameNl": "Kip met rijst",
      "category": "Chicken",
      "mealTypes": ["avondeten"],
      "calories": 450,
      "ingredients": ["Chicken", "Rice"],
      "ingredientsNl": ["Kip", "Rijst"]
    }
  ],
  "filters": {
    "minCalories": null,
    "maxCalories": null,
    "foodTypes": []
  }
}
```

## Example Search Response

```json
{
  "criteria": {
    "include": ["kip"],
    "exclude": [],
    "minCalories": null,
    "maxCalories": 499,
    "mealType": null,
    "recipeName": null,
    "foodTypes": []
  },
  "manualFoodTypes": [],
  "recipeIds": ["101"],
  "total": 1
}
```

## Example Search Queries

Dutch:

- Ik zoek gerechten met kip.
- Ik wil vegetarische gerechten.
- Ik zoek recepten tussen 300 en 600 calorieën.
- Ik wil avondeten zonder garnalen.
- Ik zoek lasanga.

English:

- Show me recipes with chicken and rice.
- Show me vegetarian recipes.
- Show me fish recipes under 500 calories.
- I want dinner without milk.

## Manual Filters

The API supports the following manual filters:

- minCalories
- maxCalories
- foodTypes

Supported food types:

- vlees
- vis
- vegetarisch

Manual filters can be used independently or combined
with natural language search queries.

An empty search query does not require an Ollama request.

## Error Handling

| Status Code | Description                                    |
| ----------- | ---------------------------------------------- |
| 200         | Successful request                             |
| 422         | Invalid request or conflicting search criteria |
| 500         | Unexpected internal server error               |
| 502         | Invalid AI response or AI service error        |
| 503         | AI service or model unavailable                |
| 504         | AI service timeout                             |

## CORS Configuration

The following frontend origins are allowed during
local development:

- http://localhost:3000
- http://127.0.0.1:3000

The AI API runs separately on port 8000.

CORS is not an authentication mechanism.

## Testing

Run the Python test scripts individually:

```powershell
python test_recipe_filter.py
python test_criteria_corrector.py
python test_criteria_validator.py
python test_criteria_merger.py
```

Compare the printed results with the expected results.

The API has also been tested using Swagger UI and Postman.

Import the following file into Postman to access the
prepared API test requests:

SuriHealth_AI_API.postman_collection.json

## Current Limitations

- AI interpretation may not always be accurate.
- Ingredient matching depends on known ingredient aliases.
- Food type detection depends on recipe categories and
  recognized ingredients.
- Ingredient exclusion does not guarantee allergy safety.
- Calorie values are provided by the existing SuriHealth
  application and may be estimates.
- The service does not calculate nutritional values.
- The current API is configured for local development.
- Production authentication and deployment are not
  implemented.
- Full frontend integration and end-to-end testing with
  real SuriHealth recipes are pending.

## Project Status

The Python AI backend has been implemented and tested
using Python test scripts, Swagger UI and Postman.

The existing SuriHealth database and frontend response
structure have been inspected for compatibility.

Frontend integration will be completed in collaboration
with the frontend developer.

from fastapi.middleware.cors import CORSMiddleware
import logging
import ollama
import httpx

from pydantic import ValidationError
from fastapi import FastAPI, HTTPException

from models import (
    SearchRequest,
    SearchResponse,
    SearchCriteria
)

from ollama_service import interpret_search

from criteria_merger import (
    merge_search_criteria,
    matches_manual_food_types
)

from criteria_validator import validate_search_criteria

from recipe_filter import (
    correct_recipe_name,
    filter_recipes
)

logger = logging.getLogger(__name__)


app = FastAPI(
    title="SuriHealth AI API",
    description="AI-powered advanced recipe search for SuriHealth",
    version="1.0.0"
)


# CORS configuration
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "SuriHealth AI API"
    }


@app.post("/search", response_model=SearchResponse)
def search(request: SearchRequest):

    query = request.query.strip()

   
    # Step 1: Interpret the search query
    if query:
        try:
            criteria = interpret_search(query)

        except (ConnectionError, httpx.ConnectError):
            logger.exception("Ollama connection failed")

            raise HTTPException(
                status_code=503,
                detail="De AI-service is momenteel niet bereikbaar."
            )

        except httpx.TimeoutException:
            logger.exception("Ollama request timed out")

            raise HTTPException(
                status_code=504,
                detail="De AI-service reageert niet op tijd."
            )

        except ollama.ResponseError as error:
            logger.exception("Ollama response error")

            if error.status_code == 404:
                raise HTTPException(
                    status_code=503,
                    detail="Het AI-model is niet beschikbaar."
                )

            raise HTTPException(
                status_code=502,
                detail="Er is een fout opgetreden bij de AI-service."
            )

        except ValidationError:
            logger.exception("Invalid AI response")

            raise HTTPException(
                status_code=502,
                detail="De AI heeft ongeldige zoekcriteria teruggegeven."
            )

        except Exception:
            logger.exception("Unexpected AI search error")

            raise HTTPException(
                status_code=500,
                detail="Er is een onverwachte fout opgetreden."
            )

    else:
        criteria = SearchCriteria()


        # Step 2: Correct recipe names
    if query:
        criteria = correct_recipe_name(
            query,
            criteria,
            request.recipes
        )

    # Step 3: Combine AI and manual filters
    criteria = merge_search_criteria(
        criteria,
        request.filters
    )

    # Step 4: Validate search criteria
    errors = validate_search_criteria(criteria)

    if errors:
        raise HTTPException(
            status_code=422,
            detail=errors
        )

    # Step 5: Apply search criteria
    results = filter_recipes(
        request.recipes,
        criteria
    )

    # Step 6: Apply manual food types
    results = [
        recipe
        for recipe in results
        if matches_manual_food_types(
            recipe,
            request.filters
        )
    ]

    # Step 7: Return search results
    return SearchResponse(
        criteria=criteria,
        manualFoodTypes=request.filters.foodTypes,
        recipeIds=[
            recipe.id for recipe in results
        ],
        total=len(results)
    )

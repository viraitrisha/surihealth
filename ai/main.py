
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError

from schema import GenerateRecipeRequest, GeneratedRecipe
from ingredients import validate_ingredient
from recipe import generate_recipe

import httpx
import json

app = FastAPI(
    title="SuriHealth AI Recipe Generator",
    description="AI-service voor het genereren van gezonde recepten.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
def home():
    return {
        "message": "SuriHealth AI Recipe Generator is actief."
    }

@app.post(
    "/generate-recipe",
    response_model=GeneratedRecipe
)
async def create_recipe(request: GenerateRecipeRequest):

    try:
        # Stap 1: Controleer het geselecteerde ingrediënt
        selected_ingredient = validate_ingredient(request)

        # Stap 2: Genereer het recept met Ollama
        recipe = await generate_recipe(
            ingredient=selected_ingredient,
            top_ingredients=request.top_ingredients
        )

        # Stap 3: Controleer de receptstructuur
        return recipe

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except ValidationError:
        raise HTTPException(
            status_code=502,
            detail="De AI heeft een recept in een onjuiste structuur teruggegeven."
        )

    except httpx.HTTPError:
        raise HTTPException(
            status_code=503,
            detail=(
                "Kan geen verbinding maken met Ollama. "
                "Controleer of Ollama actief is."
            )
        )

    except (json.JSONDecodeError, KeyError):
        raise HTTPException(
            status_code=502,
            detail="De AI heeft geen geldige JSON teruggegeven."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Er is een fout opgetreden bij het genereren van het recept."
        )


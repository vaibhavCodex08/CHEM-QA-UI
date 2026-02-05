from fastapi import APIRouter, HTTPException
from app.dependencies import load_reactions
from app.models.schemas import ReactionResponse
from app.services.reactions_service import find_reaction

router = APIRouter()

@router.get("/", response_model=ReactionResponse)
def search_reaction(q: str):
    rxns = load_reactions()
    r = find_reaction(rxns, q)
    if not r:
        raise HTTPException(status_code=404, detail="No reaction found")
    return {"equation": r["equation"], "notes": r["notes"]}

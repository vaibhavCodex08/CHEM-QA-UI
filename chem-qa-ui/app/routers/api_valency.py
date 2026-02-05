from fastapi import APIRouter, HTTPException
from app.dependencies import load_elements
from app.models.schemas import ValencyResponse
from app.services.element_service import find_by_symbol
from app.services.valency_service import enhanced_valency_for_element

router = APIRouter()

@router.get("/{symbol}", response_model=ValencyResponse)
def get_valency(symbol: str):
    db = load_elements()
    e = find_by_symbol(db, symbol)
    if not e:
        raise HTTPException(status_code=404, detail="Element not found")
    vals, oxidation_states, notes = enhanced_valency_for_element(e)
    return {
        "symbol": e["symbol"], 
        "common_valencies": vals, 
        "oxidation_states": oxidation_states,
        "notes": notes
    }

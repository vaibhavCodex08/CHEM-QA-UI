from fastapi import APIRouter, HTTPException
from app.dependencies import load_elements
from app.models.schemas import BondQuery, BondResponse
from app.services.element_service import find_by_symbol
from app.services.bonds_service import enhanced_bond_type

router = APIRouter()

@router.post("/", response_model=BondResponse)
def classify_bond(payload: BondQuery):
    db = load_elements()
    e1 = find_by_symbol(db, payload.element1)
    e2 = find_by_symbol(db, payload.element2)
    if not e1 or not e2:
        raise HTTPException(status_code=404, detail="One or both elements not found")
    
    bond_type, rationale, en_diff = enhanced_bond_type(e1, e2)
    return {
        "type": bond_type, 
        "rationale": rationale,
        "electronegativity_diff": en_diff
    }

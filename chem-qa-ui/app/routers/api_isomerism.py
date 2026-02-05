from fastapi import APIRouter
from app.models.schemas import IsomerismQuery, IsomerismResponse
from app.services.isomerism_service import isomerism_for

router = APIRouter()

@router.post("/", response_model=IsomerismResponse)
def classify_isomerism(payload: IsomerismQuery):
    types, notes = isomerism_for(payload.compound)
    return {"compound": payload.compound, "types": types, "notes": notes}

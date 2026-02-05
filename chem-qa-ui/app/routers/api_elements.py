from fastapi import APIRouter, HTTPException, Query
from app.dependencies import load_elements
from app.models.schemas import ElementResponse, ElementSearchResponse
from app.services.element_service import (
    find_by_symbol, find_by_number, find_by_name, 
    search_elements, get_elements_by_category, 
    get_elements_by_group, get_elements_by_period
)

router = APIRouter()

@router.get("/by-symbol/{symbol}", response_model=ElementResponse)
def get_element_by_symbol(symbol: str):
    db = load_elements()
    e = find_by_symbol(db, symbol)
    if not e:
        raise HTTPException(status_code=404, detail="Element not found")
    return {"element": e}

@router.get("/by-number/{number}", response_model=ElementResponse)
def get_element_by_number(number: int):
    db = load_elements()
    e = find_by_number(db, number)
    if not e:
        raise HTTPException(status_code=404, detail="Element not found")
    return {"element": e}

@router.get("/by-name/{name}", response_model=ElementResponse)
def get_element_by_name(name: str):
    db = load_elements()
    e = find_by_name(db, name)
    if not e:
        raise HTTPException(status_code=404, detail="Element not found")
    return {"element": e}

@router.get("/search", response_model=ElementSearchResponse)
def search_elements_api(q: str = Query(..., description="Search query"), 
                       limit: int = Query(10, description="Max results")):
    db = load_elements()
    results = search_elements(db, q, limit)
    return {"elements": results, "total": len(results)}

@router.get("/category/{category}", response_model=ElementSearchResponse)
def get_elements_by_category_api(category: str):
    db = load_elements()
    results = get_elements_by_category(db, category)
    return {"elements": results, "total": len(results)}

@router.get("/group/{group}", response_model=ElementSearchResponse)
def get_elements_by_group_api(group: int):
    db = load_elements()
    results = get_elements_by_group(db, group)
    return {"elements": results, "total": len(results)}

@router.get("/period/{period}", response_model=ElementSearchResponse)
def get_elements_by_period_api(period: int):
    db = load_elements()
    results = get_elements_by_period(db, period)
    return {"elements": results, "total": len(results)}

@router.get("/random", response_model=ElementResponse)
def get_random_element():
    import random
    db = load_elements()
    random_element = random.choice(db["list"])
    return {"element": random_element}

from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import random
import hashlib
import time

#from services.gemini_ai_service import gemini_ai
from app.services.gemini_ai_service import gemini_ai
from app.routers import api_elements, api_valency, api_bonds, api_isomerism, api_reactions

app = FastAPI(title="Chemistry Q&A - Enhanced", version="1.0")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

app.include_router(api_elements.router, prefix="/api/elements", tags=["api-elements"])
app.include_router(api_valency.router, prefix="/api/valency", tags=["api-valency"])
app.include_router(api_bonds.router, prefix="/api/bonds", tags=["api-bonds"])
app.include_router(api_isomerism.router, prefix="/api/isomerism", tags=["api-isomerism"])
app.include_router(api_reactions.router, prefix="/api/reactions", tags=["api-reactions"])

# Deduplication cache
request_cache = {}
CACHE_DURATION = 10

def get_request_signature(request: Request, **params):
    url = str(request.url)
    ua = request.headers.get("user-agent", "")
    ip = request.client.host if request.client else "unknown"
    sig = f"{url}_{params}_{ip}_{ua}"
    signature = hashlib.md5(sig.encode()).hexdigest()
    print(f"[DEBUG] Generated signature: {signature} for {params}")
    return signature

def is_duplicate_request(signature):
    now = time.time()
    expired = [k for k,v in request_cache.items() if now - v > CACHE_DURATION]
    for k in expired:
        del request_cache[k]
    if signature in request_cache:
        print(f"[DEDUP] ❌ Blocked duplicate request with signature: {signature}")
        return True
    request_cache[signature] = now
    print(f"[DEDUP] ✅ Recorded new request with signature: {signature}")
    return False

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/ui/element", response_class=HTMLResponse)
async def ui_element(request: Request, symbol: str):
    try:
        from app.dependencies import load_elements
        db = load_elements()
        if not db["list"]:
            return HTMLResponse('<div class="alert alert-error">❌ Data Loading Error</div>')
        e = db["by_symbol"].get(symbol.strip().lower())
        if not e:
            return HTMLResponse(f'<div class="alert alert-error">❌ No element "{symbol}"</div>')
        return templates.TemplateResponse("partials/element_card.html", {"request": request, "e": e, "symbol": symbol})
    except Exception as e:
        return HTMLResponse(f'<div class="alert alert-error">Error: {e}</div>')

@app.get("/ui/element-by-name", response_class=HTMLResponse)
async def ui_element_by_name(request: Request, name: str):
    from app.services.element_service import find_by_name
    from app.dependencies import load_elements
    db = load_elements()
    e = find_by_name(db, name)
    return templates.TemplateResponse("partials/element_card.html", {"request": request, "e": e, "symbol": name})

@app.get("/ui/random-element", response_class=HTMLResponse)
async def ui_random_element(request: Request):
    try:
        from app.dependencies import load_elements
        db = load_elements()
        if not db["list"]:
            return HTMLResponse('<div class="alert alert-error">❌ No Elements Available</div>')
        e = random.choice(db["list"])
        return templates.TemplateResponse("partials/element_card.html", {"request": request, "e": e, "symbol": e["symbol"]})
    except Exception as e:
        return HTMLResponse(f'<div class="alert alert-error">Error: {e}</div>')

@app.get("/ui/valency", response_class=HTMLResponse)
async def ui_valency(request: Request, symbol: str):
    from app.services.valency_service import enhanced_valency_for_element
    from app.dependencies import load_elements
    db = load_elements()
    e = db["by_symbol"].get(symbol.strip().lower())
    if not e:
        vals, ox, notes = [], None, "Not found"
    else:
        vals, ox, notes = enhanced_valency_for_element(e)
    return templates.TemplateResponse("partials/valency_card.html", {
        "request": request, "symbol": symbol,
        "vals": vals, "oxidation_states": ox,
        "notes": notes, "e": e
    })

@app.post("/ui/bond", response_class=HTMLResponse)
async def ui_bond(request: Request, element1: str = Form(...), element2: str = Form(...)):
    from app.services.bonds_service import enhanced_bond_type
    from app.dependencies import load_elements
    db = load_elements()
    e1 = db["by_symbol"].get(element1.strip().lower())
    e2 = db["by_symbol"].get(element2.strip().lower())
    if not e1 or not e2:
        btype, rationale, diff = "unknown", "Elements not found", None
    else:
        btype, rationale, diff = enhanced_bond_type(e1, e2)
    return templates.TemplateResponse("partials/bond_card.html", {
        "request": request, "element1": element1, "element2": element2,
        "type": btype, "rationale": rationale, "en_diff": diff,
        "e1": e1, "e2": e2
    })

@app.post("/ui/isomerism", response_class=HTMLResponse)
async def ui_isomerism(request: Request, compound: str = Form(...)):
    from app.services.isomerism_service import isomerism_for
    types, notes = isomerism_for(compound)
    return templates.TemplateResponse("partials/isomerism_card.html", {
        "request": request, "compound": compound,
        "types": types, "notes": notes
    })

# UPDATED: Reaction route now uses template instead of inline HTML
@app.get("/ui/reaction", response_class=HTMLResponse)
async def ui_reaction(request: Request, q: str):
    try:
        from app.dependencies import load_reactions
        from app.services.reactions_service import find_reaction
        data = load_reactions()
        matches = find_reaction(data, q)
        
        return templates.TemplateResponse("partials/reaction_results.html", {
            "request": request,
            "reactions": matches,
            "query": q
        })
        
    except Exception as e:
        return templates.TemplateResponse("partials/reaction_results.html", {
            "request": request,
            "reactions": [],
            "query": q,
            "error": str(e)
        })

@app.get("/ui/search", response_class=HTMLResponse)
async def ui_search(request: Request, q: str):
    from app.services.element_service import search_elements
    from app.dependencies import load_elements
    db = load_elements()
    results = search_elements(db, q, limit=5)
    return templates.TemplateResponse("partials/search_results.html", {
        "request": request, "query": q, "results": results
    })

# ===== Enhanced Gemini AI Endpoints with Detailed Logging =====




@app.post("/ai/gemini-ask", response_class=HTMLResponse)
async def gemini_ask(request: Request, question: str = Form(...)):
    try:
        print(f"\n[API] 🔍 NEW REQUEST - Ask Gemini")
        print(f"[API] Question: '{question[:50]}{'...' if len(question) > 50 else ''}'")
        
        sig = get_request_signature(request, question=question, endpoint="gemini-ask")
        
        if is_duplicate_request(sig):
            return HTMLResponse(
                '<div class="alert alert-warning">⏳ Please wait before submitting again.</div>',
                headers={"HX-Trigger": "formReset"}  # ADD THIS
            )
        
        client_ip = request.client.host if request.client else "anonymous"
        answer = gemini_ai.ask_chemistry_question(question, user_id=client_ip)
        
        return templates.TemplateResponse("partials/gemini_response.html", {
            "request": request,
            "answer": answer
        }, headers={"HX-Trigger": "formReset"})  # ADD THIS
        
    except Exception as e:
        print(f"[ERROR] Exception in gemini_ask: {str(e)}")
        return HTMLResponse(
            f'<div class="alert alert-error">❌ Error: {str(e)}</div>',
            headers={"HX-Trigger": "formReset"}  # ADD THIS
        )



@app.get("/ai/gemini-element", response_class=HTMLResponse)
async def gemini_explain_element(request: Request, symbol: str):
    print(f"\n[API] 🔍 NEW REQUEST - Explain Element: {symbol}")
    
    sig = get_request_signature(request, symbol=symbol, endpoint="gemini-element")
    
    if is_duplicate_request(sig):
        print(f"[API] ❌ DUPLICATE DETECTED for element {symbol}")
        return templates.TemplateResponse("partials/gemini_response.html", {
            "request": request,
            "answer": f"⏳ Please wait before asking about {symbol} again."
        })
    
    from app.dependencies import load_elements
    db = load_elements()
    element = db["by_symbol"].get(symbol.strip().lower())
    if not element:
        print(f"[API] ❌ Element {symbol} not found")
        return templates.TemplateResponse("partials/gemini_response.html", {
            "request": request,
            "answer": "Element not found"
        })
    
    client_ip = request.client.host if request.client else "anonymous"
    explanation = gemini_ai.explain_element(element, user_id=client_ip)
    print(f"[API] ✅ Element explanation generated for {symbol}")
    
    return templates.TemplateResponse("partials/gemini_response.html", {
        "request": request,
        "answer": explanation
    })

@app.post("/ai/gemini-solve", response_class=HTMLResponse)
async def gemini_solve(request: Request, problem: str = Form(...)):
    try:
        print(f"\n[API] 🔍 NEW REQUEST - Solve Problem")
        
        sig = get_request_signature(request, problem=problem, endpoint="gemini-solve")
        
        if is_duplicate_request(sig):
            return HTMLResponse(
                '<div class="alert alert-warning">⏳ Please wait before submitting again.</div>',
                headers={"HX-Trigger": "formReset"}  # ADD THIS
            )
        
        client_ip = request.client.host if request.client else "anonymous"
        solution = gemini_ai.solve_problem(problem, user_id=client_ip)
        
        return templates.TemplateResponse("partials/gemini_response.html", {
            "request": request,
            "answer": solution
        }, headers={"HX-Trigger": "formReset"})  # ADD THIS
        
    except Exception as e:
        print(f"[ERROR] Exception in gemini_solve: {str(e)}")
        return HTMLResponse(
            f'<div class="alert alert-error">❌ Error: {str(e)}</div>',
            headers={"HX-Trigger": "formReset"}  # ADD THIS
        )
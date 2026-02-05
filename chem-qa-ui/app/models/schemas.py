from pydantic import BaseModel
from typing import Optional, List, Dict, Union

class Element(BaseModel):
    name: str
    symbol: str
    number: int
    atomic_mass: Optional[float] = None
    category: Optional[str] = None
    group: Optional[int] = None
    period: Optional[int] = None
    block: Optional[str] = None
    phase: Optional[str] = None
    melt: Optional[float] = None
    boil: Optional[float] = None
    density: Optional[float] = None
    electronegativity_pauling: Optional[float] = None
    electron_affinity: Optional[float] = None
    ionization_energies: Optional[List[float]] = None
    oxidation_states: Optional[str] = None
    electron_configuration: Optional[str] = None
    electron_configuration_semantic: Optional[str] = None
    appearance: Optional[str] = None
    discovered_by: Optional[str] = None
    named_by: Optional[str] = None
    summary: Optional[str] = None
    source: Optional[str] = None
    spectral_img: Optional[str] = None
    bohr_model_image: Optional[str] = None
    bohr_model_3d: Optional[str] = None
    cpk_hex: Optional[str] = None
    image: Optional[dict] = None
    shells: Optional[List[int]] = None

      # Image-related fields
    image: Optional[Dict[str, Union[str, Dict]]] = None
    spectral_img: Optional[str] = None
    bohr_model_image: Optional[str] = None
    bohr_model_3d: Optional[str] = None
    cpk_hex: Optional[str] = None  # Color for element representation
    
    # Other existing fields...

class ElementResponse(BaseModel):
    element: Element

class ValencyResponse(BaseModel):
    symbol: str
    common_valencies: List[int]
    oxidation_states: Optional[str] = None
    notes: str

class BondQuery(BaseModel):
    element1: str
    element2: str

class BondResponse(BaseModel):
    type: str
    rationale: str
    electronegativity_diff: Optional[float] = None

class IsomerismQuery(BaseModel):
    compound: str

class IsomerismResponse(BaseModel):
    compound: str
    types: List[str]
    notes: str

class ReactionResponse(BaseModel):
    equation: str
    notes: str

class ElementSearchResponse(BaseModel):
    elements: List[Element]
    total: int

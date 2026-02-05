import json
from pathlib import Path

def load_elements():
    """Load elements and create proper symbol indexing"""
    try:
        file_path = Path("app/data/periodic_table.json")
        if not file_path.exists():
            print(f"ERROR: File not found at {file_path}")
            return {"list": [], "by_symbol": {}}
        
        with open(file_path, 'r', encoding='utf-8') as f:
            elements_data = json.load(f)
        
        if isinstance(elements_data, list):
            elements = elements_data
        elif isinstance(elements_data, dict) and "elements" in elements_data:
            elements = elements_data["elements"]
        else:
            print("ERROR: Unexpected JSON structure")
            return {"list": [], "by_symbol": {}}
        
        print(f"Loaded {len(elements)} elements from JSON")
        
        # Create symbol lookup with lowercase keys
        by_symbol = {}
        for element in elements:
            symbol = element.get("symbol", "").strip()
            if symbol:
                by_symbol[symbol.lower()] = element
        
        print(f"Created symbol index with {len(by_symbol)} entries")
        
        return {
            "list": elements,
            "by_symbol": by_symbol
        }
        
    except Exception as e:
        print(f"ERROR loading elements: {e}")
        return {"list": [], "by_symbol": {}}

def load_reactions():
    """Load chemical reactions data"""
    try:
        file_path = Path("app/data/reactions.json")
        if not file_path.exists():
            print(f"Reactions file not found at {file_path}")
            return {"reactions": []}
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reactions_data = json.load(f)
        
        if isinstance(reactions_data, list):
            print(f"Loaded {len(reactions_data)} reactions from array")
            return {"reactions": reactions_data}
        elif isinstance(reactions_data, dict) and "reactions" in reactions_data:
            reactions_list = reactions_data["reactions"]
            print(f"Loaded {len(reactions_list)} reactions from dict")
            return reactions_data
        else:
            print("ERROR: Unexpected reactions JSON structure")
            return {"reactions": []}
        
    except Exception as e:
        print(f"ERROR loading reactions: {e}")
        return {"reactions": []}

def load_valency_data():
    """Load valency and oxidation state data"""
    try:
        file_path = Path("app/data/valency.json")
        if not file_path.exists():
            print(f"Valency file not found at {file_path}")
            return {"valency": {}}
        
        with open(file_path, 'r', encoding='utf-8') as f:
            valency_data = json.load(f)
        
        print(f"Loaded valency data for {len(valency_data.get('valency', {}))} elements")
        return valency_data
        
    except Exception as e:
        print(f"ERROR loading valency data: {e}")
        return {"valency": {}}

def load_bond_data():
    """Load chemical bond data"""
    try:
        file_path = Path("app/data/bonds.json")
        if not file_path.exists():
            print(f"Bond data file not found at {file_path}")
            return {"bonds": []}
        
        with open(file_path, 'r', encoding='utf-8') as f:
            bond_data = json.load(f)
        
        print(f"Loaded {len(bond_data.get('bonds', []))} bond entries")
        return bond_data
        
    except Exception as e:
        print(f"ERROR loading bond data: {e}")
        return {"bonds": []}

def load_isomerism_data():
    """Load isomerism classification data"""
    try:
        file_path = Path("app/data/isomerism.json")
        if not file_path.exists():
            print(f"Isomerism file not found at {file_path}")
            return {"compounds": []}
        
        with open(file_path, 'r', encoding='utf-8') as f:
            isomerism_data = json.load(f)
        
        print(f"Loaded {len(isomerism_data.get('compounds', []))} isomerism entries")
        return isomerism_data
        
    except Exception as e:
        print(f"ERROR loading isomerism data: {e}")
        return {"compounds": []}

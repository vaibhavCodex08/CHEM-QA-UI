def normalize_symbol(s: str) -> str:
    return s.strip().lower()

def find_by_symbol(db, symbol: str):
    return db["by_symbol"].get(normalize_symbol(symbol))

def find_by_number(db, number: int):
    return db["by_number"].get(int(number))

def find_by_name(db, name: str):
    name_lower = name.strip().lower()
    for element in db["list"]:
        if element["name"].lower() == name_lower:
            return element
    return None

def search_elements(db, query: str, limit: int = 10):
    """Search elements by name, symbol, or category"""
    query_lower = query.strip().lower()
    results = []
    
    for element in db["list"]:
        # Search in name, symbol, category
        if (query_lower in element["name"].lower() or 
            query_lower in element["symbol"].lower() or 
            (element.get("category") and query_lower in element["category"].lower())):
            results.append(element)
            
    return results[:limit]

def get_elements_by_category(db, category: str):
    """Get all elements in a specific category"""
    return [e for e in db["list"] if e.get("category", "").lower() == category.lower()]

def get_elements_by_group(db, group: int):
    """Get all elements in a specific group"""
    return [e for e in db["list"] if e.get("group") == group]

def get_elements_by_period(db, period: int):
    """Get all elements in a specific period"""
    return [e for e in db["list"] if e.get("period") == period]

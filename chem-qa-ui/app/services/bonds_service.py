def calculate_electronegativity_difference(e1, e2):
    """Calculate electronegativity difference between two elements"""
    en1 = e1.get("electronegativity_pauling")
    en2 = e2.get("electronegativity_pauling")
    
    if en1 is not None and en2 is not None:
        return abs(en1 - en2)
    return None

def enhanced_bond_type(e1, e2):
    """Enhanced bond classification using electronegativity and categories"""
    category1 = e1.get("category", "").lower()
    category2 = e2.get("category", "").lower()
    
    # Calculate electronegativity difference
    en_diff = calculate_electronegativity_difference(e1, e2)
    
    # Metal categories
    metal_categories = ["alkali metal", "alkaline earth metal", "transition metal", 
                       "post-transition metal", "lanthanide", "actinide"]
    
    # Nonmetal categories  
    nonmetal_categories = ["noble gas", "halogen", "nonmetal", "metalloid"]
    
    is_metal1 = any(cat in category1 for cat in metal_categories)
    is_metal2 = any(cat in category2 for cat in metal_categories)
    is_nonmetal1 = any(cat in category1 for cat in nonmetal_categories)
    is_nonmetal2 = any(cat in category2 for cat in nonmetal_categories)
    
    # Enhanced classification
    if en_diff is not None:
        if en_diff > 1.7:
            bond_type = "ionic"
            rationale = f"Large electronegativity difference ({en_diff:.2f}) indicates ionic bonding"
        elif en_diff > 0.4:
            bond_type = "polar covalent" 
            rationale = f"Moderate electronegativity difference ({en_diff:.2f}) indicates polar covalent bonding"
        else:
            bond_type = "nonpolar covalent"
            rationale = f"Small electronegativity difference ({en_diff:.2f}) indicates nonpolar covalent bonding"
    else:
        # Fallback to category-based classification
        if (is_metal1 and is_nonmetal2) or (is_metal2 and is_nonmetal1):
            bond_type = "ionic"
            rationale = f"Metal ({category1 if is_metal1 else category2}) + nonmetal ({category2 if is_nonmetal2 else category1}) typically forms ionic bonds"
        elif is_nonmetal1 and is_nonmetal2:
            bond_type = "covalent"
            rationale = f"Both elements are nonmetals ({category1}, {category2}) - typically covalent bonding"
        else:
            bond_type = "metallic or mixed"
            rationale = f"Complex bonding between {category1} and {category2}"
    
    return bond_type, rationale, en_diff

def bond_type(e1_group, e2_group):
    """Backward compatibility function"""
    def is_metal(g):
        return g in [1, 2, 13]
    def is_nonmetal(g):
        return g in [14, 15, 16, 17]
    
    if e1_group is None or e2_group is None:
        return "unknown", "Insufficient data for groups."
    if (is_metal(e1_group) and is_nonmetal(e2_group)) or (is_metal(e2_group) and is_nonmetal(e1_group)):
        return "ionic", "Metal + nonmetal tends to form ionic bonds (simplified trend)."
    return "covalent", "Nonmetal + nonmetal tends to form covalent bonds (simplified trend)."

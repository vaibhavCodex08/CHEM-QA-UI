import re

def parse_oxidation_states(oxidation_str: str):
    """Parse oxidation states string like '-2, +1, +3, +6' into list of integers"""
    if not oxidation_str:
        return []
    
    # Remove spaces and split by comma
    states = oxidation_str.replace(" ", "").split(",")
    parsed_states = []
    
    for state in states:
        try:
            # Remove + sign and convert to int
            cleaned = state.replace("+", "")
            parsed_states.append(int(cleaned))
        except ValueError:
            continue
            
    return parsed_states

def common_valencies_for_group(group: int):
    """Group-based valency rules as fallback"""
    if group == 1:
        return [1]
    if group == 2:
        return [2]
    if group == 13:
        return [3]
    if group == 14:
        return [4, -4]
    if group == 15:
        return [3, 5, -3]
    if group == 16:
        return [2, -2, 4, 6]
    if group == 17:
        return [-1, 1, 3, 5, 7]
    if group == 18:
        return [0]
    return []

def enhanced_valency_for_element(element):
    """Get valency information from actual oxidation states or group rules"""
    symbol = element.get("symbol", "")
    oxidation_states = element.get("oxidation_states")
    
    if oxidation_states:
        # Use actual oxidation states from data
        parsed_states = parse_oxidation_states(oxidation_states)
        if parsed_states:
            # Common valencies are typically the most stable oxidation states
            common_vals = [abs(state) for state in parsed_states if state != 0]
            notes = f"Known oxidation states: {oxidation_states}. Group {element.get('group', 'unknown')}"
            return common_vals[:5], oxidation_states, notes  # Limit to 5 most common
    
    # Fallback to group-based rules
    group = element.get("group")
    vals = common_valencies_for_group(group) if group else []
    notes = f"Based on periodic group {group} (simplified rules)" if group else "Oxidation states vary"
    
    return vals, None, notes

def valency_for_element(element):
    """Backward compatibility function"""
    vals, _, notes = enhanced_valency_for_element(element)
    return vals, notes

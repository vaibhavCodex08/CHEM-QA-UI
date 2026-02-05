def find_reaction(reactions_data, query):
    """Find reactions matching the query"""
    try:
        query = query.lower().strip()
        
        # Get the reactions list from the data structure
        if isinstance(reactions_data, dict) and "reactions" in reactions_data:
            reactions_list = reactions_data["reactions"]
        elif isinstance(reactions_data, list):
            reactions_list = reactions_data
        else:
            print("Invalid reactions data structure")
            return []
        
        matched_reactions = []
        
        for reaction in reactions_list:
            # Safety check: ensure each reaction is a dictionary
            if not isinstance(reaction, dict):
                print(f"Skipping invalid reaction: {reaction}")
                continue
            
            # Safely get fields with defaults
            reaction_query = reaction.get("query", "").lower()
            reaction_notes = reaction.get("notes", "").lower()
            reaction_category = reaction.get("category", "").lower()
            reaction_equation = reaction.get("equation", "").lower()
            
            # Search across multiple fields
            if (query in reaction_query or 
                query in reaction_notes or 
                query in reaction_category or 
                query in reaction_equation or
                any(word in reaction_query for word in query.split())):
                matched_reactions.append(reaction)
        
        print(f"Found {len(matched_reactions)} matching reactions for '{query}'")
        return matched_reactions[:5]  # Return top 5 matches
        
    except Exception as e:
        print(f"Error in find_reaction: {e}")
        return []

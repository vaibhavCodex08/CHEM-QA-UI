def isomerism_for(compound: str):
    c = compound.strip().lower()
    if c in ["2-butene", "2 butene", "but-2-ene"]:
        return ["geometric (E/Z)"], "Double bond allows E/Z isomerism due to restricted rotation and different substituents."
    if c in ["lactic acid", "2-hydroxypropanoic acid"]:
        return ["optical (enantiomers)"], "Chiral center leads to optical activity."
    return ["structural or stereoisomerism (context-dependent)"], "Provide a more specific compound name to classify precisely."

def calculate_opportunity_score(volume, difficulty, is_visible):
    """
    Calculates the opportunity score (0.0 to 1.0).
    Factors:
    - volume (higher is better) -> normalize with log scale or ceiling. Let's cap at 10000 for normalization.
    - difficulty (0-100, lower is better)
    - domain_visible (False means gap = 1.0, True means gap = 0.2 to still allow improvement)
    """
    if volume is None:
        volume = 100
    if difficulty is None:
        difficulty = 50
        
    # Normalize volume (0 to 1), assuming 10,000+ is max value
    normalized_volume = min(volume / 10000.0, 1.0)
    
    # Normalize difficulty (0 to 1, inverted)
    inverted_difficulty = 1.0 - (difficulty / 100.0)
    
    # Visibility multiplier
    visibility_multiplier = 0.1 if is_visible else 1.0
    
    # Weighted sum: 60% volume, 40% ease of ranking, scaled by visibility gap
    base_score = (0.6 * normalized_volume) + (0.4 * inverted_difficulty)
    
    final_score = base_score * visibility_multiplier
    
    return min(max(final_score, 0.0), 1.0)

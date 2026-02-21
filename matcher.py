from models import WorkerProfile, Scheme
from typing import List

def calculate_relevance(profile: WorkerProfile, scheme: Scheme) -> float:
    score = 0
    
    # 1. State Matching (Critical)
    app_state = (scheme.applicable_state or "All").lower()
    prof_state = profile.state.lower()
    
    if app_state == prof_state:
        score += 40  # Direct state match
    elif app_state == "all":
        score += 20  # National scheme
    else:
        # Different state - very low relevance unless explicitly matching other criteria
        score -= 20
            
    # 2. Occupation Matching
    if profile.occupation_type:
        occ = profile.occupation_type.lower()
        # Common terms in blue-collar occupations
        keywords = {
            "construction": ["construction", "building", "mistri", "unskilled", "laborer", "worker"],
            "farm": ["farmer", "agriculture", "kisan", "crop", "farming", "rural"],
            "driver": ["driver", "transport", "auto", "taxi", "vehicle"],
            "domestic": ["domestic", "maid", "helper", "housework"],
            "worker": ["worker", "labor", "shramik", "unorganised"]
        }
        
        target_text = f"{(scheme.scheme_name or '').lower()} {(scheme.description or '').lower()} {(scheme.eligibility_criteria or '').lower()}"
        
        # Check direct match
        if occ in target_text:
            score += 30
        else:
            # Check keyword expansion
            for key, kws in keywords.items():
                if key in occ:
                    for kw in kws:
                        if kw in target_text:
                            score += 15
                            break
            
    # 3. Income & BPL
    elig_desc = f"{(scheme.eligibility_criteria or '').lower()} {(scheme.description or '').lower()}"
    if profile.bpl_status:
        if "bpl" in elig_desc or "poverty line" in elig_desc or "aay" in elig_desc or "poorest" in elig_desc:
            score += 25
            
    # 4. Migrant Worker
    if profile.is_migrant_worker:
        if "migrant" in elig_desc or "migration" in elig_desc or "inter-state" in elig_desc:
            score += 25
            
    # 5. Gender (if applicable)
    if profile.gender:
        gen = profile.gender.lower()
        if gen == "female" or gen == "women":
            if "women" in elig_desc or "female" in elig_desc or "girl" in elig_desc or "matru" in elig_desc:
                score += 30
        elif gen == "male":
            if "women" in elig_desc or "girl" in elig_desc:
                score -= 40 # Don't show female-only schemes to males prominently

    # 6. Rural/Urban context
    if profile.rural_or_urban:
        context = profile.rural_or_urban.lower()
        if context in elig_desc:
            score += 15

    return score

def match_schemes(profile: WorkerProfile, schemes: List[Scheme]) -> List[Scheme]:
    matched_results = []
    for scheme in schemes:
        score = calculate_relevance(profile, scheme)
        # Only include schemes with positive relevance
        if score > 0:
            scheme.relevance_score = score
            matched_results.append(scheme)
    
    # Sort by score descending
    sorted_schemes = sorted(matched_results, key=lambda x: x.relevance_score, reverse=True)
    
    # Return top 15
    return sorted_schemes[:15]

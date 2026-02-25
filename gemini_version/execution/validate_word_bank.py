import json
import re
from pathlib import Path

def load_json(filepath: str) -> dict:
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Missing required data file: {filepath}")
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def is_decodable(word: str, allowed_graphemes: list) -> bool:
    """
    Checks if a word is entirely decodable using only the allowed graphemes.
    Uses a greedy regex matching from longest to shortest graphemes to prevent 
    false positives (e.g. matching 's' and 'h' instead of 'sh').
    """
    if not word.strip():
        return True
        
    # Sort graphemes by length descending to match digraphs/trigraphs before single letters
    sorted_graphemes = sorted(allowed_graphemes, key=len, reverse=True)
    
    # Escape in case of weird characters (though they should all be alpha)
    escaped = [re.escape(g.lower()) for g in sorted_graphemes]
    
    # Must match purely from start to end
    pattern = f"^({'|'.join(escaped)})+$"
    
    return bool(re.match(pattern, word.lower()))

def validate_text(text: str, level: int, data_dir: str = "../data") -> list:
    """
    Validates that every word in the text is either decodable 
    at the given reading level or is on the permitted tricky words list.
    
    Returns a list of words that violated the phonics constraints.
    """
    base_dir = Path(data_dir)
    grapheme_path = base_dir / "graphemes_by_level.json"
    tricky_path = base_dir / "tricky_words_by_level.json"
    
    grapheme_data = load_json(grapheme_path)
    tricky_data = load_json(tricky_path)
    
    level_key = f"level_{level}"
    
    if level_key not in grapheme_data or level_key not in tricky_data:
        raise ValueError(f"Invalid level {level} specified.")
    
    # Accumulate all allowed graphemes up to this level
    if level == 1:
        allowed_graphemes = grapheme_data[level_key].get("graphemes", [])
    else:
        allowed_graphemes = grapheme_data[level_key].get("cumulative_graphemes", [])
        
    # Some levels might not define new cumulative graphemes directly if we rely on past levels 
    # (Though in our JSON we created "cumulative_graphemes" for all levels >= 2)
    # The dictionary currently has "cumulative_graphemes" for levels 2, but 3/4/5 might need combining
    # Let's handle building the cumulative array if it's missing just to be safe.
    if not allowed_graphemes:
        allowed_graphemes = []
        for l in range(1, level + 1):
            lk = f"level_{l}"
            if "graphemes" in grapheme_data[lk]:
                allowed_graphemes.extend(grapheme_data[lk]["graphemes"])
            if "new_graphemes" in grapheme_data[lk]:
                allowed_graphemes.extend(grapheme_data[lk]["new_graphemes"])
                
    # Remove duplicates
    allowed_graphemes = list(set(allowed_graphemes))
        
    # Get all cumulative tricky words
    allowed_tricky = tricky_data[level_key].get("cumulative", [])
    allowed_tricky_lower = {w.lower() for w in allowed_tricky}
    
    # Tokenize the text into words, stripping punctuation
    words = re.findall(r"\b[a-zA-Z-]+\b", text)
    
    violations = []
    
    for word in words:
        word_lower = word.lower()
        
        # 1. Check if it's a tricky word
        if word_lower in allowed_tricky_lower:
            continue
            
        # 2. Check if it's purely decodable via regex
        if not is_decodable(word_lower, allowed_graphemes):
            violations.append(word)
            
    # Deduplicate while preserving order of first appearance
    seen = set()
    unique_violations = []
    for v in violations:
        v_low = v.lower()
        if v_low not in seen:
            seen.add(v_low)
            unique_violations.append(v)
            
    return unique_violations

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python validate_word_bank.py <level_number> <text_to_validate>")
        sys.exit(1)
        
    level = int(sys.argv[1])
    text = sys.argv[2]
    
    violations = validate_text(text, level)
    print(json.dumps({"valid": len(violations) == 0, "violations": violations}, indent=2))

import os
import re
import json
import google.generativeai as genai

# Keyword-based scoring for Excel interview
QUESTION_KEYWORDS = {
    "basic": [
        {"concept": "SUM", "keywords": ["sum(", "add(", "sum "]},
        {"concept": "AutoFill", "keywords": ["autofill", "fill handle", "drag"]},
        {"concept": "Cell Reference", "keywords": ["relative", "absolute", "$"]},
    ],
    "intermediate": [
        {"concept": "VLOOKUP", "keywords": ["vlookup(", "vlookup ", "vlookup"]},
        {"concept": "INDEX/MATCH", "keywords": ["index(", "match(", "index match", "index/match"]},
        {"concept": "SUMIFS", "keywords": ["sumifs(", "sumif(", "sum if"]},
        {"concept": "XLOOKUP", "keywords": ["xlookup(", "xlookup "]},
    ],
    "advanced": [
        {"concept": "PivotTable", "keywords": ["pivot", "pivot table", "group by"]},
        {"concept": "Power Query", "keywords": ["power query", "get & transform", "m language"]},
        {"concept": "Array Formula", "keywords": ["arrayformula", "cse", "spill", "dynamic array", "se#"]},
    ],
}

def score_answer(answer: str, level: str = "basic"):
    """Rule-based scoring of answer based on keywords."""
    a = answer.lower()
    hits = []
    total = len(QUESTION_KEYWORDS.get(level, []))
    matched = 0

    for item in QUESTION_KEYWORDS.get(level, []):
        for kw in item['keywords']:
            if kw.lower() in a:
                matched += 1
                hits.append(item['concept'])
                break

    base = int((matched / total) * 70) if total else 0
    explanation = []

    if hits:
        explanation.append(f"Detected concepts: {', '.join(sorted(set(hits)))}.")
    else:
        explanation.append("No target concepts detected by heuristics.")

    # Bonus for answer length
    words = len(re.findall(r"\w+", answer))
    if words > 50:
        base += 10
        explanation.append("Answer length indicates detail (+10).")
    elif words > 20:
        base += 5
        explanation.append("Moderate detail (+5).")

    score = max(0, min(100, base))
    return score, " ".join(explanation)


def gemini_evaluate(answer: str, question: str, candidate_name: str = "Candidate"):
    """Optional Gemini AI evaluation. Requires GEMINI_API_KEY environment variable."""
    key = os.environ.get("127930687193")
    if not key:
        return None

    genai.configure(api_key=key)
    model = genai.GenerativeModel("gemini-1.5-flash")

    prompt = f"""
    You are an expert Excel interviewer.
    Question: "{question}"
    Candidate's answer: "{answer}"

    Provide a JSON response with:
    - "score": integer from 0 to 100
    - "rationale": 2-3 sentence explanation
    - "recommendations": a list of 2 bullet recommendations
    """

    try:
        response = model.generate_content(prompt)
        text = response.text.strip()
        json_match = re.search(r"\{.*?\}", text, re.S)
        if json_match:
            return json.loads(json_match.group(0))
        return None
    except Exception as e:
        print("Gemini error:", e)
        return None

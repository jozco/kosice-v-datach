import os
import json
from flask import Flask, render_template, jsonify, request

try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None

app = Flask(__name__)

# Initialize GenAI client safely if GEMINI_API_KEY is present
client = None
if genai and os.environ.get("GEMINI_API_KEY"):
    try:
        client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    except Exception as e:
        print(f"Failed to initialize GenAI client: {e}")

# Load datasets from data/ directory
def load_json_file(filename):
    filepath = os.path.join(os.path.dirname(__file__), 'data', filename)
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

MIESTA_KOSICE = load_json_file('miesta.json')
HISTORICKE_VRSTVY = load_json_file('historicke_vrstvy.json')

# Dataset historického vývoja počtu obyvateľov Košíc (1850 - súčasnosť)
VYVOJ_OBYVATELSTVA = [
    {"rok": 1850, "obyvatelov": 15800},
    {"rok": 1880, "obyvatelov": 26097},
    {"rok": 1900, "obyvatelov": 40117},
    {"rok": 1921, "obyvatelov": 52898},
    {"rok": 1950, "obyvatelov": 60734},
    {"rok": 1970, "obyvatelov": 128363},
    {"rok": 1980, "obyvatelov": 202868},
    {"rok": 1991, "obyvatelov": 235143},
    {"rok": 2001, "obyvatelov": 236093},
    {"rok": 2011, "obyvatelov": 240443},
    {"rok": 2021, "obyvatelov": 229040},
    {"rok": 2024, "obyvatelov": 228000},
    {"rok": 2026, "obyvatelov": 228500}
]

@app.route('/')
def index():
    return render_template('index.html', mesta=MIESTA_KOSICE, obyvatelstvo=VYVOJ_OBYVATELSTVA)

@app.route('/api/mesta')
def api_mesta():
    return jsonify(MIESTA_KOSICE)

@app.route('/api/obyvatelstvo')
def api_obyvatelstvo():
    return jsonify(VYVOJ_OBYVATELSTVA)

@app.route('/api/vrstvy')
def api_vrstvy():
    return jsonify(HISTORICKE_VRSTVY)

@app.route('/api/chat', methods=['POST'])
def api_chat():
    if not client:
        return jsonify({
            "response": "AI sprievodca momentálne nie je k dispozícii, pretože na serveri nie je nastavená premenná prostredia GEMINI_API_KEY.",
            "focus_nazov": None
        })
    
    data = request.get_json() or {}
    user_question = data.get("question", "").strip()
    current_year = data.get("rok", 2026)
    
    if not user_question:
        return jsonify({"response": "Prosím, položte otázku o Košiciach.", "focus_nazov": None})
    
    # Build context from MIESTA_KOSICE
    miesta_summary = "\n".join([f"- {m['nazov']} (Vznik: {m['rok_vzniku']}, Kategória: {m['kategoria']}): {m['zaujimavy_fakt']}" for m in MIESTA_KOSICE])
    
    prompt = f"""
    Používateľ sa pýta na Košice. Aktuálny rok na časovej osi používateľa je {current_year}.
    Tu je zoznam kľúčových miest a pamiatok v Košiciach dostupných v databáze:
    {miesta_summary}
    
    Otázka používateľa: {user_question}
    
    Odpovedz stručne, pútavo a vecne v slovenskom jazyku ako odborný historický a turistický sprievodca Košicami. Ak v odpovedi odporúčaš alebo spomínaš konkrétne miesto z vyššie uvedeného zoznamu, uveď jeho presný názov.
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-3.5-flash-lite',
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction="Si AI sprievodca mestom Košice. Poskytuješ zaujímavé, presné a pútavé odpovede v slovenčine.",
                temperature=0.7,
            )
        )
        answer_text = response.text if response and response.text else "Ospravedlňujem sa, nepodarilo sa vygenerovať odpoveď."
        
        focus_nazov = None
        for m in MIESTA_KOSICE:
            if m["nazov"].lower() in answer_text.lower():
                focus_nazov = m["nazov"]
                break
                
        return jsonify({
            "response": answer_text,
            "focus_nazov": focus_nazov
        })
    except Exception as e:
        return jsonify({
            "response": f"Chyba pri komunikácii s AI sprievodcom: {str(e)}",
            "focus_nazov": None
        })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

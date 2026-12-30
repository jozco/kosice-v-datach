import os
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

# Dataset 20 významných miest v Košiciach (Pamiatky, Priemysel, Sídliská, Šport a kultúra)
MIESTA_KOSICE = [
    {
        "id": 1,
        "nazov": "Dóm sv. Alžbety",
        "lat": 48.7164,
        "lon": 21.2611,
        "rok_vzniku": 1378,
        "kategoria": "Pamiatky",
        "zaujimavy_fakt": "Najväčší gotický kostol na Slovensku a najvýchodnejšia gotická katedrála v Európe."
    },
    {
        "id": 2,
        "nazov": "Kaplnka sv. Michala",
        "lat": 48.7169,
        "lon": 21.2608,
        "rok_vzniku": 1320,
        "kategoria": "Pamiatky",
        "zaujimavy_fakt": "Druhá najvýznamnejšia gotická sakrálna stavba v historickom centre Košíc pri Dóme."
    },
    {
        "id": 3,
        "nazov": "Urbanova veža",
        "lat": 48.7167,
        "lon": 21.2618,
        "rok_vzniku": 1380,
        "kategoria": "Pamiatky",
        "zaujimavy_fakt": "Samostatne stojaca gotická zvonica s gotickou zvonohrou a vzácnym pôvodným zvonom Urban."
    },
    {
        "id": 4,
        "nazov": "Jakabov palác",
        "lat": 48.7183,
        "lon": 21.2658,
        "rok_vzniku": 1899,
        "kategoria": "Pamiatky",
        "zaujimavy_fakt": "Postavený v eklektickom štýle, pričom na jeho stavbu boli použité architektonické prvky z rozobratého Dómu."
    },
    {
        "id": 5,
        "nazov": "Miklušova väznica",
        "lat": 48.7212,
        "lon": 21.2585,
        "rok_vzniku": 1450,
        "kategoria": "Pamiatky",
        "zaujimavy_fakt": "Historický komplex dvoch gotických meštianskych domov prepojených na mestskú väznicu a mučiareň."
    },
    {
        "id": 6,
        "nazov": "Košický hrad (Hradová)",
        "lat": 48.7523,
        "lon": 21.2395,
        "rok_vzniku": 1300,
        "kategoria": "Pamiatky",
        "zaujimavy_fakt": "Zvyšky stredovekého kráľovského hradu na severnom okraji mesta s vyhliadkovou vežou."
    },
    {
        "id": 7,
        "nazov": "U.S. Steel Košice (VSŽ)",
        "lat": 48.5833,
        "lon": 21.1833,
        "rok_vzniku": 1965,
        "kategoria": "Priemysel",
        "zaujimavy_fakt": "Najväčší výrobca ocele na Slovensku a kľúčový priemyselný zamestnávateľ v regióne."
    },
    {
        "id": 8,
        "nazov": "Tepláreň Košice (TEHO)",
        "lat": 48.7050,
        "lon": 21.2820,
        "rok_vzniku": 1968,
        "kategoria": "Priemysel",
        "zaujimavy_fakt": "Zabezpečuje dodávky tepla pre celé mesto a patrí k dominantám priemyselnej infraštruktúry."
    },
    {
        "id": 9,
        "nazov": "Slovenské magnezitové závody",
        "lat": 48.7410,
        "lon": 21.2290,
        "rok_vzniku": 1907,
        "kategoria": "Priemysel",
        "zaujimavy_fakt": "Tradičný priemyselný podnik zameraný na ťažbu a spracovanie magnezitu v Ťahanovciach."
    },
    {
        "id": 10,
        "nazov": "Košický cukrovar (historický areál)",
        "lat": 48.7240,
        "lon": 21.2720,
        "rok_vzniku": 1851,
        "kategoria": "Priemysel",
        "zaujimavy_fakt": "Jeden z najvýznamnejších potravinárskych priemyselných podnikov v 19. storočí v Košiciach."
    },
    {
        "id": 11,
        "nazov": "Sídlisko Terasa (Západ)",
        "lat": 48.7080,
        "lon": 21.2250,
        "rok_vzniku": 1962,
        "kategoria": "Sídliská",
        "zaujimavy_fakt": "Jedno z najstarších a najväčších moderných sídlisk v Košiciach, oficiálne nazývané Mestská časť Západ."
    },
    {
        "id": 12,
        "nazov": "Sídlisko Dargovských hrdinov (Furča)",
        "lat": 48.7300,
        "lon": 21.2850,
        "rok_vzniku": 1976,
        "kategoria": "Sídliská",
        "zaujimavy_fakt": "Rozsiahle sídlisko vybudované na východnom svahu nad mestom, pomenované po bojoch v Dargovskom priesmyku."
    },
    {
        "id": 13,
        "nazov": "Sídlisko KVP",
        "lat": 48.7080,
        "lon": 21.2050,
        "rok_vzniku": 1980,
        "kategoria": "Sídliská",
        "zaujimavy_fakt": "Pomenované na počesť Košického vládneho programu, typické panelovou zástavbou na západnom vyvýšení."
    },
    {
        "id": 14,
        "nazov": "Sídlisko Ťahanovce",
        "lat": 48.7500,
        "lon": 21.2550,
        "rok_vzniku": 1985,
        "kategoria": "Sídliská",
        "zaujimavy_fakt": "Najmladšie a najkompaktnejšie veľké sídlisko v Košiciach na severe mesta."
    },
    {
        "id": 15,
        "nazov": "Štátne divadlo Košice",
        "lat": 48.7202,
        "lon": 21.2580,
        "rok_vzniku": 1899,
        "kategoria": "Šport a kultúra",
        "zaujimavy_fakt": "Monumentálna neobaroková budova v historickom centre s bohatou činohernou, opernou a baletnou tradíciou."
    },
    {
        "id": 16,
        "nazov": "Východoslovenské múzeum",
        "lat": 48.7231,
        "lon": 21.2536,
        "rok_vzniku": 1872,
        "kategoria": "Šport a kultúra",
        "zaujimavy_fakt": "Jedno z najstarších múzeí na Slovensku, ktoré opatruje svetoznámy Košický zlatý poklad."
    },
    {
        "id": 17,
        "nazov": "Steel Aréna",
        "lat": 48.7105,
        "lon": 21.2440,
        "rok_vzniku": 2006,
        "kategoria": "Šport a kultúra",
        "zaujimavy_fakt": "Moderný multifunkčný štadión, domovský stánok úspešného hokejového klubu HC Košice."
    },
    {
        "id": 18,
        "nazov": "Tabačka Kulturfabrik",
        "lat": 48.7265,
        "lon": 21.2645,
        "rok_vzniku": 2009,
        "kategoria": "Šport a kultúra",
        "zaujimavy_fakt": "Nezávislé kultúrne centrum a kreatívny hub sídliaci v priestoroch bývalej tabakovej továrni."
    },
    {
        "id": 19,
        "nazov": "Kasárne/Kulturpark",
        "lat": 48.7118,
        "lon": 21.2672,
        "rok_vzniku": 2013,
        "kategoria": "Šport a kultúra",
        "zaujimavy_fakt": "Vznikol komplexnou premenou bývalých vojenských kasární v rámci projektu EHMK 2013."
    },
    {
        "id": 20,
        "nazov": "Košická futbalová aréna (KFA)",
        "lat": 48.6940,
        "lon": 21.2910,
        "rok_vzniku": 2021,
        "kategoria": "Šport a kultúra",
        "zaujimavy_fakt": "Moderný futbalový štadión spĺňajúci najprísnejšie medzinárodné kritériá UEFA."
    }
]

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

@app.route('/api/chat', methods=['POST'])
def api_chat():
    if not client:
        return jsonify({
            "response": "AI sprievodca momentálne nie je k dispozícii, pretože na serveri nie je nastavená premenná prostredia GEMINI_API_KEY.",
            "focus_nazov": None
        })
    
    data = request.get_json() or {}
    user_question = data.get("question", "").strip()
    current_year = data.get("rok", 2024)
    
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
        
        # Detect if any known place name is mentioned in the answer text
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

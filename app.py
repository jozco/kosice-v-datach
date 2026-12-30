from flask import Flask, render_template, jsonify

app = Flask(__name__)

# Dataset 8 významných historických a kultúrnych bodov v Košiciach
MIESTA_KOSICE = [
    {
        "id": 1,
        "nazov": "Dóm sv. Alžbety",
        "lat": 48.7164,
        "lon": 21.2611,
        "rok_vzniku": 1378,
        "kategoria": "História",
        "zaujimavy_fakt": "Najväčší gotický kostol na Slovensku a najvýchodnejšia gotická katedrála v Európe."
    },
    {
        "id": 2,
        "nazov": "Východoslovenské múzeum",
        "lat": 48.7231,
        "lon": 21.2536,
        "rok_vzniku": 1872,
        "kategoria": "Kultura",
        "zaujimavy_fakt": "Jedno z najstarších múzeí na Slovensku, ktoré opatruje svetoznámy Košický zlatý poklad."
    },
    {
        "id": 3,
        "nazov": "Jakabov palác",
        "lat": 48.7183,
        "lon": 21.2658,
        "rok_vzniku": 1899,
        "kategoria": "História",
        "zaujimavy_fakt": "Postavený v eklektickom štýle, pričom na jeho stavbu boli použité architektonické prvky a materiály z rozobratého Dómu sv. Alžbety."
    },
    {
        "id": 4,
        "nazov": "Štátne divadlo Košice",
        "lat": 48.7202,
        "lon": 21.2580,
        "rok_vzniku": 1899,
        "kategoria": "Kultura",
        "zaujimavy_fakt": "Monumentálna neobaroková budova v historickom centre s nádherným stropom a bohatou divadelnou tradíciou."
    },
    {
        "id": 5,
        "nazov": "Spievajúca fontána",
        "lat": 48.7170,
        "lon": 21.2595,
        "rok_vzniku": 1986,
        "kategoria": "Kultura",
        "zaujimavy_fakt": "Nachádza sa medzi Dómom a Divadlom, jej vodné trysky tancujú v rytme klasickej či modernej hudby."
    },
    {
        "id": 6,
        "nazov": "Steel Aréna",
        "lat": 48.7105,
        "lon": 21.2440,
        "rok_vzniku": 2006,
        "kategoria": "Šport",
        "zaujimavy_fakt": "Moderný multifunkčný štadión pomenovaný po generálnom partnerovi, domovský stánok úspešného hokejového klubu HC Košice."
    },
    {
        "id": 7,
        "nazov": "Tabačka Kulturfabrik",
        "lat": 48.7265,
        "lon": 21.2645,
        "rok_vzniku": 2009,
        "kategoria": "Kultura",
        "zaujimavy_fakt": "Nezávislé kultúrne centrum a kreatívny hub sídliaci v priestoroch bývalej historickej tabakovej továrni."
    },
    {
        "id": 8,
        "nazov": "Kasárne/Kulturpark",
        "lat": 48.7118,
        "lon": 21.2672,
        "rok_vzniku": 2013,
        "kategoria": "Kultura",
        "zaujimavy_fakt": "Vznikol komplexnou premenou bývalých vojenských kasární v rámci projektu Košice – Európske hlavní mesto kultúry 2013."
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
    {"rok": 2024, "obyvatelov": 228000}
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

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

import streamlit as st
import requests
import statistics
import math
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from collections import defaultdict
from urllib.parse import quote
import time
import pytz

st.set_page_config(page_title="⚽ Napi Foci Tipp", page_icon="⚽", layout="wide")

st.markdown("""
<style>
.stApp { background-color: #000000; color: #e2e8f0; font-family: 'Segoe UI', sans-serif; }
h1, h2, h3 { color: #ffffff; font-weight: 800; }
.modern-card { background: #111111; border: 1px solid #333333; border-radius: 16px; padding: 20px; margin-bottom: 20px; box-shadow: 0 10px 25px rgba(0,0,0,0.8); }
.top-card { border-left: 6px solid #3b82f6; }
.szimulalt-card { border-left: 6px solid #eab308; }
.figyelo-card { border-left: 6px solid #94a3b8; }
.top3-card { background: linear-gradient(145deg, #111111, #1a1a1a); border: 2px solid #10b981; border-left: 8px solid #10b981; box-shadow: 0 0 20px rgba(16, 185, 129, 0.2); margin-bottom: 25px; }
@keyframes pulse-green { 0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); } 70% { box-shadow: 0 0 0 10px rgba(16, 185, 129, 0); } 100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); } }
.live-match { animation: pulse-green 1.5s infinite; }
.top3-header-title { font-size: 1.8rem; font-weight: 900; color: #10b981; text-transform: uppercase; text-align: center; margin-bottom: 25px; padding: 15px; background: rgba(16, 185, 129, 0.1); border-radius: 12px; border: 1px solid #10b981; }
.top-card-header { display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 1px solid #333333; padding-bottom: 12px; margin-bottom: 15px; }
.top-card-title { font-size: 1.4rem; font-weight: 900; color: #ffffff; }
.top-card-percent { font-size: 1.8rem; font-weight: 900; color: #10b981; }
.section-header { font-size: 1.5rem; font-weight: 800; text-transform: uppercase; margin-top: 40px; margin-bottom: 20px; padding: 10px; border-radius: 8px; display: inline-block; }
.section-real { color: #3b82f6; border-bottom: 3px solid #3b82f6; }
.section-sim { color: #eab308; border-bottom: 3px solid #eab308; }
.section-future { color: #a855f7; border-bottom: 3px solid #a855f7; }
.section-figyelo { color: #94a3b8; border-bottom: 3px solid #94a3b8; }
.badge { background: #3b82f6; color: white; padding: 4px 10px; border-radius: 20px; font-size: 0.8rem; font-weight: bold; text-transform: uppercase; }
.data-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-top: 15px; }
.data-item { background: #1a1a1a; padding: 10px; border-radius: 8px; border: 1px solid #222222; }
.data-label { font-size: 0.85rem; color: #94a3b8; text-transform: uppercase; font-weight: bold; }
.data-value { font-size: 1.2rem; font-weight: bold; color: #ffffff; }
.warn-box { background: rgba(234, 179, 8, 0.1); border: 1px solid #eab308; color: #fef08a; padding: 15px; border-radius: 10px; margin-bottom: 20px; font-weight: 600; }
.draw-warning { background: rgba(148, 163, 184, 0.2); border-left: 4px solid #94a3b8; padding: 8px; margin-top: 10px; border-radius: 4px; font-size: 0.85rem; color: #cbd5e1; }
.weather-icon { font-size: 1rem; color: #cbd5e1; margin-left: 10px; }
.main-tip-box { background: rgba(59, 130, 246, 0.15); border: 2px solid #3b82f6; border-radius: 12px; padding: 15px; margin: 15px 0; text-align: center; }
.main-tip-label { font-size: 0.9rem; color: #94a3b8; text-transform: uppercase; font-weight: bold; letter-spacing: 1px; }
.main-tip-text { font-size: 1.6rem; font-weight: 900; color: #ffffff; margin: 8px 0; }
.main-tip-stats { font-size: 1.1rem; color: #e2e8f0; font-weight: bold; }
.market-grid { display: grid; grid-template-columns: 1fr; gap: 8px; margin-top: 12px; padding-top: 12px; border-top: 1px dashed #333333; }
.market-item { background: #1a1a1a; padding: 10px 14px; border-radius: 8px; font-size: 1.05rem; display: flex; justify-content: space-between; align-items: center; border-left: 3px solid #3b82f6; }
.market-name { color: #e2e8f0; font-weight: bold; }
.market-value { color: #60a5fa; font-weight: bold; font-size: 1.05rem; }
</style>
""", unsafe_allow_html=True)
st.markdown("<h1>⚽ Napi Foci Tipp – Prémium Modell</h1>", unsafe_allow_html=True)

TOP_KUSZOB=0.80
BIZTOS_KUSZOB=0.76
FIGYELO_KUSZOB=0.72
MIN_IRODAK=2; MIN_ODDS=1.15; MAX_ODDS=1.90; MAX_ODDS_SPREAD=5.00; MAX_FAVORIT=3.50
KELLY_FRAKCIO=0.25; BANKROLL=1500; W_PIAC=0.55; W_STAT=0.45
POISSON_MECCS_SZAM=100
MIN_EGYEZES=0.12
MAX_NAPI_TIPP=3

LIGAK=["soccer_epl", "soccer_spain_la_liga", "soccer_italy_serie_a", "soccer_germany_bundesliga", "soccer_france_ligue_one"]
FD_LIGAK={"soccer_epl": "PL", "soccer_spain_la_liga": "PD", "soccer_italy_serie_a": "SA", "soccer_germany_bundesliga": "BL1", "soccer_france_ligue_one": "FL1"}
KUPAS_KULCSSZAVAK=['cup', 'copa', 'kupa', 'trophy', 'playoff', 'play-off', 'clausura', 'apertura', 'qualification', 'knockout', 'round of', 'supercopa']
TZ=ZoneInfo("Europe/Budapest")

CSAPAT_VAROS = {
    "Manchester United": "Manchester", "Manchester City": "Manchester", "Liverpool": "Liverpool",
    "Arsenal": "London", "Chelsea": "London", "Tottenham Hotspur": "London", "West Ham United": "London",
    "Newcastle United": "Newcastle", "Aston Villa": "Birmingham", "Everton": "Liverpool",
    "Brighton and Hove Albion": "Brighton", "Wolverhampton Wanderers": "Wolverhampton",
    "Nottingham Forest": "Nottingham", "Leicester City": "Leicester", "Southampton": "Southampton",
    "Crystal Palace": "London", "Fulham": "London", "Brentford": "London", "Bournemouth": "Bournemouth",
    "Real Madrid": "Madrid", "Atletico Madrid": "Madrid", "Barcelona": "Barcelona",
    "Sevilla": "Sevilla", "Valencia": "Valencia", "Real Betis": "Sevilla", "Villarreal": "Villarreal",
    "Athletic Club": "Bilbao", "Real Sociedad": "San Sebastian", "Celta Vigo": "Vigo",
    "Juventus": "Turin", "Inter": "Milan", "AC Milan": "Milan", "Napoli": "Naples",
    "Roma": "Rome", "Lazio": "Rome", "Fiorentina": "Florence", "Atalanta": "Bergamo",
    "Bayern Munich": "Munich", "Borussia Dortmund": "Dortmund", "RB Leipzig": "Leipzig",
    "Bayer Leverkusen": "Leverkusen", "Eintracht Frankfurt": "Frankfurt", "VfB Stuttgart": "Stuttgart",
    "Paris Saint Germain": "Paris", "Olympique Marseille": "Marseille", "Olympique Lyonnais": "Lyon",
    "Monaco": "Monaco", "Lille": "Lille", "Nice": "Nice",
}

CSAPAT_ALIAS = {
    "Manchester United": "Manchester Utd", "Brighton and Hove Albion": "Brighton & Hove Albion",
    "Atletico Madrid": "Atlético de Madrid", "Celta Vigo": "Celta de Vigo",
    "Inter": "Inter Milan", "Roma": "AS Roma", "Bayern Munich": "FC Bayern München",
    "Bayer Leverkusen": "Bayer 04 Leverkusen", "Paris Saint Germain": "Paris Saint-Germain",
    "Olympique Marseille": "Olympique de Marseille", "Monaco": "AS Monaco",
    "Real Betis": "Real Betis Balompié", "Real Sociedad": "Real Sociedad de Fútbol",
    "Sevilla": "Sevilla FC", "Valencia": "Valencia CF", "Villarreal": "Villarreal CF",
    "Celta Vigo": "RC Celta de Vigo", "Athletic Club": "Athletic Club Bilbao",
}

try: ODDS_KEY=st.secrets["ODDS_API_KEY"]
except Exception: st.error("❌ ODDS_API_KEY hiányzik a secrets-ből."); st.stop()
try: FD_KEY=st.secrets["FOOTBALL_DATA_KEY"]
except Exception: FD_KEY=None

@st.cache_data(ttl=1800, show_spinner=False)
def leker_liga(liga):
    most_hu=datetime.now(TZ)
    kezdo_hu=most_hu.replace(hour=0, minute=0, second=0, microsecond=0)
    kezdo=kezdo_hu.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ")
    veg=(most_hu+timedelta(days=7)).astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT23:59:59Z")
    url=f"https://api.the-odds-api.com/v4/sports/{liga}/odds/?apiKey={ODDS_KEY}&regions=eu,uk&markets=h2h&oddsFormat=decimal&commenceTimeFrom={kezdo}&commenceTimeTo={veg}"
    try:
        r=requests.get(url, timeout=20); kvota=r.headers.get("x-requests-remaining", "?")
        if r.status_code in [401, 429]: return [], kvota
        r.raise_for_status(); return r.json(), kvota
    except Exception: return [], "?"

@st.cache_data(ttl=1800, show_spinner=False)
def leker_osszes_odds():
    osszes, kvota=[], "?"
    for liga in LIGAK:
        adat, kvota=leker_liga(liga)
        if isinstance(adat, list): osszes.extend(adat)
        time.sleep(0.2)
    return osszes, kvota

@st.cache_data(ttl=3600, show_spinner=False)
def leker_csapat_meccsek(fd_liga):
    if not FD_KEY: return []
    url=f"https://api.football-data.org/v4/competitions/{fd_liga}/matches?status=FINISHED"
    try:
        r=requests.get(url, headers={"X-Auth-Token": FD_KEY}, timeout=20)
        if r.status_code != 200: return []
        return r.json().get("matches", [])[-POISSON_MECCS_SZAM:]
    except Exception: return []

@st.cache_data(ttl=3600, show_spinner=False)
def epit_erősség():
    ero, liga_atlag={}, {}
    fd_diag={}
    for odds_kulcs, fd_kulcs in FD_LIGAK.items():
        meccsek=leker_csapat_meccsek(fd_kulcs)
        fd_diag[odds_kulcs]=len(meccsek)
        if not meccsek: continue
        golt_rugott, golt_kapott=defaultdict(list), defaultdict(list)
        feldolgozott=0
        for m in meccsek:
            if m.get("status") != "FINISHED": continue
            ft=m.get("score", {}).get("fullTime", {}); hg, ag=ft.get("home"), ft.get("away")
            if hg is None or ag is None: continue
            hazai, vendeg=m["homeTeam"]["name"], m["awayTeam"]["name"]
            golt_rugott[hazai].append(hg); golt_kapott[hazai].append(ag)
            golt_rugott[vendeg].append(ag); golt_kapott[vendeg].append(hg)
            feldolgozott += 1
        if not golt_rugott or feldolgozott == 0: continue
        osszes_gol=sum(sum(v) for v in golt_rugott.values())
        liga_csapat_atlag=(osszes_gol/feldolgozott)/2
        liga_atlag[odds_kulcs]=liga_csapat_atlag
        ero[odds_kulcs]={}
        for csapat in golt_rugott:
            rugott, kapott=golt_rugott[csapat], golt_kapott[csapat]
            if len(rugott) < 3: continue
            att=(sum(rugott)/len(rugott))/liga_csapat_atlag if liga_csapat_atlag > 0 else 1.0
            deff=(sum(kapott)/len(kapott))/liga_csapat_atlag if liga_csapat_atlag > 0 else 1.0
            ero[odds_kulcs][csapat]=(att, deff)
    return ero, liga_atlag, fd_diag

def poisson_pmf(k, lam):
    if lam <= 0: return 1.0 if k == 0 else 0.0
    return math.exp(-lam)*(lam**k)/math.factorial(k)

def poisson_osszes_piac(lambda_h, lambda_v, max_gol=10):
    p_h=p_d=p_v=0.0
    gol_osszes_dist = defaultdict(float)
    for i in range(max_gol+1):
        ph = poisson_pmf(i, lambda_h)
        for j in range(max_gol+1):
            p = ph * poisson_pmf(j, lambda_v)
            gol_osszes_dist[i+j] += p
            if i > j: p_h+=p
            elif i == j: p_d+=p
            else: p_v+=p
    p_1x = p_h + p_d
    p_x2 = p_v + p_d
    p_12 = p_h + p_v
    under_15 = sum(gol_osszes_dist[g] for g in range(0, 2))
    over_15 = 1.0 - under_15
    under_25 = sum(gol_osszes_dist[g] for g in range(0, 3))
    over_25 = 1.0 - under_25
    under_35 = sum(gol_osszes_dist[g] for g in range(0, 4))
    over_35 = 1.0 - under_35
    p_hazai_0 = poisson_pmf(0, lambda_h)
    p_vendeg_0 = poisson_pmf(0, lambda_v)
    btts = (1.0 - p_hazai_0) * (1.0 - p_vendeg_0)
    btts_no = 1.0 - btts
    piacok = {
        "1X": p_1x, "X2": p_x2, "12": p_12,
        "Over 1.5": over_15, "Under 1.5": under_15,
        "Over 2.5": over_25, "Under 2.5": under_25,
        "Over 3.5": over_35, "Under 3.5": under_35,
        "BTTS": btts, "BTTS No": btts_no,
    }
    return {"p_h": p_h, "p_d": p_d, "p_v": p_v, "p_1x": p_1x, "p_x2": p_x2,
            "lambda_h": lambda_h, "lambda_v": lambda_v, "piacok": piacok}

def statisztikai_eselyek(meccs, ero, liga_atlag):
    liga=meccs.get("sport_key")
    if liga not in ero: return None
    hazai, vendeg=meccs.get("home_team"), meccs.get("away_team")

    def find_team(name, team_dict):
        if name in team_dict: return name
        alias = CSAPAT_ALIAS.get(name)
        if alias and alias in team_dict: return alias
        first_word = name.split()[0].lower()
        for team in team_dict:
            if first_word in team.lower() or team.lower() in name.lower():
                return team
        return None

    hazai_fd = find_team(hazai, ero[liga])
    vendeg_fd = find_team(vendeg, ero[liga])
    if not hazai_fd or not vendeg_fd: return None

    att_h, def_h=ero[liga][hazai_fd]; att_v, def_v=ero[liga][vendeg_fd]; atlag=liga_atlag.get(liga)
    if not atlag or atlag <= 0: return None
    lambda_h=max(0.2, min(att_h*def_v*atlag*1.15, 4.0))
    lambda_v=max(0.2, min(att_v*def_h*atlag*0.95, 4.0))
    return poisson_osszes_piac(lambda_h, lambda_v)

def szimulalt_poisson(piac):
    p_h, p_d, p_v=piac["p_h"], piac["p_d"], piac["p_v"]; ossz_gol=2.7
    if p_h+p_v > 0: arany=p_h/(p_h+p_v); lambda_h=ossz_gol*arany*1.1; lambda_v=ossz_gol*(1-arany)*0.9
    else: lambda_h, lambda_v=1.35, 1.35
    lambda_h=max(0.2, min(lambda_h, 4.0)); lambda_v=max(0.2, min(lambda_v, 4.0))
    res = poisson_osszes_piac(lambda_h, lambda_v)
    res["szimulalt"] = True
    return res

def piaci_eselyek(meccs):
    hazai, vendeg, dontetlen=[], [], []
    for iroda in meccs.get("bookmakers", []):
        for market in iroda.get("markets", []):
            if market.get("key") != "h2h": continue
            for o in market.get("outcomes", []):
                ar=o.get("price")
                if not isinstance(ar, (int, float)) or ar <= 1.0: continue
                nev=o.get("name")
                if nev == meccs.get("home_team"): hazai.append(ar)
                elif nev == meccs.get("away_team"): vendeg.append(ar)
                elif nev and nev.lower() in ("draw", "döntetlen", "x"): dontetlen.append(ar)
    if len(hazai) < MIN_IRODAK or len(vendeg) < MIN_IRODAK or len(dontetlen) < MIN_IRODAK: return None, "keves_iroda"
    if max(hazai)-min(hazai) > MAX_ODDS_SPREAD or max(vendeg)-min(vendeg) > MAX_ODDS_SPREAD: return None, "nagy_szoras"
    mh, mv, md=statistics.median(hazai), statistics.median(vendeg), statistics.median(dontetlen)
    if min(mh, mv) > MAX_FAVORIT: return None, "nagy_favorit"
    ih, iv, idd=1/mh, 1/mv, 1/md; osszeg=ih+iv+idd
    return {"p_h": ih/osszeg, "p_v": iv/osszeg, "p_d": idd/osszeg, "p_1x": (ih+idd)/osszeg, "p_x2": (iv+idd)/osszeg, "mh": mh, "mv": mv, "md": md, "margin": osszeg-1}, None

def kombinalt_esely(piac, stat):
    if stat is None: return piac, "csak_piac"
    return {
        "p_1x": W_PIAC*piac["p_1x"]+W_STAT*stat["p_1x"],
        "p_x2": W_PIAC*piac["p_x2"]+W_STAT*stat["p_x2"],
        "piac_1x": piac["p_1x"], "piac_x2": piac["p_x2"],
        "stat_1x": stat["p_1x"], "stat_x2": stat["p_x2"],
        "lambda_h": stat.get("lambda_h", 1.5), "lambda_v": stat.get("lambda_v", 1.5),
        "piacok": stat.get("piacok", {}),
    }, "kombinált"

def egyezik(piac_p, stat_p, kuszob=MIN_EGYEZES):
    if stat_p is None: return False
    return abs(piac_p-stat_p) <= kuszob

def kelly_tet(p, odds, bankroll=BANKROLL, frakcio=KELLY_FRAKCIO):
    if odds <= 1.0 or odds > 100 or p <= 0 or p >= 1: return 0
    b=odds-1; f=(p*b-(1-p))/b
    return round(bankroll*f*frakcio, 0) if f > 0 else 0

def ido_format(iso_str):
    try:
        dt=datetime.fromisoformat(iso_str.replace("Z", "+00:00")); return dt.astimezone(TZ).strftime("%m.%d %H:%M")
    except Exception: return "?"

def kieseses_meccs_e(sport_title):
    if not sport_title: return False
    return any(kulcsszo in sport_title.lower() for kulcsszo in KUPAS_KULCSSZAVAK)

def feldolgoz(meccsek, ero, liga_atlag):
    premium_tippek, szimulalt_tippek, figyelo=[], [], []
    diag=defaultdict(int)
    liga_diag=defaultdict(lambda: {"valos": 0, "szimulalt": 0})
    for m in meccsek:
        piac, hiba=piaci_eselyek(m)
        if piac is None: diag[hiba]+=1; continue
        stat=statisztikai_eselyek(m, ero, liga_atlag); is_szimulalt=False
        if stat is None:
            diag["szimulalt_statisztika"]+=1; stat=szimulalt_poisson(piac); is_szimulalt=True
            liga_diag[m.get("sport_key", "?")]["szimulalt"] += 1
        else:
            diag["valos_statisztika"]+=1
            liga_diag[m.get("sport_key", "?")]["valos"] += 1
        komb, mod=kombinalt_esely(piac, stat)
        is_kieseses=kieseses_meccs_e(m.get("sport_title", ""))
        opciok=[
            ("1X", f"{m['home_team']} vagy döntetlen (1X)", komb["p_1x"], komb.get("piac_1x"), komb.get("stat_1x")),
            ("X2", f"{m['away_team']} vagy döntetlen (X2)", komb["p_x2"], komb.get("piac_x2"), komb.get("stat_x2")),
        ]
        legjobb=None
        for kod, nev, p, p_piac, p_stat in opciok:
            odds=1/p if p > 0 else 999
            if not (MIN_ODDS <= odds <= MAX_ODDS): diag["rossz_odds"]+=1; continue
            if not is_szimulalt:
                if not egyezik(p_piac, p_stat): diag["modellek_nem_egyeznek"]+=1; continue
            if legjobb is None or p > legjobb["esely"]:
                legjobb={"kod": kod, "tip": nev, "esely": p, "odds": odds, "p_piac": p_piac,
                         "p_stat": p_stat, "p_d": piac["p_d"], "ev": (p*odds-1)*100,
                         "mod": mod, "szimulalt": is_szimulalt,
                         "lambda_h": komb.get("lambda_h", 1.5), "lambda_v": komb.get("lambda_v", 1.5),
                         "piacok": komb.get("piacok", {})}
        if legjobb is None: continue
        adat={
            "meccs": f"{m['home_team']} - {m['away_team']}",
            "liga": m.get("sport_title", m.get("sport_key", "?")),
            "ido": ido_format(m.get("commence_time", "")),
            "ido_iso": m.get("commence_time", ""),
            "margin": piac["margin"],
            "kelly": kelly_tet(legjobb["esely"], legjobb["odds"]),
            "kieseses": is_kieseses,
            **legjobb
        }
        if not is_kieseses:
            if legjobb["esely"] >= FIGYELO_KUSZOB:
                if is_szimulalt: szimulalt_tippek.append(adat)
                else: premium_tippek.append(adat)
            else: diag["kuszob_alatt"]+=1
        else:
            if legjobb["esely"] >= FIGYELO_KUSZOB: figyelo.append(adat)
    premium_tippek.sort(key=lambda x: x["esely"], reverse=True)
    szimulalt_tippek.sort(key=lambda x: x["esely"], reverse=True)
    figyelo.sort(key=lambda x: x["esely"], reverse=True)
    return premium_tippek, szimulalt_tippek, figyelo, diag, liga_diag

@st.cache_data(ttl=86400, show_spinner=False)
def get_weather(city_name):
    if not city_name: return ""
    try:
        geo_url=f"https://geocoding-api.open-meteo.com/v1/search?name={quote(city_name)}&count=1&language=en&format=json"
        geo_res=requests.get(geo_url, timeout=5).json()
        if not geo_res.get('results'): return ""
        lat, lon=geo_res['results'][0]['latitude'], geo_res['results'][0]['longitude']
        w_url=f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        w_res=requests.get(w_url, timeout=5).json()
        if 'current_weather' in w_res:
            cw=w_res['current_weather']; temp, wind, code=round(cw['temperature']), cw['windspeed'], cw['weathercode']
            if code == 0: icon="☀️"
            elif code in [1, 2, 3]: icon="⛅"
            elif code in [45, 48]: icon="🌫️"
            elif code in [51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82]: icon="🌧️"
            elif code in [71, 73, 75, 77, 85, 86]: icon="🌨️"
            elif code in [95, 96, 99]: icon="⛈️"
            else: icon="☁️"
            if wind > 30: icon+="💨"
            return f"{icon} {temp}°C"
    except Exception: return ""
    return ""

def get_trend_label():
    return "<span style='color:#94a3b8; font-size:0.85rem;'>(nincs historikus adat)</span>"

def is_starting_soon(ido_iso):
    try:
        if not ido_iso: return False
        match_time=datetime.fromisoformat(ido_iso.replace("Z", "+00:00"))
        now=datetime.now(ZoneInfo("UTC"))
        diff=(match_time - now).total_seconds()/60
        return 0 <= diff <= 30
    except Exception:
        return False

def render_card(t, card_type="top"):
    if card_type == "top3":
        border_color="#10b981"; badge_bg="#10b981"; badge_text="TOP 3 VALÓS"
        stat_label="Valós Statisztika"; stat_val=f"{t['p_stat']*100:.1f}%"
        tet_text=f"{t['kelly']:,.0f} Ft"; ev_text=f"{t['ev']:+.1f}%"
        card_class="top3-card"; text_color="#fff"
    elif card_type == "top":
        border_color="#3b82f6"; badge_bg="#3b82f6"; badge_text=t['mod']
        stat_label="Piaci Esély"; stat_val=f"{t['p_piac']*100:.1f}%"
        tet_text=f"{t['kelly']:,.0f} Ft"; ev_text=f"{t['ev']:+.1f}%"
        card_class="top-card"; text_color="#fff"
    elif card_type == "figyelo":
        border_color="#94a3b8"; badge_bg="#94a3b8"; badge_text="FIGYELŐ"
        stat_label="Piaci Esély"; stat_val=f"{t['p_piac']*100:.1f}%"
        tet_text=f"{t['kelly']:,.0f} Ft"; ev_text=f"{t['ev']:+.1f}%"
        card_class="figyelo-card"; text_color="#000"
    else:
        border_color="#eab308"; badge_bg="#eab308"; badge_text="⚠️ SZIMULÁLT"
        stat_label="Becsült Poisson"; stat_val=f"{t['p_stat']*100:.1f}% (szim.)"
        tet_text="100 Ft"; ev_text=f"{t['ev']:+.1f}%"
        card_class="szimulalt-card"; text_color="#000"

    live_class=""
    if is_starting_soon(t.get('ido_iso', '')):
        live_class="live-match"; badge_text="🔴 HAMAROSAN"

    hazai_csapat=t['meccs'].split(' - ')[0]
    city=CSAPAT_VAROS.get(hazai_csapat, "")
    weather_str=get_weather(city) if city else ""
    weather_html=f"<span class='weather-icon'>{weather_str}</span>" if weather_str else ""
    trend_html=get_trend_label()

    draw_warning=""
    if t.get('p_d', 0) > 0.30:
        draw_warning=f"<div class='draw-warning'>⚠️ Magas döntetlen esély ({t['p_d']*100:.0f}%) – a csapatok közel egyforma erősek!</div>"

    # Csak a küszöböt elérő piacok, és a fő tipp kiszűrve
    piacok_html=""
    if t.get("piacok"):
        fo_tip_kod = t.get("kod", "")
        items = [(nev, p) for nev, p in t["piacok"].items() if p >= FIGYELO_KUSZOB and nev != fo_tip_kod]
        items.sort(key=lambda kv: kv[1], reverse=True)
        cells = []
        for nev, p in items:
            fair_odds = 1.0 / p if p > 0 else 0
            cells.append(f"<div class='market-item'><span class='market-name'>{nev}</span><span class='market-value'>{p*100:.0f}% (odds: {fair_odds:.2f})</span></div>")
        if cells:
            piacok_html = "<div class='market-grid'>" + "".join(cells) + "</div>"

    html="<div class='modern-card "+card_class+" "+live_class+"'>"
    html+="<div class='top-card-header'>"
    html+="<div>"
    html+="<div class='top-card-title'>"+t['meccs']+"</div>"
    html+="<div style='color: #94a3b8; font-size: 0.9rem; margin-top: 5px;'>📅 "+t['ido']+" | 🏆 "+t['liga']+" "+weather_html+"</div>"
    html+="</div>"
    html+="<div class='top-card-percent' style='color: "+border_color+";'>"+f"{t['esely']*100:.1f}%"+"</div>"
    html+="</div>"

    # Kiemelt fő tipp doboz
    html+=f"<div class='main-tip-box' style='border-color: {border_color}; background: rgba(59,130,246,0.1);'>"
    html+="<div class='main-tip-label'>👉 LEGBIZTONSÁGOSABB TIPP EZEN A MECCSEN</div>"
    html+=f"<div class='main-tip-text' style='color: {border_color};'>{t['tip']}</div>"
    html+=f"<div class='main-tip-stats'>Esély: {t['esely']*100:.1f}% | Valós Odds: {t['odds']:.2f} | Tét: {tet_text}</div>"
    html+="</div>"

    html+="<div class='data-grid'>"
    html+=f"<div class='data-item'><div class='data-label'>Odds {trend_html}</div><div class='data-value'>{t['odds']:.2f}</div></div>"
    html+=f"<div class='data-item'><div class='data-label'>Várható Érték (EV)</div><div class='data-value' style='color: {border_color};'>{ev_text}</div></div>"
    html+=f"<div class='data-item'><div class='data-label'>{stat_label}</div><div class='data-value'>{stat_val}</div></div>"
    html+=f"<div class='data-item'><div class='data-label'>Javasolt Tét</div><div class='data-value' style='color: {border_color};'>{tet_text}</div></div>"
    html+="</div>"
    if piacok_html:
        html += "<div style='margin-top: 15px;'><div style='font-size: 0.9rem; color: #94a3b8; text-transform: uppercase; font-weight: bold; margin-bottom: 8px;'>📊 További erős lehetőségek (≥72%)</div>"
        html += piacok_html + "</div>"
    if draw_warning: html+=draw_warning
    html+="<div style='margin-top: 15px; display: flex; justify-content: space-between; align-items: center;'>"
    html+=f"<span class='badge' style='background-color: {badge_bg}; color: {text_color};'>{badge_text}</span>"
    html+="</div>"
    html+="<div style='margin-top: 8px; font-size: 0.75rem; color: #64748b;'>⚠️ A zárójelben lévő oddsok elméleti (fair) oddsok. Ellenőrizd a friss oddsot a Tippmix Pro-n!</div>"
    html+="</div>"
    st.markdown(html, unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ Beállítások")
    if FD_KEY: st.success("✅ Valós adatok elérhetők")
    else: st.warning("⚠️ Csak szimulált statisztika")
    st.divider()
    if st.button("🔄 Adatok frissítése", use_container_width=True, type="primary"):
        leker_osszes_odds.clear()
        leker_liga.clear()
        epit_erősség.clear()
        st.rerun()

with st.spinner("Odds és statisztikák betöltése..."):
    meccsek, kvota=leker_osszes_odds()
    if FD_KEY:
        ero, liga_atlag, fd_diag = epit_erősség()
    else:
        ero, liga_atlag, fd_diag = {}, {}, {}

if not meccsek:
    st.error("❌ Nincs meccs. Ellenőrizd az API kulcsot / kvótát."); st.stop()

premium, szimulalt, figyelo, diag, liga_diag=feldolgoz(meccsek, ero, liga_atlag)
st.markdown(f"<div style='color:#94a3b8; margin-bottom: 20px;'>📡 API Kvóta: <b>{kvota}</b> | Meccsek: <b>{len(meccsek)}</b> | Ligák: <b>{len(ero)}</b></div>", unsafe_allow_html=True)

with st.sidebar:
    st.divider()
    st.subheader("🔍 Diagnosztika")
    st.write(f"Összes meccs: **{len(meccsek)}**")
    if diag:
        for k, v in diag.items(): st.write(f"• {k}: {v}")
    st.divider()
    st.subheader("📊 FD API meccsek")
    if fd_diag:
        for liga, db in fd_diag.items():
            st.write(f"{liga}: **{db}** meccs")
    else:
        st.write("Nincs FD adat")
    st.divider()
    st.subheader("📊 Liga bontás")
    for liga, adat in liga_diag.items():
        st.write(f"**{liga}** – valós: {adat['valos']}, szim: {adat['szimulalt']}")

hu_tz=pytz.timezone('Europe/Budapest'); mai_datum=datetime.now(hu_tz).strftime("%m.%d")

mai_premium=[t for t in premium if t['ido'].startswith(mai_datum)]
tobbi_premium=[t for t in premium if not t['ido'].startswith(mai_datum)]
mai_szimulalt=[t for t in szimulalt if t['ido'].startswith(mai_datum)]
tobbi_szimulalt=[t for t in szimulalt if not t['ido'].startswith(mai_datum)]

for lista in (mai_premium, tobbi_premium, mai_szimulalt, tobbi_szimulalt):
    lista.sort(key=lambda x: x['ido_iso'])

mai_top = [t for t in mai_premium if t['esely'] >= TOP_KUSZOB]
mai_biztos = [t for t in mai_premium if BIZTOS_KUSZOB <= t['esely'] < TOP_KUSZOB]
mai_figyelo_valos = [t for t in mai_premium if FIGYELO_KUSZOB <= t['esely'] < BIZTOS_KUSZOB]

top3_mai = mai_top[:MAX_NAPI_TIPP]
if len(top3_mai) < MAX_NAPI_TIPP:
    top3_mai += mai_biztos[:MAX_NAPI_TIPP - len(top3_mai)]
if len(top3_mai) < MAX_NAPI_TIPP:
    top3_mai += mai_figyelo_valos[:MAX_NAPI_TIPP - len(top3_mai)]

if top3_mai:
    st.markdown("<div class='top3-header-title'>🏆 MAI TOP 3 LEGBIZTONSÁGOSABB VALÓS TIPP</div>", unsafe_allow_html=True)
    for t in top3_mai: render_card(t, "top3")
else:
    st.markdown("<div class='warn-box'>⚠️ Ma nincs olyan valós tipp, ami elérte volna a 72%-os küszöböt.</div>", unsafe_allow_html=True)

top3_nevek=[t['meccs'] for t in top3_mai]
tobbi_top3_utan=[t for t in mai_premium if t['meccs'] not in top3_nevek]

if tobbi_top3_utan:
    st.markdown("<div class='section-header section-real'>📌 További Valós Tippek (Ma)</div>", unsafe_allow_html=True)
    for t in tobbi_top3_utan: render_card(t, "top")

if mai_szimulalt:
    st.markdown("<div class='section-header section-sim'>⚠️ Szimulált Tippek (Ma)</div>", unsafe_allow_html=True)
    st.markdown("<div class='warn-box' style='padding: 10px; font-size: 0.9em;'>Ezeknél a meccseknél nincs valós statisztika, a piaci oddsokból lett becsülve a modell. Csak óvatosan!</div>", unsafe_allow_html=True)
    for t in mai_szimulalt: render_card(t, "szimulalt")

if figyelo:
    st.markdown("<div class='section-header section-figyelo'>👀 Figyelőlista (72% alatt / kupa)</div>", unsafe_allow_html=True)
    st.markdown("<div class='warn-box' style='padding: 10px; font-size: 0.9em;'>Ezek a tippek a küszöb alatt vannak, de érdemes figyelni őket.</div>", unsafe_allow_html=True)
    for t in figyelo:
        render_card(t, "szimulalt" if t.get('szimulalt') else "figyelo")

if tobbi_premium or tobbi_szimulalt:
    st.markdown("<div class='section-header section-future'>📅 Következő Napok Tippjei</div>", unsafe_allow_html=True)
    if tobbi_premium:
        st.markdown("<h3 style='color: #3b82f6;'>⭐ Valós Tippek (Jövőbeli)</h3>", unsafe_allow_html=True)
        for t in tobbi_premium: render_card(t, "top")
    if tobbi_szimulalt:
        st.markdown("<h3 style='color: #eab308;'>⚠️ Szimulált Tippek (Jövőbeli)</h3>", unsafe_allow_html=True)
        for t in tobbi_szimulalt: render_card(t, "szimulalt")

st.divider()
st.caption("Az app a napi legbiztonságosabb 3 valós tippet emeli ki. Nem befektetési tanács.")

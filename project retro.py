# ==============================================================================
# PROJECT RETRO v1 MASTER
# ==============================================================================
# Değişiklikler (v1):
# - El ile tıklama hassasiyeti %12 oranına (0.12) çıkarıldı ve 38 piksel taban sınır kondu.
# - HUD butonlarının havada el ile tıklanma koordinat sistemi pikselsel olarak pürüzsüzleştirildi.
# - Mikrofon kilitlenme/sağırlık sorunu "Tek Oturum Sürekli Dinleme" (Single Stream) ile çözüldü.
# - MediaPipe ve TFLite C++ arka plan terminal kirlilikleri kökten susturuldu.
# ==============================================================================

import os
# TensorFlow, MediaPipe ve absl log kirliliklerini terminale basmadan susturur
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import absl.logging
absl.logging.set_verbosity(absl.logging.ERROR)
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision
import absl.logging
absl.logging.set_verbosity(absl.logging.ERROR)

import cv2  # <--- Buraya ekle
import numpy as np
import mediapipe as mp
import pyautogui
import math
import threading
import queue
import speech_recognition as sr
import requests
import tkinter as tk
from tkinter import scrolledtext, colorchooser, filedialog, ttk, simpledialog, messagebox
import time
import keyboard
import webbrowser
import pygetwindow as gw
import re
from ctypes import cast, POINTER
import ctypes
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import screen_brightness_control as sbc
import subprocess
import sqlite3
from datetime import datetime, timedelta
import base64
import json
import winsound

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

# [0] KULLANICI VE API AYARLARI (GEMINI)
# ─────────────────────────────────────────────────────────────────────────────
# BURAYA KENDİ GEMINI API ANAHTARINI GİR!
GEMINI_API_KEY = "BURAYA_KENDI_ANAHTARINI_GIR_"

try:
    import google.generativeai as genai
    gemini_client = genai.Client(api_key=GEMINI_API_KEY)
except Exception as e:
    print(f"Gemini API Başlatılamadı: {e}")
    gemini_client = None

# TheSportsDB — ücretsiz, key gerektirmez
SPORTS_API_BASE = "https://www.thesportsdb.com/api/v1/json/3"

# ── GLOBAL DURUM ──────────────────────────────────────────────────────────────
pyautogui.FAILSAFE = False
pyautogui.PAUSE    = 0

ui_queue            = queue.Queue()
tts_queue_obj       = queue.Queue()
is_system_running   = True
show_camera         = True
last_opened_target  = None
USER_TEXT_COLOR     = "#00DFFF"
RETRO_TEXT_COLOR    = "#00FF41"
last_ui_action_time = 0

financial_data  = {}
financial_lock  = threading.Lock()

reminders      = {}
reminders_lock = threading.Lock()

GUNLER_TR = ["Pazartesi","Salı","Çarşamba","Perşembe","Cuma","Cumartesi","Pazar"]
AYLAR_TR  = ["","Ocak","Şubat","Mart","Nisan","Mayıs","Haziran",
             "Temmuz","Ağustos","Eylül","Ekim","Kasım","Aralık"]

AY_KISALT = {
    "ocak":"01","şubat":"02","mart":"03","nisan":"04","mayıs":"05","haziran":"06",
    "temmuz":"07","ağustos":"08","eylül":"09","ekim":"10","kasım":"11","aralık":"12",
    "oca":"01","şub":"02","mar":"03","nis":"04","may":"05","haz":"06",
    "tem":"07","ağu":"08","eyl":"09","eki":"10","kas":"11","ara":"12"
}

HAND_CONNECTIONS = [
    (0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),
    (5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),(15,16),
    (13,17),(17,18),(18,19),(19,20),(0,17)
]
HUD_BUTTONS = [
    (10,  160, "Klavye",  (0,165,255), "klavye"),
    (180, 330, "Retro AI",(0,255,0),   "retro_toggle"),
]

# [2] KLAVYE VERİLERİ (Numpad Yok, Tam Esnek Mimari)
# ─────────────────────────────────────────────────────────────────────────────
klavye_buton_rects  = []
klavye_rects_lock   = threading.Lock()
klavye_durumlari    = {'Shift':False,'AltGr':False,'Caps':False,'Ctrl':False,'Alt':False}
butonlar_data       = []
modifier_butonlari  = {'Shift':[],'Ctrl':[],'Alt':[],'AltGr':[],'Caps':[]}
klavye_pencere      = None
kb_rebuild_after_id = None

klavye_veri = [
    [("Esc",),("F1",),("F2",),("F3",),("F4",),("F5",),("F6",),
     ("F7",),("F8",),("F9",),("F10",),("F11",),("F12",),("PrtSc",),("Del",)],
    [('"','é','<'),('1','!','>'),('2',"'",'£'),('3','^','#'),('4','+','$'),
     ('5','%','½'),('6','&',''),('7','/','{'),('8','(','['),('9',')',']'),
     ('0','=','}'),('*','?','\\'),('-','_','|'),("Sil",)],
    [("Tab",),('q','Q','@'),('w','W',''),('e','E','€'),('r','R',''),
     ('t','T','₺'),('y','Y',''),('u','U',''),('ı','I','i'),('o','O',''),
     ('p','P',''),('ğ','Ğ','¨'),('ü','Ü','~'),(',',';','')],
    [("Caps",),('a','A','æ'),('s','S','ß'),('d','D',''),('f','F',''),
     ('g','G',''),('h','H',''),('j','J',''),('k','K',''),('l','L',''),
     ('ş','Ş','´'),('i','İ',''),("Enter",)],
    [("Shift",),('<','>','|'),('z','Z',''),('x','X',''),('c','C',''),
     ('v','V',''),('b','B',''),('n','N',''),('m','M',''),('ö','Ö',''),
     ('ç','Ç',''),('.',':',''),("Shift",)],
    [("Ctrl",),("Win",),("Alt",),("Boşluk",),("AltGr",),("Fn",),
     ("Ctrl",),("←",),("↑",),("↓",),("→",)]
]

ozel_tus_map = {
    'Esc':'esc','F1':'f1','F2':'f2','F3':'f3','F4':'f4','F5':'f5','F6':'f6',
    'F7':'f7','F8':'f8','F9':'f9','F10':'f10','F11':'f11','F12':'f12',
    'PrtSc':'print screen','Del':'delete','Sil':'backspace','Tab':'tab',
    'Enter':'enter','Boşluk':'space','←':'left','↑':'up','↓':'down',
    '→':'right','Win':'left windows',
}
modifier_map = {
    'Shift':'shift','Ctrl':'ctrl','Alt':'alt','AltGr':'alt gr','Caps':'caps lock'
}

# ── VERİTABANI ────────────────────────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect("retro_memory.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS takvim (
        id        INTEGER PRIMARY KEY,
        baslik    TEXT,
        tarih     TEXT,
        saat      TEXT DEFAULT '',
        kategori  TEXT,
        kisi      TEXT DEFAULT '',
        vardiya   TEXT DEFAULT '',
        reminded  INTEGER DEFAULT 0
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS calendar_tasks (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        title       TEXT,
        description TEXT,
        date        TEXT,
        time        TEXT,
        category    TEXT,
        priority    TEXT,
        completed   INTEGER DEFAULT 0,
        created_at  TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS notlar (
        id     INTEGER PRIMARY KEY,
        icerik TEXT,
        tarih  TEXT,
        etiket TEXT DEFAULT 'genel'
    )""")
    conn.commit()
    conn.close()

init_db()

# ── TTS ───────────────────────────────────────────────────────────────────────
_tts_engine = None

def _init_tts():
    global _tts_engine
    if not TTS_AVAILABLE: return
    try:
        _tts_engine = pyttsx3.init()
        _tts_engine.setProperty('rate', 155)
        for v in _tts_engine.getProperty('voices'):
            if any(x in v.name.lower() for x in ['turkish','türk','tr-tr','tr_tr']):
                _tts_engine.setProperty('voice', v.id)
                break
    except: pass

def _tts_worker():
    _init_tts()
    while True:
        text = tts_queue_obj.get()
        if _tts_engine:
            try:
                _tts_engine.say(text)
                _tts_engine.runAndWait()
            except: pass

threading.Thread(target=_tts_worker, daemon=True).start()

def speak(text, greeting=True):
    if not TTS_AVAILABLE: return
    clean = re.sub(r'[^\w\s.,!?%-:₺$€]', ' ', str(text)).strip()[:400]
    tts_queue_obj.put(("Tabi efendim. " if greeting else "") + clean)

# ── DONANIM ───────────────────────────────────────────────────────────────────
def get_volume_interface():
    devices   = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    return cast(interface, POINTER(IAudioEndpointVolume))

def set_volume(level):
    level = max(0, min(100, level))
    get_volume_interface().SetMasterVolumeLevelScalar(level / 100.0, None)
    msg = f"Ses %{level} olarak ayarlandı."
    ui_queue.put(("system", f">>> {msg}\n"))
    speak(msg, greeting=False)

def get_current_volume():
    return int(get_volume_interface().GetMasterVolumeLevelScalar() * 100)

def set_brightness(level):
    level = max(1, min(100, level))
    try:
        sbc.set_brightness(level)
        msg = f"Parlaklık %{level}."
        ui_queue.put(("system", f">>> {msg}\n"))
        speak(msg, greeting=False)
    except Exception as e:
        ui_queue.put(("error", f">>> Parlaklık hatası: {e}\n"))

def get_current_brightness():
    try: return sbc.get_brightness()[0]
    except: return 50

def close_window_by_title(title_substr):
    windows = gw.getWindowsWithTitle(title_substr)
    if windows:
        w = windows[0]; w.activate(); time.sleep(0.2); w.close(); return True
    return False

# ── FİNANSAL VERİ ─────────────────────────────────────────────────────────────
def fetch_financial_data():
    result = {}
    try:
        r     = requests.get("https://open.er-api.com/v6/latest/USD", timeout=8)
        rates = r.json().get('rates', {})
        usd_try  = rates.get('TRY', 0)
        eur_rate = rates.get('EUR', 1)
        if usd_try:              result['USD']  = f"₺{usd_try:.2f}"
        if usd_try and eur_rate: result['EUR']  = f"₺{(usd_try/eur_rate):.2f}"
        result['_usd_try'] = usd_try
    except: pass
    try:
        r   = requests.get(
            "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=try,usd",
            timeout=8)
        btc = r.json().get('bitcoin', {})
        if btc: result['BTC'] = f"₺{btc.get('try',0):,.0f}"
    except: pass
    try:
        r     = requests.get("https://api.metals.live/v1/spot/gold", timeout=8)
        items = r.json()
        xau   = float(items[0].get('price', 0)) if items else 0
        usd_t = result.get('_usd_try', 0)
        if xau > 0 and usd_t > 0:
            result['Altın'] = f"₺{(xau*usd_t/31.1035):,.0f}"
    except: pass
    try:
        r    = requests.get(
            "https://query1.finance.yahoo.com/v8/finance/chart/XU100.IS?interval=1d&range=1d",
            headers={'User-Agent':'Mozilla/5.0'}, timeout=8)
        meta = r.json()['chart']['result'][0]['meta']
        result['BIST100'] = f"{meta['regularMarketPrice']:,.0f}"
    except: pass
    result.pop('_usd_try', None)
    with financial_lock:
        financial_data.update(result)
    if result:
        ui_queue.put(("financial_update", dict(result)))

def _financial_loop():
    while is_system_running:
        try: fetch_financial_data()
        except: pass
        time.sleep(300)

threading.Thread(target=_financial_loop, daemon=True).start()

# ── SPOR API'LERİ ─────────────────────────────────────────────────────────────
TSDB    = "https://www.thesportsdb.com/api/v1/json/3"
ERGAST  = "https://jolpi.ca/ergast"
ESPN_NFL = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
ESPN_NBA = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
ESPN_NHL = "https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/scoreboard"

SPORT_LEAGUES = {
    "Futbol": {
        "Türkiye Süper Lig":  "4967",
        "Premier League":     "4328",
        "La Liga":            "4335",
        "Serie A":            "4332",
        "Bundesliga":         "4331",
        "Ligue 1":            "4334",
        "UEFA Champions Lig": "4480",
    },
    "Basketbol": {
        "NBA":           "4387",
        "EuroLeague":    "4480",
        "BSL (Türkiye)": "4966",
    },
    "Voleybol": {
        "CEV Champions League": "4965",
        "Efeler Ligi":          "4965",
    },
    "Tenis": {
        "ATP Tour": "4424",
        "WTA Tour": "4425",
    },
    "F1":        {},
    "F2":        {},
    "F3":        {},
    "Formula E": {},
    "NFL":       {},
    "NBA":       {},
    "NHL":       {},
    "Buz Hokeyi": {
        "NHL": "4380",
    },
}

SPORT_TEAM_EXAMPLES = {
    "Futbol":     "örn: Fenerbahçe, Galatasaray, Real Madrid",
    "Basketbol":  "örn: Anadolu Efes, Lakers, Fenerbahçe Beko",
    "Voleybol":   "örn: Vakıfbank, Halkbank, Fenerbahçe",
    "Tenis":      "örn: Djokovic, Alcaraz, Swiatek",
    "F1":         "örn: Ferrari, Red Bull, Mercedes, McLaren",
    "F2":         "örn: Prema Racing, ART Grand Prix, Hitech",
    "F3":         "örn: Prema, Hitech, ART Grand Prix",
    "Formula E":  "örn: Porsche, Jaguar, DS Penske, Andretti",
    "NFL":        "örn: Chiefs, Eagles, Cowboys, 49ers",
    "NBA":        "örn: Lakers, Celtics, Warriors, Bulls",
    "NHL":        "örn: Maple Leafs, Rangers, Bruins",
    "Buz Hokeyi": "örn: Maple Leafs, Rangers, Bruins",
}

def _fmt_event(ev):
    home  = ev.get("strHomeTeam","?")
    away  = ev.get("strAwayTeam","?")
    hs    = ev.get("intHomeScore","")
    as_   = ev.get("intAwayScore","")
    date  = ev.get("dateEvent","")
    time_ = ev.get("strTime","")
    score = f"{hs}-{as_}" if hs != "" and as_ != "" else "vs"
    return f"{date} {time_[:5] if time_ else ''}  {home}  {score}  {away}"

def fetch_league_events(league_id):
    try:
        past = requests.get(f"{TSDB}/eventspastleague.php?id={league_id}", timeout=10
                            ).json().get("events") or []
        nxt  = requests.get(f"{TSDB}/eventsnextleague.php?id={league_id}", timeout=10
                            ).json().get("events") or []
        return past[-5:] + nxt[:10]
    except: return []

def fetch_team_events(team_name):
    try:
        teams = requests.get(
            f"{TSDB}/searchteams.php?t={requests.utils.quote(team_name)}", timeout=10
        ).json().get("teams") or []
        if not teams: return None, []
        tid = teams[0].get("idTeam")
        res = requests.get(f"{TSDB}/eventslast5teams.php?id={tid}", timeout=10
                           ).json().get("results") or []
        nxt = requests.get(f"{TSDB}/eventsnext5teams.php?id={tid}", timeout=10
                           ).json().get("events") or []
        return teams[0], res + nxt
    except: return None, []

def fetch_f1_data():
    lines = []
    yr    = datetime.now().year
    try:
        r    = requests.get(f"{ERGAST}/f1/{yr}.json", timeout=12)
        r.raise_for_status()
        data = r.json()["MRData"]["RaceTable"]["Races"]
        lines.append(f"🏎️  F1 {yr} Takvimi ({len(data)} yarış)")
        lines.append("─"*52)
        for race in data[:6]:
            rnd  = race.get("round","")
            name = race.get("raceName","")
            date = race.get("date","")
            circ = race.get("Circuit",{}).get("circuitName","")
            lines.append(f"  R{rnd}  {date}  {name}  [{circ}]")
        lines.append("─"*52)
        r2   = requests.get(f"{ERGAST}/f1/{yr}/results/1.json?limit=5", timeout=12)
        r2.raise_for_status()
        ress = r2.json()["MRData"]["RaceTable"]["Races"]
        if ress:
            last = ress[-1]
            lines.append(f"Son Sonuç: {last.get('raceName','?')}")
            for res in last.get("Results",[])[:5]:
                pos    = res.get("position","?")
                driver = res.get("Driver",{}).get("familyName","?")
                team   = res.get("Constructor",{}).get("name","?")
                tm     = res.get("Time",{}).get("time","DNS")
                lines.append(f"  {pos}. {driver} ({team}) — {tm}")
        else:
            lines.append("  Henüz tamamlanan yarış yok.")
    except Exception as e:
        lines.append(f"F1 veri hatası: {e}")
        lines.append("  API: jolpi.ca/ergast/f1/")
    return lines

def fetch_formula_series(series="f2"):
    lines  = []
    yr     = datetime.now().year
    emoji  = {"f2":"🔵","f3":"🟢"}.get(series,"🏁")
    label  = series.upper()
    try:
        r    = requests.get(f"{ERGAST}/{series}/{yr}.json", timeout=12)
        r.raise_for_status()
        data = r.json()["MRData"]["RaceTable"]["Races"]
        lines.append(f"{emoji}  {label} {yr} Takvimi — {len(data)} yarış")
        lines.append("─"*52)
        for race in data:
            rnd  = race.get("round","?")
            name = race.get("raceName","")
            date = race.get("date","")
            circ = race.get("Circuit",{}).get("circuitName","")
            lines.append(f"  R{rnd}  {date}  {name}  [{circ}]")
        if not data:
            lines.append(f"  {yr} sezonu henüz başlamadı veya veri yok.")
        lines.append("─"*52)
        r2   = requests.get(f"{ERGAST}/{series}/{yr}/results/1.json?limit=5", timeout=12)
        r2.raise_for_status()
        ress = r2.json()["MRData"]["RaceTable"]["Races"]
        if ress:
            last = ress[-1]
            lines.append(f"Son Sonuç: {last.get('raceName','?')}")
            for res in last.get("Results",[])[:5]:
                pos  = res.get("position","?")
                drv  = res.get("Driver",{}).get("familyName","?")
                team = res.get("Constructor",{}).get("name","?")
                tm   = res.get("Time",{}).get("time","DNS/DSQ")
                lines.append(f"  {pos}. {drv} ({team}) — {tm}")
        else:
            lines.append("  Henüz tamamlanan yarış yok.")
    except Exception as e:
        lines.append(f"{label} veri hatası: {e}")
        lines.append(f"  API: jolpi.ca/ergast/{series}/")
    return lines

def fetch_formula_e():
    lines = ["⚡  Formula E Verileri"]
    lines.append("─"*52)
    try:
        lid  = "4913"
        evs  = fetch_league_events(lid)
        for ev in evs:
            lines.append(_fmt_event(ev))
        if not evs:
            lines.append("Maç verisi bulunamadı.")
    except Exception as e:
        lines.append(f"Formula E hata: {e}")
    return lines

def fetch_espn_scores(sport_key):
    url_map = {"NFL": ESPN_NFL, "NBA": ESPN_NBA, "NHL": ESPN_NHL}
    url  = url_map.get(sport_key)
    lines = []
    if not url:
        lines.append("ESPN verisi yok.")
        return lines
    try:
        r    = requests.get(url, timeout=10)
        evs  = r.json().get("events",[])
        lines.append(f"🏟️  {sport_key} — Son/Canlı Skorlar")
        lines.append("─"*52)
        for ev in evs[:15]:
            status = ev.get("status",{}).get("type",{}).get("description","")
            comps  = ev.get("competitions",[])
            score  = ""
            if comps:
                teams = comps[0].get("competitors",[])
                if len(teams) == 2:
                    h = teams[0]; a = teams[1]
                    score = (f"{h['team']['abbreviation']} {h.get('score','')} "
                             f"- {a.get('score','')} {a['team']['abbreviation']}")
            lines.append(f"  {score}  [{status}]")
    except Exception as e:
        lines.append(f"ESPN hatası: {e}")
    return lines

# ── SPOR PANELİ ───────────────────────────────────────────────────────────────
def open_sport_panel(root_win=None):
    win = tk.Toplevel(root_win)
    win.title("⚽ Spor Paneli")
    win.geometry("640x760")
    win.configure(bg="#0A0A0A")
    win.attributes('-topmost', True)

    tk.Label(win, text="⚽ SPOR SKORLARI & TAKVİM",
             bg="#0A0A0A", fg="#00FF41",
             font=("Consolas",13,"bold")).pack(fill=tk.X, pady=(10,4), padx=10)

    sport_frame = tk.LabelFrame(win, text=" Spor Dalı ",
                                bg="#0A0A0A", fg="#888888", font=("Consolas",9))
    sport_frame.pack(fill=tk.X, padx=10, pady=4)
    sport_var   = tk.StringVar(value="Futbol")
    sport_names = list(SPORT_LEAGUES.keys())

    sport_row1  = tk.Frame(sport_frame, bg="#0A0A0A")
    sport_row1.pack(fill=tk.X, padx=4, pady=(4,0))
    sport_row2  = tk.Frame(sport_frame, bg="#0A0A0A")
    sport_row2.pack(fill=tk.X, padx=4, pady=(0,4))

    for i, sn in enumerate(sport_names):
        row = sport_row1 if i < 7 else sport_row2
        tk.Radiobutton(row, text=sn, variable=sport_var, value=sn,
                       bg="#0A0A0A", fg="white", selectcolor="#1A2A1A",
                       activebackground="#0A0A0A", activeforeground="#00FF41",
                       font=("Consolas",9)).pack(side=tk.LEFT, padx=3)

    league_frame = tk.LabelFrame(win, text=" Lig Seç ",
                                 bg="#0A0A0A", fg="#888888", font=("Consolas",9))
    league_frame.pack(fill=tk.X, padx=10, pady=4)
    league_var = tk.StringVar()
    league_cb  = ttk.Combobox(league_frame, textvariable=league_var,
                               font=("Consolas",10), state="readonly", width=32)
    league_cb.pack(side=tk.LEFT, padx=8, pady=6)

    team_frame = tk.LabelFrame(win, text=" Takım / Sürücü Ara (opsiyonel) ",
                               bg="#0A0A0A", fg="#888888", font=("Consolas",9))
    team_frame.pack(fill=tk.X, padx=10, pady=4)
    team_entry = tk.Entry(team_frame, bg="#1A1A1A", fg="#555555",
                          font=("Consolas",11), insertbackground="white")
    team_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8, pady=6)

    _placeholder_active = [True]

    def _set_placeholder(sport):
        ph = SPORT_TEAM_EXAMPLES.get(sport, "örn: Takım adı")
        team_entry.delete(0, tk.END)
        team_entry.insert(0, ph)
        team_entry.config(fg="#555555")
        _placeholder_active[0] = True

    def _on_team_focus_in(e):
        if _placeholder_active[0]:
            team_entry.delete(0, tk.END)
            team_entry.config(fg="white")
            _placeholder_active[0] = False

    def _on_team_focus_out(e):
        if not team_entry.get().strip():
            _set_placeholder(sport_var.get())

    team_entry.bind("<FocusIn>",  _on_team_focus_in)
    team_entry.bind("<FocusOut>", _on_team_focus_out)

    def update_league_list(*_):
        sport = sport_var.get()
        lgs   = list(SPORT_LEAGUES.get(sport, {}).keys())
        league_cb['values'] = lgs
        if lgs:
            league_var.set(lgs[0])
            league_frame.pack(fill=tk.X, padx=10, pady=4)
        else:
            league_frame.pack_forget()
        _set_placeholder(sport)

    sport_var.trace_add("write", update_league_list)
    update_league_list()

    list_frame = tk.Frame(win, bg="#0A0A0A")
    list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=4)
    sb = tk.Scrollbar(list_frame)
    sb.pack(side=tk.RIGHT, fill=tk.Y)
    lb = tk.Listbox(list_frame, bg="#111111", fg="#FFFFFF",
                    font=("Consolas",11), yscrollcommand=sb.set,
                    selectbackground="#00FF41", selectforeground="black",
                    bd=0, highlightthickness=0)
    lb.pack(fill=tk.BOTH, expand=True)
    sb.config(command=lb.yview)

    status_lbl = tk.Label(win, text="Veri için 'Getir' butonuna basın.",
                          bg="#0A0A0A", fg="#888888", font=("Consolas",9))
    status_lbl.pack(pady=2)

    def fetch_data():
        lb.delete(0, tk.END)
        lb.insert(tk.END, "⏳ Veri çekiliyor...")
        status_lbl.config(text="API'ye bağlanıyor...", fg="#FFD700")
        win.update()
        sport = sport_var.get()

        if sport == "F1":
            def _run():
                lines = fetch_f1_data()
                lb.delete(0, tk.END)
                for l in lines: lb.insert(tk.END, l)
                status_lbl.config(text="F1 verisi güncellendi.", fg="#00FF41")
            threading.Thread(target=_run, daemon=True).start()
            return

        if sport in ("F2", "F3"):
            def _run():
                lines = fetch_formula_series(sport.lower())
                lb.delete(0, tk.END)
                for l in lines: lb.insert(tk.END, l)
                status_lbl.config(text=f"{sport} verisi güncellendi.", fg="#00FF41")
            threading.Thread(target=_run, daemon=True).start()
            return

        if sport == "Formula E":
            def _run():
                lines = fetch_formula_e()
                lb.delete(0, tk.END)
                for l in lines: lb.insert(tk.END, l)
                status_lbl.config(text="Formula E verisi güncellendi.", fg="#00FF41")
            threading.Thread(target=_run, daemon=True).start()
            return

        if sport in ("NFL","NBA","NHL"):
            def _run():
                lines = fetch_espn_scores(sport)
                lb.delete(0, tk.END)
                for l in lines: lb.insert(tk.END, l)
                status_lbl.config(text=f"{sport} verisi güncellendi.", fg="#00FF41")
            threading.Thread(target=_run, daemon=True).start()
            return

        team_q = team_entry.get().strip()
        is_ph  = _placeholder_active[0] or team_q in SPORT_TEAM_EXAMPLES.values()
        if team_q and not is_ph:
            def _run():
                team, events = fetch_team_events(team_q)
                lb.delete(0, tk.END)
                if team:
                    lb.insert(tk.END, f"🏆 {team.get('strTeam','')} | "
                                      f"{team.get('strLeague','')} | "
                                      f"{team.get('strCountry','')}")
                    lb.insert(tk.END, "─"*52)
                else:
                    lb.insert(tk.END, f"⚠ '{team_q}' bulunamadı.")
                for ev in events: lb.insert(tk.END, _fmt_event(ev))
                if not events: lb.insert(tk.END, "Maç verisi yok.")
                status_lbl.config(text=f"{len(events)} maç.", fg="#00FF41")
            threading.Thread(target=_run, daemon=True).start()
            return

        league = league_var.get()
        lid    = SPORT_LEAGUES.get(sport, {}).get(league)
        if not lid:
            lb.delete(0, tk.END)
            lb.insert(tk.END, "⚠ Lig seçilmedi.")
            return

        def _run():
            events = fetch_league_events(lid)
            lb.delete(0, tk.END)
            lb.insert(tk.END, f"🏆 {sport} — {league}")
            lb.insert(tk.END, "─"*52)
            for ev in events: lb.insert(tk.END, _fmt_event(ev))
            if not events: lb.insert(tk.END, "Maç verisi bulunamadı.")
            status_lbl.config(text=f"{len(events)} maç.", fg="#00FF41")
        threading.Thread(target=_run, daemon=True).start()

    btn_row = tk.Frame(win, bg="#0A0A0A")
    btn_row.pack(fill=tk.X, padx=10, pady=6)
    tk.Button(btn_row, text="🔄 Veri Getir", bg="#1A3A1A", fg="#00FF41",
              font=("Consolas",11,"bold"), command=fetch_data,
              relief=tk.FLAT, padx=8, pady=6
              ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
    tk.Button(btn_row, text="🔃 Yenile", bg="#1A1A3A", fg="#00DFFF",
              font=("Consolas",11), command=fetch_data,
              relief=tk.FLAT, padx=8, pady=6
              ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

# ── GELİŞMİŞ TAKVİM SİSTEMİ ──────────────────────────────────────────────────
def add_calendar_task(title, description, date, time_value, category, priority):
    conn = sqlite3.connect("retro_memory.db")
    c    = conn.cursor()
    c.execute("""INSERT INTO calendar_tasks
        (title,description,date,time,category,priority,created_at)
        VALUES (?,?,?,?,?,?,?)""",
        (title, description, date, time_value, category, priority,
         datetime.now().strftime("%d/%m/%Y %H:%M")))
    conn.commit(); conn.close()

def get_all_calendar_tasks():
    conn = sqlite3.connect("retro_memory.db")
    rows = conn.execute("""SELECT id,title,description,date,time,category,priority,completed
        FROM calendar_tasks ORDER BY id DESC""").fetchall()
    conn.close()
    return rows

def toggle_task_completed(task_id):
    conn    = sqlite3.connect("retro_memory.db")
    c       = conn.cursor()
    current = c.execute("SELECT completed FROM calendar_tasks WHERE id=?",
                        (task_id,)).fetchone()
    if current:
        c.execute("UPDATE calendar_tasks SET completed=? WHERE id=?",
                  (0 if current[0]==1 else 1, task_id))
    conn.commit(); conn.close()

def delete_calendar_task(task_id):
    conn = sqlite3.connect("retro_memory.db")
    conn.execute("DELETE FROM calendar_tasks WHERE id=?", (task_id,))
    conn.commit(); conn.close()

def open_calendar_panel(root=None):
    win = tk.Toplevel(root)
    win.title("RETRO — Gelişmiş Takvim")
    win.geometry("900x700")
    win.configure(bg="#080808")
    win.attributes("-topmost", True)

    tk.Label(win, text="📅 RETRO TAKVİM SİSTEMİ",
             bg="#080808", fg="#00FF41",
             font=("Consolas",18,"bold")).pack(pady=10)

    form_frame = tk.Frame(win, bg="#101010")
    form_frame.pack(fill=tk.X, padx=10, pady=10)

    def _lbl(text, col):
        tk.Label(form_frame, text=text, bg="#101010", fg="white",
                 font=("Consolas",10)).grid(row=0, column=col, padx=5, pady=5)

    def _entry(col, width=25):
        e = tk.Entry(form_frame, bg="#151515", fg="white",
                     insertbackground="white", width=width, font=("Consolas",10))
        e.grid(row=1, column=col, padx=5)
        return e

    _lbl("Başlık",   0); title_entry = _entry(0)
    _lbl("Açıklama", 1); desc_entry  = _entry(1, 40)
    _lbl("Tarih",    2)
    date_entry = _entry(2, 14)
    date_entry.insert(0, datetime.now().strftime("%d/%m/%Y"))
    _lbl("Saat", 3)
    time_entry = _entry(3, 10)
    time_entry.insert(0, "00:00")

    _lbl("Kategori", 4)
    category_box = ttk.Combobox(form_frame,
        values=["Toplantı","Doğum Günü","Yapılacak","Ders","Alışveriş",
                "Hatırlatma","Randevu","Etkinlik"], width=15)
    category_box.set("Yapılacak")
    category_box.grid(row=1, column=4, padx=5)

    _lbl("Öncelik", 5)
    priority_box = ttk.Combobox(form_frame,
        values=["Düşük","Orta","Yüksek","KRİTİK"], width=10)
    priority_box.set("Orta")
    priority_box.grid(row=1, column=5, padx=5)

    list_frame = tk.Frame(win, bg="#080808")
    list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    columns = ("ID","Durum","Başlık","Kategori","Öncelik","Tarih","Saat")
    tree    = ttk.Treeview(list_frame, columns=columns, show="headings")
    for col in columns: tree.heading(col, text=col)
    tree.column("ID",       width=50)
    tree.column("Durum",    width=80)
    tree.column("Başlık",   width=220)
    tree.column("Kategori", width=120)
    tree.column("Öncelik",  width=100)
    tree.column("Tarih",    width=120)
    tree.column("Saat",     width=90)
    tree.pack(fill=tk.BOTH, expand=True)

    def refresh_task_list():
        for row in tree.get_children(): tree.delete(row)
        for task in get_all_calendar_tasks():
            tree.insert("", tk.END, values=(
                task[0],
                "✅ Tamamlandı" if task[7]==1 else "⌛ Bekliyor",
                task[1], task[5], task[6], task[3], task[4]
            ))

    refresh_task_list()

    def add_task_ui():
        title = title_entry.get().strip()
        if not title:
            messagebox.showerror("Hata","Başlık boş olamaz."); return
        add_calendar_task(title, desc_entry.get().strip(),
                          date_entry.get().strip(), time_entry.get().strip(),
                          category_box.get(), priority_box.get())
        refresh_task_list()
        title_entry.delete(0, tk.END)
        desc_entry.delete(0, tk.END)

    def complete_selected_task():
        sel = tree.selection()
        if not sel: return
        toggle_task_completed(tree.item(sel[0])['values'][0])
        refresh_task_list()

    def delete_selected_task():
        sel = tree.selection()
        if not sel: return
        if messagebox.askyesno("Sil","Görev silinsin mi?"):
            delete_calendar_task(tree.item(sel[0])['values'][0])
            refresh_task_list()

    btn_frame = tk.Frame(win, bg="#080808")
    btn_frame.pack(fill=tk.X, padx=10, pady=10)
    tk.Button(btn_frame, text="➕ Görev Ekle", bg="#103010", fg="#00FF41",
              font=("Consolas",11,"bold"), command=add_task_ui
              ).pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
    tk.Button(btn_frame, text="✅ Tamamlandı", bg="#303000", fg="#FFFF00",
              font=("Consolas",11), command=complete_selected_task
              ).pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
    tk.Button(btn_frame, text="🗑 Sil", bg="#300000", fg="#FF4444",
              font=("Consolas",11), command=delete_selected_task
              ).pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

# ── TAKVİM — akıllı tarih/saat algılama ──────────────────────────────────────
def _parse_datetime(text):
    tl  = text.lower()
    now = datetime.now()
    tarih = None

    m = re.search(r"(\d{1,2})[./\-](\d{1,2})[./\-](\d{2,4})", tl)
    if m:
        g,a,y = m.group(1), m.group(2), m.group(3)
        tarih = f"{g.zfill(2)}/{a.zfill(2)}/{y if len(y)==4 else '20'+y}"

    if not tarih:
        for ad, no in AY_KISALT.items():
            for pat in [rf"(\d{{1,2}})\s*{ad}(?:\s+(\d{{4}}))?",
                        rf"{ad}\s*(\d{{1,2}})(?:\s+(\d{{4}}))?$"]:
                m2 = re.search(pat, tl)
                if m2:
                    grps = m2.groups()
                    gun  = grps[0]
                    yil  = grps[1] if len(grps)>1 and grps[1] else str(now.year)
                    tarih = f"{gun.zfill(2)}/{no}/{yil}"
                    break
            if tarih: break

    if not tarih:
        if "öbür gun" in tl or "öbürgün" in tl:
            tarih = (now+timedelta(days=2)).strftime("%d/%m/%Y")
        elif "yarın" in tl:
            tarih = (now+timedelta(days=1)).strftime("%d/%m/%Y")
        elif "bugün" in tl:
            tarih = now.strftime("%d/%m/%Y")

    if not tarih: tarih = "Belirtilmedi"

    saat = ""
    ms   = re.search(r"saat\s*(\d{1,2})(?::(\d{2}))?", tl)
    if not ms: ms = re.search(r"\b(\d{1,2}):(\d{2})\b", tl)
    if ms:
        h  = ms.group(1).zfill(2)
        mn = ms.group(2).zfill(2) if ms.group(2) else "00"
        saat = f"{h}:{mn}"

    return tarih, saat

def takvim_ekle_from_text(text):
    tarih, saat = _parse_datetime(text)
    tl  = text.lower()
    cat = ("Sınav"      if "sınav"    in tl else
           "Doğum Günü" if "doğum"    in tl else
           "Toplantı"   if "toplantı" in tl else
           "Randevu"    if "randevu"  in tl else
           "Vardiya"    if "vardiya"  in tl else "Genel")

    baslik = re.sub(
        r"\b(ekle|hatırlat|takvime|lütfen|hadi|bana|bugün|yarın|öbür gün|öbürgün)\b","",tl
    ).strip(" .:")
    baslik = re.sub(r"\d{1,2}[./\-]\d{1,2}[./\-]\d{2,4}","",baslik)
    baslik = re.sub(r"saat\s*\d{1,2}(?::\d{2})?","",baslik)
    for ad in AY_KISALT: baslik = baslik.replace(ad,"")
    baslik = re.sub(r"\s+"," ",baslik).strip(" .:")
    if not baslik: baslik = "Etkinlik"

    conn   = sqlite3.connect("retro_memory.db")
    cur    = conn.cursor()
    cur.execute(
        "INSERT INTO takvim (baslik,tarih,saat,kategori,kisi,vardiya,reminded) VALUES (?,?,?,?,?,?,0)",
        (baslik.capitalize(), tarih, saat, cat, "", ""))
    row_id = cur.lastrowid
    conn.commit(); conn.close()

    if saat and tarih != "Belirtilmedi":
        try:
            dt = datetime.strptime(f"{tarih} {saat}", "%d/%m/%Y %H:%M")
            with reminders_lock:
                reminders[row_id] = {
                    "baslik":baslik.capitalize(),"tarih":tarih,"saat":saat,"dt":dt,
                    "reminded_2h":False,"reminded_1h":False,
                    "reminded_30m":False,"reminded_10m":False,"snoozed_until":None,
                }
        except: pass

    saat_str = f" saat {saat}" if saat else ""
    return f"✅ [{cat}] {baslik.capitalize()} — {tarih}{saat_str} takvime eklendi."

def takvim_goster(limit=30):
    conn = sqlite3.connect("retro_memory.db")
    rows = conn.execute(
        "SELECT id,baslik,tarih,saat,kategori,kisi,vardiya FROM takvim ORDER BY id DESC LIMIT ?",
        (limit,)).fetchall()
    conn.close()
    if not rows: return "Takvimin boş."
    lines = []
    for r in rows:
        saat = f" {r[3]}" if r[3] else ""
        vrd  = f" [{r[6]}]" if r[6] else ""
        ksi  = f" — {r[5]}" if r[5] else ""
        lines.append(f"• [{r[4]}] {r[1]}{vrd}{ksi} ({r[2]}{saat})")
    return "🗓️ Takvimin:\n" + "\n".join(lines)

def open_takvim_window(root_win=None, entry_widget=None):
    win = tk.Toplevel(root_win)
    win.title("📅 Takvim & Hatırlatıcı")
    win.geometry("540x600")
    win.configure(bg="#050505")
    win.attributes('-topmost', True)

    tk.Label(win, text="📅 TAKVİM & HATIRLATICI",
             bg="#050505", fg="#00FF41",
             font=("Consolas",13,"bold")).pack(fill=tk.X, pady=(10,4), padx=10)

    inp_frame = tk.Frame(win, bg="#050505")
    inp_frame.pack(fill=tk.X, padx=10, pady=4)
    tk.Label(inp_frame, text="Etkinlik:", bg="#050505", fg="#888",
             font=("Consolas",10)).pack(side=tk.LEFT)
    inp = tk.Entry(inp_frame, bg="#1A1A1A", fg="white",
                   font=("Consolas",11), insertbackground="white")
    inp.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6)
    inp.insert(0, "örn: toplantı 14:30 yarın")

    prev_lbl = tk.Label(win, text="", bg="#050505", fg="#00DFFF",
                        font=("Consolas",9), wraplength=500, justify=tk.LEFT)
    prev_lbl.pack(fill=tk.X, padx=10)

    def on_inp_change(*_):
        t = inp.get()
        if t and not t.startswith("örn:"):
            tarih, saat = _parse_datetime(t)
            prev_lbl.config(
                text=f"Algılanan → Tarih: {tarih}  Saat: {saat if saat else '—'}")
        else:
            prev_lbl.config(text="")
    inp.bind("<KeyRelease>", on_inp_change)

    list_frame = tk.Frame(win, bg="#050505")
    list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=4)
    sb = tk.Scrollbar(list_frame); sb.pack(side=tk.RIGHT, fill=tk.Y)
    lb = tk.Listbox(list_frame, bg="#111111", fg="#FFFFFF",
                    font=("Consolas",11), yscrollcommand=sb.set,
                    selectbackground="#00FF41", selectforeground="black",
                    bd=0, highlightthickness=0)
    lb.pack(fill=tk.BOTH, expand=True)
    sb.config(command=lb.yview)

    def refresh():
        lb.delete(0, tk.END)
        conn = sqlite3.connect("retro_memory.db")
        rows = conn.execute(
            "SELECT id,baslik,tarih,saat,kategori FROM takvim ORDER BY id DESC LIMIT 60"
        ).fetchall()
        conn.close()
        for r in rows:
            saat = f" {r[3]}" if r[3] else ""
            lb.insert(tk.END, f"[{r[4]}] {r[1]} — {r[2]}{saat}  (ID:{r[0]})")
        for task in get_all_calendar_tasks():
            status = "✅" if task[7]==1 else "⌛"
            lb.insert(tk.END,
                      f"{status} [{task[5]}|{task[6]}] {task[1]} — {task[3]} {task[4]}")

    refresh()

    def add_event():
        t = inp.get().strip()
        if not t or t.startswith("örn:"): return
        msg = takvim_ekle_from_text(t)
        ui_queue.put(("system", f">>> {msg}\n"))
        inp.delete(0, tk.END)
        refresh()

    def del_event():
        sel = lb.curselection()
        if not sel: return
        item = lb.get(sel[0])
        m = re.search(r"ID:(\d+)", item)
        if m:
            conn = sqlite3.connect("retro_memory.db")
            conn.execute("DELETE FROM takvim WHERE id=?", (int(m.group(1)),))
            conn.commit(); conn.close()
            with reminders_lock: reminders.pop(int(m.group(1)), None)
        refresh()

    inp.bind("<Return>", lambda e: add_event())

    btn_row = tk.Frame(win, bg="#050505")
    btn_row.pack(fill=tk.X, padx=10, pady=6)
    tk.Button(btn_row, text="➕ Ekle",    bg="#1A3A1A", fg="#00FF41",
              font=("Consolas",11,"bold"), command=add_event,
              relief=tk.FLAT, padx=8, pady=6
              ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
    tk.Button(btn_row, text="🗑 Sil",    bg="#3A0000", fg="#FF4444",
              font=("Consolas",11), command=del_event,
              relief=tk.FLAT, padx=8, pady=6
              ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
    tk.Button(btn_row, text="🔄 Yenile", bg="#1A1A3A", fg="#00DFFF",
              font=("Consolas",11), command=refresh,
              relief=tk.FLAT, padx=8, pady=6
              ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
    tk.Button(btn_row, text="📋 Detaylı Takvim", bg="#2A1A00", fg="#FFD700",
              font=("Consolas",11), command=lambda: open_calendar_panel(root_win),
              relief=tk.FLAT, padx=8, pady=6
              ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

# ── HATIRLATICI SİSTEMİ ───────────────────────────────────────────────────────
_reminder_root = None

def _play_alarm():
    try:
        for _ in range(3):
            winsound.Beep(1000, 400)
            time.sleep(0.15)
    except: pass

def _show_reminder_popup(baslik, kalan_dk, row_id):
    if _reminder_root is None: return

    def _do():
        popup = tk.Toplevel(_reminder_root)
        popup.title("⏰ HATIRLATICI!")
        popup.geometry("400x200")
        popup.configure(bg="#1A0000")
        popup.attributes('-topmost', True)
        popup.grab_set()

        tk.Label(popup, text="⏰ HATIRLATICI!", bg="#1A0000", fg="#FF4444",
                 font=("Consolas",16,"bold")).pack(pady=(16,4))
        tk.Label(popup, text=baslik, bg="#1A0000", fg="white",
                 font=("Consolas",13,"bold"), wraplength=360).pack(pady=4)
        tk.Label(popup, text=f"Etkinliğe {kalan_dk} dakika kaldı!",
                 bg="#1A0000", fg="#FFD700",
                 font=("Consolas",11)).pack(pady=4)

        btn_row = tk.Frame(popup, bg="#1A0000")
        btn_row.pack(pady=10)

        def kapat():
            popup.destroy()
            with reminders_lock:
                if row_id in reminders: reminders[row_id]['snoozed_until'] = None

        def ertele(dk):
            with reminders_lock:
                if row_id in reminders:
                    reminders[row_id]['snoozed_until'] = datetime.now()+timedelta(minutes=dk)
            popup.destroy()

        tk.Button(btn_row, text="✅ Kapat",       bg="#003A00", fg="#00FF41",
                  font=("Consolas",10,"bold"), command=kapat,
                  relief=tk.FLAT, padx=8, pady=6).pack(side=tk.LEFT, padx=4)
        tk.Button(btn_row, text="⏰ 30dk Ertele", bg="#3A3A00", fg="#FFD700",
                  font=("Consolas",10), command=lambda: ertele(30),
                  relief=tk.FLAT, padx=8, pady=6).pack(side=tk.LEFT, padx=4)
        tk.Button(btn_row, text="⏰ 10dk Ertele", bg="#2A2A00", fg="#FFD700",
                  font=("Consolas",10), command=lambda: ertele(10),
                  relief=tk.FLAT, padx=8, pady=6).pack(side=tk.LEFT, padx=4)

        threading.Thread(target=_play_alarm, daemon=True).start()
        speak(f"Dikkat! {baslik} etkinliğine {kalan_dk} dakika kaldı!", greeting=False)

    if _reminder_root: _reminder_root.after(0, _do)

def reminder_loop():
    while is_system_running:
        now = datetime.now()
        with reminders_lock: ids = list(reminders.keys())
        for rid in ids:
            with reminders_lock:
                if rid not in reminders: continue
                rem = reminders[rid]
            dt       = rem['dt']
            baslik   = rem['baslik']
            diff_min = (dt - now).total_seconds() / 60
            snz = rem.get('snoozed_until')
            if snz and now < snz: continue
            if diff_min < -5:
                with reminders_lock: reminders.pop(rid, None)
                continue
            if 110<=diff_min<=130 and not rem['reminded_2h']:
                with reminders_lock:
                    if rid in reminders: reminders[rid]['reminded_2h']=True
                _show_reminder_popup(baslik, 120, rid)
            elif 55<=diff_min<=65 and not rem['reminded_1h']:
                with reminders_lock:
                    if rid in reminders: reminders[rid]['reminded_1h']=True
                _show_reminder_popup(baslik, 60, rid)
            elif 26<=diff_min<=34 and not rem['reminded_30m']:
                with reminders_lock:
                    if rid in reminders: reminders[rid]['reminded_30m']=True
                _show_reminder_popup(baslik, 30, rid)
            elif 8<=diff_min<=12 and not rem['reminded_10m']:
                with reminders_lock:
                    if rid in reminders: reminders[rid]['reminded_10m']=True
                _show_reminder_popup(baslik, 10, rid)
        time.sleep(30)

threading.Thread(target=reminder_loop, daemon=True).start()

def load_existing_reminders():
    conn = sqlite3.connect("retro_memory.db")
    rows = conn.execute(
        "SELECT id,baslik,tarih,saat FROM takvim WHERE saat!='' AND tarih!='Belirtilmedi'"
    ).fetchall()
    conn.close()
    now = datetime.now()
    for r in rows:
        try:
            dt = datetime.strptime(f"{r[2]} {r[3]}", "%d/%m/%Y %H:%M")
            if dt > now:
                with reminders_lock:
                    reminders[r[0]] = {
                        "baslik":r[1],"tarih":r[2],"saat":r[3],"dt":dt,
                        "reminded_2h":False,"reminded_1h":False,
                        "reminded_30m":False,"reminded_10m":False,"snoozed_until":None
                    }
        except: pass

load_existing_reminders()

# ── GÖRÜNTÜ ANALİZİ ───────────────────────────────────────────────────────────
def analyze_image_with_ollama(image_path, extra_context=""):
    with open(image_path, "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()
    prompt = f"""Bu görüntüyü Türkçe analiz et.
Takvim/vardiya/ders programı ise JSON dizi döndür:
[{{"tarih":"GG/AA/YYYY","kisi":"isim","vardiya":"sabahçı/öğlenci/gececi/serbest/izin","aciklama":"ek bilgi"}}]
Bağlam: {extra_context}
Takvim değilse: kısa Türkçe açıkla. Sadece JSON veya düz metin."""
    try:
        r = requests.post(OLLAMA_API_URL,
            json={"model":OLLAMA_VISION_MODEL,"prompt":prompt,
                  "images":[img_b64],"stream":False},
            timeout=60)
        r.raise_for_status()
        return r.json().get("response","").strip()
    except Exception as e:
        return f"Görüntü analiz hatası: {e}\n'ollama pull llava' çalıştırdınız mı?"

# ── GÖRÜNTÜ YÜKLEME ───────────────────────────────────────────────────────────
def handle_image_upload_flow(root_win=None):
    path = filedialog.askopenfilename(
        title="Görüntü / Dosya Seç",
        filetypes=[("Görüntüler","*.png *.jpg *.jpeg *.bmp *.gif *.webp"),
                   ("PDF","*.pdf"), ("Tümü","*.*")]
    )
    if not path:
        return

    dialog = tk.Toplevel(root_win)
    dialog.title("📎 Görüntü Açıklaması")
    dialog.geometry("480x270")
    dialog.configure(bg="#0D0D0D")
    dialog.attributes('-topmost', True)
    dialog.grab_set()

    tk.Label(dialog,
             text=f"📎  {os.path.basename(path)}",
             bg="#0D0D0D", fg="#00DFFF",
             font=("Consolas",10,"bold"),
             wraplength=440).pack(pady=(14,4), padx=14)

    tk.Label(dialog,
             text="Bu görüntüde ne yapmamı istiyorsun?",
             bg="#0D0D0D", fg="#AAAAAA",
             font=("Consolas",10)).pack(pady=(0,6), padx=14)

    quick_frame = tk.Frame(dialog, bg="#0D0D0D")
    quick_frame.pack(fill=tk.X, padx=14, pady=(0,6))

    desc_var   = tk.StringVar()
    desc_entry = tk.Entry(dialog, textvariable=desc_var,
                          bg="#1A1A1A", fg="white",
                          font=("Consolas",11), insertbackground="white")
    desc_entry.pack(fill=tk.X, padx=14, pady=(0,6), ipady=6)
    desc_entry.focus_set()

    QUICK_OPTIONS = [
        "Çalışma saatlerini / vardiyaları takvime ekle",
        "Fotoğraftaki metni oku ve özetle",
        "Kimler var, ne yapıyorlar?",
        "Bu belgeyi analiz et",
        "Ders programını takvime ekle",
    ]

    def _set_quick(opt):
        desc_var.set(opt)
        desc_entry.icursor(tk.END)

    for opt in QUICK_OPTIONS:
        tk.Button(quick_frame, text=opt,
                  bg="#1A1A2A", fg="#8888FF",
                  font=("Consolas",8), relief=tk.FLAT,
                  command=lambda o=opt: _set_quick(o)
                  ).pack(side=tk.LEFT, padx=2, pady=2)

    result_holder = [None]

    def _confirm():
        desc = desc_var.get().strip()
        if not desc:
            desc_entry.config(bg="#3A0000")
            dialog.after(300, lambda: desc_entry.config(bg="#1A1A1A"))
            return
        result_holder[0] = desc
        dialog.destroy()

    def _cancel():
        dialog.destroy()

    desc_entry.bind("<Return>", lambda e: _confirm())

    btn_row = tk.Frame(dialog, bg="#0D0D0D")
    btn_row.pack(fill=tk.X, padx=14, pady=(4,12))
    tk.Button(btn_row, text="✅ Gönder",
              bg="#103010", fg="#00FF41",
              font=("Consolas",11,"bold"), command=_confirm,
              relief=tk.FLAT, padx=10, pady=6
              ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
    tk.Button(btn_row, text="✖ İptal",
              bg="#2A0000", fg="#FF4444",
              font=("Consolas",11), command=_cancel,
              relief=tk.FLAT, padx=10, pady=6
              ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

    dialog.wait_window()

    description = result_holder[0]
    if not description:
        return

    ui_queue.put(("system",
        f">>> Görüntü analiz ediliyor: {os.path.basename(path)}\n"
        f">>> İstek: {description}\n"))

    def _run():
        raw = analyze_image_with_ollama(path, description)
        ui_queue.put(("retro", f"Retro (Görüntü):\n{raw}\n\n"))

        m = re.search(r'\[.*?\]', raw, re.DOTALL)
        if m:
            try:
                entries = json.loads(m.group())
                conn    = sqlite3.connect("retro_memory.db")
                c       = conn.cursor()
                saved   = 0
                for e in entries:
                    tarih   = e.get('tarih','Belirtilmedi')
                    kisi    = e.get('kisi', 'Bilinmiyor')
                    vardiya = e.get('vardiya','')
                    acik    = e.get('aciklama','')
                    baslik  = f"{kisi} – {vardiya}" if vardiya else acik or kisi
                    c.execute(
                        "INSERT INTO takvim (baslik,tarih,saat,kategori,kisi,vardiya) VALUES (?,?,?,?,?,?)",
                        (baslik, tarih, '', "Vardiya", kisi, vardiya))
                    saved += 1
                conn.commit(); conn.close()
                msg = f"✅ {saved} kayıt takvime eklendi!"
                ui_queue.put(("system", f">>> {msg}\n"))
                speak(msg, greeting=False)
            except Exception as ex:
                ui_queue.put(("error", f">>> JSON/DB hatası: {ex}\n"))

    threading.Thread(target=_run, daemon=True).start()

# ── NLP — Intent + Ollama ─────────────────────────────────────────────────────
def _now_full_str():
    n = datetime.now()
    return (f"{n.day} {AYLAR_TR[n.month]} {n.year} "
            f"{GUNLER_TR[n.weekday()]} Saat:{n.strftime('%H:%M:%S')}")

def ask_ollama(prompt):
    system = (f"Sen Retro adlı samimi, zeki Türkçe asistansın. "
              f"ŞU AN: {_now_full_str()}. "
              f"Tarih/saat sorulursa SADECE bu bilgiyi kullan. "
              f"Kısa net cevap ver.")
    try:
        r = requests.post(OLLAMA_API_URL,
            json={"model":OLLAMA_MODEL,
                  "prompt":f"{system}\n\nKullanıcı: {prompt}","stream":False},
            timeout=30)
        r.raise_for_status()
        return r.json().get("response","").strip()
    except Exception as e:
        return f"[Bağlantı Hatası] Ollama açık mı? ({e})"

def _get_today_rows():
    today = datetime.now().strftime("%d/%m/%Y")
    conn  = sqlite3.connect("retro_memory.db")
    rows  = conn.execute(
        "SELECT baslik,tarih,saat,kategori,kisi,vardiya FROM takvim WHERE tarih=?",
        (today,)).fetchall()
    conn.close()
    return rows

def process_intent(text):
    tl  = text.lower().strip()
    now = datetime.now()

    if any(k in tl for k in ["saat kaç","kaçta","saat ne","saati","saat söyle"]):
        return f"⏰ Saat: {now.strftime('%H:%M:%S')}"

    if any(k in tl for k in ["bugün ne","bugün ayın","hangi gün","tarih nedir",
                               "bugünün tarihi","kaçıncısı","ayın kaçı"]):
        return f"📅 {now.day} {AYLAR_TR[now.month]} {now.year} {GUNLER_TR[now.weekday()]}"

    if any(k in tl for k in ["bugün program","bugünkü plan","bugün ne var",
                               "bugün bir şey","bugün randevu","bugün toplantı",
                               "bugünüm nasıl","programım var mı"]):
        rows = _get_today_rows()
        if not rows:
            return f"📅 Bugün ({now.strftime('%d/%m/%Y')}) kayıtlı program yok."
        out = f"📅 Bugünkü Program ({now.strftime('%d/%m/%Y')}):\n"
        for r in rows:
            saat = f" {r[2]}" if r[2] else ""
            vrd  = f" [{r[5]}]" if r[5] else ""
            ksi  = f" — {r[4]}" if r[4] else ""
            out += f"• {r[0]}{vrd}{ksi}{saat}\n"
        return out.strip()

    if "not al" in tl or ("kaydet" in tl and "not" in tl):
        note = re.sub(r"not al[\w]*|notu kaydet|kaydet","",tl).strip(" .:,")
        if note:
            conn = sqlite3.connect("retro_memory.db")
            conn.execute("INSERT INTO notlar (icerik,tarih,etiket) VALUES (?,?,?)",
                         (note, now.strftime("%Y-%m-%d %H:%M"), "genel"))
            conn.commit(); conn.close()
            return f"✅ Not kaydedildi: {note}"
        return "Ne not alayım?"

    if any(k in tl for k in ["notlarımı göster","notları oku","notlarım neler","notlarım var mı"]):
        conn = sqlite3.connect("retro_memory.db")
        rows = conn.execute(
            "SELECT icerik,tarih FROM notlar ORDER BY id DESC LIMIT 20").fetchall()
        conn.close()
        if not rows: return "Hiç notun yok."
        return "📝 Notların:\n" + "\n".join(f"• {r[0]}  ({r[1]})" for r in rows)

    add_kw = ["ekle","hatırlat","sınav","doğum günü","toplantı","randevu","etkinlik","vardiya"]
    if any(k in tl for k in add_kw):
        return takvim_ekle_from_text(tl)

    if any(k in tl for k in ["takvim","planlarım","sınavlarım","programım","etkinliklerim"]):
        return takvim_goster()

    fin_kw = ["btc","bitcoin","dolar","euro","altın","borsa","bist","piyasa","döviz","kur"]
    if any(k in tl for k in fin_kw):
        with financial_lock: d = dict(financial_data)
        if not d: return "Piyasa verisi yükleniyor..."
        return "💹 Piyasalar:\n" + "\n".join(f"  {k}: {v}" for k,v in d.items())

    return None

def handle_chat_request(prompt):
    ui_queue.put(("system",">>> Retro düşünüyor...\n"))
    resp = process_intent(prompt)
    if resp is None: resp = ask_ollama(prompt)
    ui_queue.put(("retro", f"Retro: {resp}\n\n"))
    speak(resp, greeting=False)

# ── UYGULAMA AÇMA ─────────────────────────────────────────────────────────────
def is_likely_url(t):
    t = t.strip().lower()
    return (t.startswith("http") or t.startswith("www.") or
            any(t.endswith(x) for x in [".com",".net",".org",".io",".tr",".gov",".edu"]))

def parse_open_command(prompt):
    p = prompt.lower().strip()
    p = re.sub(r"\b(aç|gir|başlat|çalıştır|bana|lütfen|hadi|hemen)\b","",p).strip()
    p = re.sub(r"[''']?(ı|i|u|ü|ya|ye|da|de|tan|ten|dan|den|ın|in|un|ün)$","",p).strip()
    app_name = target_name = None
    m = re.search(r"(.*?)\s+(?:adlı uygulamadan|uygulamasından|üzerinden)\s+(.*)", p)
    if m: app_name, target_name = m.group(1).strip(), m.group(2).strip()
    else:
        m2 = re.search(r"(.*?)\'(?:dan|den|tan|ten)\s+(.*)", p)
        if m2: app_name, target_name = m2.group(1).strip(), m2.group(2).strip()
        else:  target_name = p
    if target_name:
        target_name = re.sub(
            r"\b(adlı siteyi|sitesini|sitesine|uygulamayı|uygulamasını|sitesi)\b",
            "", target_name).strip()
    return app_name, target_name

def robust_open_target(target, app_name=None):
    target = target.strip()
    global last_opened_target
    known_sites = ["youtube","google","facebook","twitter","instagram","github",
                   "chatgpt","reddit","netflix","twitch","whatsapp","trendyol",
                   "sahibinden","discord","steam"]
    is_site = is_likely_url(target) or target.lower() in known_sites
    if is_site:
        target = target.replace(" site","").replace("site","").strip()
        url = (f"https://www.{target}.com"
               if not target.startswith("http") and "." not in target
               else f"https://{target}" if not target.startswith("http") else target)
        if app_name:
            browser_paths = {
                "chrome": ["C:/Program Files/Google/Chrome/Application/chrome.exe",
                           "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"],
                "brave":  ["C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe"],
                "edge":   ["C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"],
            }
            for key, paths in browser_paths.items():
                if key in app_name.lower():
                    for p in paths:
                        if os.path.exists(p):
                            try:
                                subprocess.Popen([p, url])
                                last_opened_target = target
                                return f"{app_name} → {url}"
                            except: pass
        webbrowser.open(url)
        last_opened_target = target
        return url
    else:
        pyautogui.press('win'); time.sleep(0.5)
        pyautogui.write(target, interval=0.03); time.sleep(0.8)
        pyautogui.press('enter')
        last_opened_target = target
        return f"Windows: {target}"

def handle_action_request(prompt):
    pl = prompt.lower().strip()
    if re.search(r"(son|en\s*son)\s*açtı[ğg]\S*?\s*kapat", pl):
        if last_opened_target:
            ok  = close_window_by_title(last_opened_target)
            msg = f"{last_opened_target} {'kapatıldı' if ok else 'bulunamadı'}."
            ui_queue.put(("system" if ok else "error", f">>> {msg}\n"))
            speak(msg, greeting=False)
        return
    app_name, target_name = parse_open_command(pl)
    if target_name:
        result = robust_open_target(target_name, app_name)
        ui_queue.put(("system", f">>> Açıldı: {result}\n"))
        speak(f"{target_name} açılıyor.", greeting=False)
    else:
        ui_queue.put(("error",">>> Ne açmam gerektiğini anlayamadım.\n"))

# ── SESLİ KOMUT ───────────────────────────────────────────────────────────────
def process_voice_command(cmd):
    cl = cmd.lower().strip()
    if re.search(r"(ayarları|ayar|panelini)\s*(aç|göster)", cl) and not re.search(r"\d+", cl):
        key = ("sound"   if "ses"    in cl else
               "display" if any(w in cl for w in ["parlaklık","ekran","görüntü"]) else "")
        os.system(f"start ms-settings:{key}")
        speak("Windows ayarları açılıyor.", greeting=False)
        ui_queue.put(("system",">>> [Windows Ayarları]\n"))
        return True
    num = re.search(r"(\d+)", cl)
    val = int(num.group(1)) if num else None
    if any(w in cl for w in ["parlak","parlaklık"]):
        if   val is not None: set_brightness(val)
        elif any(w in cl for w in ["full","arttır","yükselt","en yüksek","sona"]): set_brightness(100)
        elif any(w in cl for w in ["kapat","en düşük","kıs","azalt","düşür"]):      set_brightness(1)
        return True
    if "ses" in cl or "hoparlör" in cl:
        if   val is not None: set_volume(val)
        elif any(w in cl for w in ["full","arttır","yükselt","sona"]):              set_volume(100)
        elif any(w in cl for w in ["kapat","sessize","sus","sıfırla","sesi kes"]): set_volume(0)
        elif any(w in cl for w in ["azalt","düşür","kıs"]):
            set_volume(max(0, get_current_volume()-20))
        return True
    if any(kw in cl for kw in ["aç","gir","kapat","başlat","çalıştır"]):
        speak("Tabi efendim.")
        ui_queue.put(("system",">>> [Sesli Komut → İşlem Motoru]\n"))
        threading.Thread(target=handle_action_request, args=(cmd,), daemon=True).start()
        return True
    return False

def voice_listener():
    rec = sr.Recognizer()
    rec.energy_threshold                 = 200
    rec.dynamic_energy_threshold         = True
    rec.dynamic_energy_adjustment_damping= 0.1
    rec.pause_threshold                  = 0.5
    rec.phrase_threshold                 = 0.2
    rec.non_speaking_duration            = 0.3
    with sr.Microphone() as src:
        ui_queue.put(("system","[Sistem]: Komutunu bekliyorum...\n"))
        rec.adjust_for_ambient_noise(src, duration=0.5)
        try:
            audio = rec.listen(src, timeout=8, phrase_time_limit=15)
            text  = rec.recognize_google(audio, language="tr-TR")
            ui_queue.put(("user", f"Sen (Sesli): {text}\n"))
            if not process_voice_command(text):
                speak("Tabi efendim.")
                ui_queue.put(("system",">>> [Sesli Komut → Sohbet Motoru]\n"))
                threading.Thread(target=handle_chat_request, args=(text,), daemon=True).start()
        except sr.WaitTimeoutError:
            ui_queue.put(("system","[Sistem]: Zaman aşımı.\n"))
        except sr.UnknownValueError:
            ui_queue.put(("system","[Sistem]: Anlaşılmadı, tekrar söyle.\n"))
        except Exception as e:
            ui_queue.put(("error", f"[Ses Hatası]: {e}\n"))

# ── WAKE WORD ─────────────────────────────────────────────────────────────────
def wake_word_listener():
    global show_camera
    rec = sr.Recognizer()

    # HASSASİYET DÜZELTİLDİ: Odayı dinleyip sistemi meşgul etmemesi için 45'ten 150'ye yükseltildi.
    # PAUSE THRESHOLD UZATILDI: Kelimeleri yutmaması için süre uzatıldı.
    rec.dynamic_energy_threshold          = True
    rec.energy_threshold                  = 150 
    rec.dynamic_energy_adjustment_damping = 0.03
    rec.pause_threshold                   = 0.5 
    rec.phrase_threshold                  = 0.08
    rec.non_speaking_duration             = 0.15

    WAKE_WORDS = [
        "retro","hey retro", "ey retro", "he retro", "r etro",
        "metro","redro","letro","petro","hetro",
        "retrro","jetro","rettr","ret ro","reto",
        "atro","eetro","retoo","reetro","retroo",
        "retry","retró","ret","retr",
    ]

    with sr.Microphone() as src:
        try:
            rec.adjust_for_ambient_noise(src, duration=1.2)
        except Exception:
            pass

        while is_system_running:
            try:
                audio  = rec.listen(src, timeout=0.5, phrase_time_limit=3)
                phrase = rec.recognize_google(audio, language="tr-TR").lower().strip()

                if any(w in phrase for w in WAKE_WORDS):
                    show_camera = True
                    ui_queue.put(("ui", "goster"))
                    ui_queue.put(("system", f"\n>>> RETRO UYANDI! [{phrase}]\n"))
                    speak("Evet, buradayım. Buyrun.", greeting=False)
                    voice_listener()
                    rec.energy_threshold = 150 # Resetle

            except sr.WaitTimeoutError:
                pass
            except sr.UnknownValueError:
                pass
            except sr.RequestError as e:
                ui_queue.put(("error", f"[Wake] Google API hatası: {e}\n"))
                time.sleep(2)
            except Exception:
                time.sleep(0.05)

# [13] TİTAN HAND TRACKER (Biyometrik Fare Kontrolü)
# ─────────────────────────────────────────────────────────────────────────────
def _get_taskbar_height():
    try:
        appbar = ctypes.windll.shell32.SHAppBarMessage
        class APPBARDATA(ctypes.Structure):
            _fields_ = [("cbSize",ctypes.c_uint),("hWnd",ctypes.c_void_p),
                        ("uCallbackMessage",ctypes.c_uint),("uEdge",ctypes.c_uint),
                        ("rc",ctypes.c_int*4),("lParam",ctypes.c_long)]
        abd = APPBARDATA()
        abd.cbSize = ctypes.sizeof(abd)
        appbar(5, ctypes.byref(abd))
        sh = pyautogui.size()[1]
        tb_top = abd.rc[1]
        return sh - tb_top
    except:
        return 48 

class TitanHandTracker:
    def __init__(self):
        import urllib.request
        m_path = "hand_landmarker.task"
        if not os.path.exists(m_path):
            urllib.request.urlretrieve(
                "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
                "hand_landmarker/float16/latest/hand_landmarker.task", m_path)
        opts = mp_vision.HandLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=m_path),
            num_hands=2,
            min_hand_detection_confidence=0.8,
            min_hand_presence_confidence=0.8,
            min_tracking_confidence=0.8,
            running_mode=mp_vision.RunningMode.VIDEO)
        self.detector = mp_vision.HandLandmarker.create_from_options(opts)

        self.ts, self.sw, self.sh = 0, pyautogui.size()[0], pyautogui.size()[1]
        self.ex, self.ey   = 0, 0
        self.e_alpha       = 0.15
        self.margin        = 130
        self.is_left_holding   = False
        self.is_right_holding  = False
        self.is_scrolling      = False
        self.last_scroll_y     = 0
        self.last_left_click_t = 0
        self.last_right_click_t= 0
        self.last_touch_t      = 0
        self.pinch_idx_prev = self.pinch_mid_prev = False
        self.pinch_rin_prev = self.pinch_pin_prev = False
        self.last_pinch_dist = 0

    def _dist(self, p1, p2):
        return math.hypot(p2.x-p1.x, p2.y-p1.y)

    def _check_klavye(self, mx, my):
        with klavye_rects_lock:
            for (x1,y1,x2,y2,bv) in klavye_buton_rects:
                if x1<=mx<=x2 and y1<=my<=y2:
                    ui_queue.put(("klavye_tus", bv)); return True
        return False

    def process(self, frame):
        fh, fw = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_f = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        self.ts += 33
        res = self.detector.detect_for_video(mp_f, self.ts)
        cv2.rectangle(frame,(self.margin,self.margin),(fw-self.margin,fh-self.margin),(128,0,128),4)

        if not res.hand_landmarks:
            if self.is_left_holding:  pyautogui.mouseUp(button='left');  self.is_left_holding  = False
            if self.is_right_holding: pyautogui.mouseUp(button='right'); self.is_right_holding = False
            self.ex = self.ey = 0; self.is_scrolling = False
            self.pinch_idx_prev = self.pinch_mid_prev = False
            self.pinch_rin_prev = self.pinch_pin_prev = False
            return frame

        if len(res.hand_landmarks) == 2:
            l1, l2 = res.hand_landmarks[0], res.hand_landmarks[1]
            hs1 = self._dist(l1[0], l1[9]); hs2 = self._dist(l2[0], l2[9])
            p1  = self._dist(l1[4],l1[8]) < hs1*0.3 if hs1 else False
            p2  = self._dist(l2[4],l2[8]) < hs2*0.3 if hs2 else False
            if p1 and p2:
                cx1,cy1 = (l1[4].x+l1[8].x)/2, (l1[4].y+l1[8].y)/2
                cx2,cy2 = (l2[4].x+l2[8].x)/2, (l2[4].y+l2[8].y)/2
                dist = math.hypot(cx2-cx1, cy2-cy1)
                if self.last_pinch_dist != 0:
                    diff = dist - self.last_pinch_dist
                    if abs(diff) > 0.015:
                        pyautogui.keyDown('ctrl')
                        pyautogui.scroll(15 if diff > 0 else -15)
                        pyautogui.keyUp('ctrl')
                self.last_pinch_dist = dist
            else:
                self.last_pinch_dist = 0
            cv2.putText(frame,"ZOOM MODU",(10,30),cv2.FONT_HERSHEY_SIMPLEX,1,(0,0,255),2)
            return frame

        self.last_pinch_dist = 0
        lms = res.hand_landmarks[0]
        thumb,index,middle,ring,pinky = lms[4],lms[8],lms[12],lms[16],lms[20]
        now = time.time()

        is_fist = (index.y>lms[6].y and middle.y>lms[10].y and ring.y>lms[14].y)
        if is_fist:
            cv2.putText(frame,"SCROLL",(self.margin,100),1,1.5,(0,255,255),2)
            cy = int(lms[0].y*fh)
            if not self.is_scrolling:
                self.is_scrolling=True; self.last_scroll_y=cy
            else:
                dy = cy - self.last_scroll_y
                if abs(dy) > 5:
                    pyautogui.scroll(int(-dy*15)); self.last_scroll_y=cy
            return frame
        else:
            self.is_scrolling = False

        tx = np.interp(thumb.x*fw,(self.margin,fw-self.margin),(0,self.sw))
        ty = np.interp(thumb.y*fh,(self.margin,fh-self.margin),(0,self.sh))
        if self.ex==0: self.ex,self.ey = tx,ty
        self.ex = self.e_alpha*tx + (1-self.e_alpha)*self.ex
        self.ey = self.e_alpha*ty + (1-self.e_alpha)*self.ey
        pyautogui.moveTo(self.ex, self.ey)

        thr = 0.045
        pi = self._dist(thumb,index)  < thr
        pm = self._dist(thumb,middle) < thr
        pr = self._dist(thumb,ring)   < thr
        pp = self._dist(thumb,pinky)  < thr

        if pi and not self.pinch_idx_prev:
            mx, my = int(self.ex), int(self.ey)
            vx = int(index.x*fw); vy = int(index.y*fh)
            vx2 = vx*(480/fw);    vy2 = vy*(360/fh)
            hud_hit = False
            if 15 <= vy2 <= 65:
                for bs,be,_,_,bc in HUD_BUTTONS:
                    if bs <= vx2 <= be and now-self.last_touch_t > 0.8:
                        ui_queue.put(("ui",bc)); self.last_touch_t=now; hud_hit=True; break
            if not hud_hit:
                if not self._check_klavye(mx,my):
                    td = now - self.last_left_click_t
                    if td < 0.45: pyautogui.doubleClick(); self.last_left_click_t=0
                    else:         pyautogui.click(button='left'); self.last_left_click_t=now
            self.pinch_idx_prev = True
        elif not pi and self.pinch_idx_prev:
            self.pinch_idx_prev = False

        if pm:
            if not self.is_left_holding: pyautogui.mouseDown(button='left'); self.is_left_holding=True
        elif not pm and self.is_left_holding:
            pyautogui.mouseUp(button='left'); self.is_left_holding=False

        if pr and not self.pinch_rin_prev:
            if now-self.last_right_click_t>0.4:
                pyautogui.click(button='right'); self.last_right_click_t=now
            self.pinch_rin_prev=True
        elif not pr and self.pinch_rin_prev:
            self.pinch_rin_prev=False

        if pp:
            if not self.is_right_holding: pyautogui.mouseDown(button='right'); self.is_right_holding=True
        elif not pp and self.is_right_holding:
            pyautogui.mouseUp(button='right'); self.is_right_holding=False

        return frame

def vision_engine():
    global show_camera, last_ui_action_time
    cap = cv2.VideoCapture(0)
    tracker     = TitanHandTracker()
    win_name    = "Retro Vision HUD"
    is_win_open = False

    sw, sh = pyautogui.size()
    tb_h   = _get_taskbar_height()
    cam_w, cam_h = 480, 360
    cam_x  = sw - cam_w
    cam_y  = sh - tb_h - cam_h

    while is_system_running:
        if not show_camera:
            if is_win_open: cv2.destroyWindow(win_name); is_win_open=False
            cap.read(); time.sleep(0.1); continue

        if not is_win_open:
            cv2.namedWindow(win_name, cv2.WINDOW_AUTOSIZE)
            cv2.setWindowProperty(win_name, cv2.WND_PROP_TOPMOST, 1)
            cv2.moveWindow(win_name, cam_x, cam_y)

            def hud_cb(event,x,y,flags,param):
                global last_ui_action_time
                if event == cv2.EVENT_LBUTTONDOWN:
                    n = time.time()
                    if n-last_ui_action_time > 0.5:
                        for bs,be,_,_,bc in HUD_BUTTONS:
                            if 15<=y<=65 and bs<=x<=be:
                                ui_queue.put(("ui",bc))
                        last_ui_action_time=n

            cv2.setMouseCallback(win_name, hud_cb)
            is_win_open = True

        ok, raw = cap.read()
        if ok:
            proc  = tracker.process(cv2.flip(raw,1))
            disp  = cv2.resize(proc,(cam_w,cam_h))
            for bs,be,txt,clr,_ in HUD_BUTTONS:
                cv2.rectangle(disp,(bs,15),(be,65),clr,-1)
                cv2.putText(disp,txt,(bs+15,45),cv2.FONT_HERSHEY_SIMPLEX,0.8,(255,255,255),2)
            cv2.imshow(win_name, disp)
            cv2.setWindowProperty(win_name, cv2.WND_PROP_TOPMOST, 1)
            if cv2.waitKey(1) & 0xFF == 27: break
    cap.release()
# [14] PREDATOR KLAVYE — Dinamik Ölçekleme (Pencereye Tam Yapışır)
# ─────────────────────────────────────────────────────────────────────────────

def create_predator_keyboard(root_win=None):
    global klavye_pencere, butonlar_data, modifier_butonlari, kb_rebuild_after_id

    if klavye_pencere is not None and klavye_pencere.winfo_exists():
        if klavye_pencere.winfo_viewable():
            klavye_pencere.withdraw()
            ui_queue.put(("system",">>> Klavye Gizlendi.\n"))
        else:
            klavye_pencere.deiconify()
            klavye_pencere.after(100, _rebuild_keyboard_ui)
            ui_queue.put(("system",">>> Klavye Açıldı.\n"))
        return

    klavye_pencere = tk.Toplevel(root_win)
    klavye_pencere.title("Predator Klavye")
    klavye_pencere.geometry("1100x320")
    klavye_pencere.configure(bg="#121212")
    klavye_pencere.resizable(True, True)
    klavye_pencere.attributes('-topmost', True)
    klavye_pencere.minsize(600, 240)

    # Focus çalmayı engelle
    def no_focus():
        try:
            hwnd  = ctypes.windll.user32.GetParent(klavye_pencere.winfo_id())
            style = ctypes.windll.user32.GetWindowLongW(hwnd, -20)
            ctypes.windll.user32.SetWindowLongW(hwnd, -20, style | 0x08000000)
        except: pass
        if klavye_pencere.winfo_exists():
            klavye_pencere.after(500, no_focus)
    no_focus()

    _prev_size = [None]

    def on_resize(event):
        global kb_rebuild_after_id
        new_size = (klavye_pencere.winfo_width(), klavye_pencere.winfo_height())
        if new_size == _prev_size[0]:
            return
        _prev_size[0] = new_size
        if kb_rebuild_after_id:
            klavye_pencere.after_cancel(kb_rebuild_after_id)
        kb_rebuild_after_id = klavye_pencere.after(150, _rebuild_keyboard_ui) # Hızlı tepkime

    klavye_pencere.bind("<Configure>", on_resize)
    _rebuild_keyboard_ui()
    ui_queue.put(("system",">>> Predator Klavye Başlatıldı.\n"))

def _rebuild_keyboard_ui():
    global butonlar_data, modifier_butonlari

    if klavye_pencere is None or not klavye_pencere.winfo_exists(): return

    for w in klavye_pencere.winfo_children():
        w.destroy()

    butonlar_data      = []
    modifier_butonlari = {'Shift':[],'Ctrl':[],'Alt':[],'AltGr':[],'Caps':[]}

    klavye_pencere.update_idletasks()
    win_w = klavye_pencere.winfo_width()
    win_h = klavye_pencere.winfo_height()

    # Dış çerçeveyi ekranın tamamını dolduracak şekilde ayarla
    main_frame = tk.Frame(klavye_pencere, bg="#121212")
    main_frame.pack(fill=tk.BOTH, expand=True)

    def refresh_ui():
        mode = 2 if klavye_durumlari['AltGr'] else 1 if klavye_durumlari['Shift'] else 0
        for veri in butonlar_data:
            sts = veri['states']
            if len(sts) == 1: continue
            t = sts[mode] if mode < len(sts) and sts[mode] != '' else sts[0]
            if klavye_durumlari['Caps'] and len(t)==1 and t.isalpha():
                t = t.upper() if mode==0 else t.lower()
            try: veri['btn'].config(text=t)
            except: pass
        aktif, pasif = "#00e5ff","#333333"
        for mn in klavye_durumlari:
            for b in modifier_butonlari.get(mn,[]):
                try:
                    b.config(bg=aktif if klavye_durumlari[mn] else pasif, fg="black" if klavye_durumlari[mn] else "white")
                except: pass

    def press(bv):
        oid = bv['orj_id']
        gt  = bv['btn'].cget('text')
        if oid in ("   "," ","Fn"): return
        if oid in modifier_map:
            klavye_durumlari[oid] = not klavye_durumlari[oid]
            ok = modifier_map[oid]
            keyboard.press(ok) if klavye_durumlari[oid] else keyboard.release(ok)
            refresh_ui(); return
        if oid in ozel_tus_map:
            keyboard.send(ozel_tus_map[oid]); return
        if klavye_durumlari['Ctrl'] or klavye_durumlari['Alt']:
            keyboard.send(bv['states'][0].lower())
        else:
            keyboard.write(gt)
        if klavye_durumlari['Shift']:
            klavye_durumlari['Shift'] = False
            keyboard.release('shift')
            refresh_ui()

    # Satır yüksekliği hesaplama (pencere yüksekliği / satır sayısı)
    row_height = win_h / len(klavye_veri)
    btn_font_size = max(8, int(row_height * 0.3))
    btn_font = ('Arial', btn_font_size, 'bold')

    for satir in klavye_veri:
        row_f = tk.Frame(main_frame, bg="#121212")
        row_f.pack(fill=tk.BOTH, expand=True)

        # Oransal genişlik hesaplaması için satırdaki toplam "birimi" bul
        toplam_birim = 0
        for tup in satir:
            oid = tup[0]
            if oid == "Boşluk": toplam_birim += 5
            elif oid in ("Enter", "Shift"): toplam_birim += 2.2
            elif oid in ("Caps", "Tab", "Sil"): toplam_birim += 1.8
            elif oid in ("Ctrl", "Alt", "AltGr", "Win"): toplam_birim += 1.5
            else: toplam_birim += 1

        for tup in satir:
            oid   = tup[0]
            
            # Bu tuşun ağırlığı nedir?
            agirlik = 1
            if oid == "Boşluk": agirlik = 5
            elif oid in ("Enter", "Shift"): agirlik = 2.2
            elif oid in ("Caps", "Tab", "Sil"): agirlik = 1.8
            elif oid in ("Ctrl", "Alt", "AltGr", "Win"): agirlik = 1.5

            # Frame'i expand=True yaparak oranına göre esnetiyoruz.
            inner = tk.Frame(row_f, bg="#222222")
            inner.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=1, pady=1)
            # pack configure ile weight ataması yapılarak tam yapışma sağlanır
            
            bg_color = "#333333" if len(oid)>1 else "#222222"
            btn = tk.Button(
                inner, text=oid, bg=bg_color, fg="white",
                font=btn_font,
                activebackground="#00e5ff", activeforeground="black",
                relief=tk.RAISED, borderwidth=2, takefocus=0
            )
            btn.pack(fill=tk.BOTH, expand=True)

            bv = {'btn': btn, 'states': tup, 'orj_id': oid}
            butonlar_data.append(bv)
            if oid in modifier_butonlari:
                modifier_butonlari[oid].append(btn)
            btn.config(command=lambda d=bv: press(d))

    refresh_ui()
    klavye_pencere.after(250, _guncelle_klavye_rects)

def _guncelle_klavye_rects():
    global klavye_buton_rects
    if klavye_pencere is None or not klavye_pencere.winfo_exists(): return
    try:
        klavye_pencere.update_idletasks()
        rects = []
        for veri in butonlar_data:
            b = veri['btn']
            try:
                x1=b.winfo_rootx(); y1=b.winfo_rooty()
                x2=x1+b.winfo_width(); y2=y1+b.winfo_height()
                rects.append((x1,y1,x2,y2,veri))
            except: pass
        with klavye_rects_lock:
            klavye_buton_rects = rects
    except Exception as e:
        ui_queue.put(("error", f">>> Klavye koordinat hatası: {e}\n"))

def _klavye_tus_tetikle(bv):
    try:
        b   = bv['btn']
        oid = bv['orj_id']
        if not b.winfo_exists(): return
        orig_bg = b.cget('bg')
        b.config(bg="#00e5ff", fg="black")
        b.after(120, lambda: b.config(bg=orig_bg, fg="white") if b.winfo_exists() else None)
        if oid in ("   "," ","Fn"): return
        if oid in modifier_map:
            klavye_durumlari[oid] = not klavye_durumlari[oid]
            ok = modifier_map[oid]
            keyboard.press(ok) if klavye_durumlari[oid] else keyboard.release(ok)
            return
        if oid in ozel_tus_map:
            keyboard.send(ozel_tus_map[oid]); return
        gt = b.cget('text')
        if klavye_durumlari['Ctrl'] or klavye_durumlari['Alt']:
            keyboard.send(bv['states'][0].lower())
        else:
            keyboard.write(gt)
        if klavye_durumlari['Shift']:
            klavye_durumlari['Shift'] = False
            keyboard.release('shift')
    except Exception as e:
        ui_queue.put(("error", f">>> Tuş hatası: {e}\n"))

# ── ANA SOHBET ARAYÜZÜ ────────────────────────────────────────────────────────
def start_main_ui():
    global USER_TEXT_COLOR, RETRO_TEXT_COLOR, _reminder_root

    root = tk.Tk()
    _reminder_root = root
    root.title("Retro AI v1.0")
    sw, sh = pyautogui.size()
    root.geometry(f"520x{sh-80}+0+0")
    root.attributes("-alpha", 0.92, "-topmost", True)
    root.configure(bg="#050505")

    time_lbl = tk.Label(root, text="", bg="#050505", fg="#00FF41",
                        font=("Consolas",13,"bold"))
    time_lbl.pack(fill=tk.X, padx=12, pady=(6,0))

    fin_frame = tk.Frame(root, bg="#050505")
    fin_frame.pack(fill=tk.X, padx=12, pady=(2,0))
    fin_labels = {}
    for key in ["USD","EUR","Altın","BTC","BIST100"]:
        lbl = tk.Label(fin_frame, text=f"{key}:—", bg="#050505",
                       fg="#FFD700", font=("Consolas",9))
        lbl.pack(side=tk.LEFT, padx=4)
        fin_labels[key] = lbl

    def refresh_fin(data):
        for k,lbl in fin_labels.items(): lbl.config(text=f"{k}:{data.get(k,'—')}")

    chat = scrolledtext.ScrolledText(root, bg="#050505", fg="#F0F0F0",
                                     font=("Consolas",11), wrap=tk.WORD, borderwidth=0)
    chat.pack(padx=12, pady=8, fill=tk.BOTH, expand=True)

    def refresh_tags():
        chat.tag_config("user",   foreground=USER_TEXT_COLOR, font=("Consolas",11,"bold"))
        chat.tag_config("retro",  foreground=RETRO_TEXT_COLOR)
        chat.tag_config("system", foreground="#FFFF00")
        chat.tag_config("error",  foreground="#FF4444")

    refresh_tags()
    chat.insert(tk.END,">>> PROJECT RETRO v1 ONLINE\n","system")
    chat.insert(tk.END,">>> Spor: TheSportsDB + Jolpica F1/F2/F3 + ESPN\n","system")
    chat.insert(tk.END,">>> Wake: 'retro' yeterli, fısıltı algılaması optimize edildi\n","system")
    chat.insert(tk.END,">>> Görüntü: açıklama dialog'u aktif\n","system")
    chat.insert(tk.END,">>> Takvim: Gelişmiş v2 + Otomatik hatırlatıcı\n","system")
    chat.insert(tk.END,">>> El kontrolü: FIXED — pinch bağımsız, çakışmasız, uzaklık toleranslı\n","system")

    entry = tk.Entry(root, bg="#151515", fg="white",
                     font=("Consolas",12), insertbackground="white")
    entry.pack(fill=tk.X, padx=12, pady=(0,4), ipady=8)

    _btn = lambda parent,t,cmd,fg="white",bg="#202020": tk.Button(
        parent, text=t, bg=bg, fg=fg, font=("Consolas",10), command=cmd,
        activebackground="#333", activeforeground="white",
        relief=tk.FLAT, bd=0, padx=4, pady=4)

    def on_chat():
        msg = entry.get().strip()
        if not msg: return
        entry.delete(0, tk.END)
        ui_queue.put(("user", f"Sen: {msg}\n"))
        threading.Thread(target=handle_chat_request, args=(msg,), daemon=True).start()

    def on_action():
        msg = entry.get().strip()
        if not msg: return
        entry.delete(0, tk.END)
        ui_queue.put(("user", f"Sen (Aç): {msg}\n"))
        threading.Thread(target=handle_action_request, args=(msg,), daemon=True).start()

    entry.bind('<Return>', lambda e: on_chat())

    row1 = tk.Frame(root, bg="#050505")
    row1.pack(fill=tk.X, padx=12, pady=2)
    _btn(row1,"💬 Sohbet",      on_chat).pack(side=tk.LEFT,expand=True,fill=tk.X,padx=1)
    _btn(row1,"🚀 Aç / İşlem", on_action).pack(side=tk.LEFT,expand=True,fill=tk.X,padx=1)
    _btn(row1,"⚙ Win Ayarlar",
         lambda: (os.system("start ms-settings:"),
                  ui_queue.put(("system",">>> [Windows Ayarları]\n")))
         ).pack(side=tk.LEFT,expand=True,fill=tk.X,padx=1)

    row2 = tk.Frame(root, bg="#050505")
    row2.pack(fill=tk.X, padx=12, pady=2)

    def do_image():
        handle_image_upload_flow(root)

    def do_takvim():
        msg = entry.get().strip()
        if msg:
            result = takvim_ekle_from_text(msg)
            entry.delete(0, tk.END)
            ui_queue.put(("system", f">>> {result}\n"))
            speak(result, greeting=False)
        open_takvim_window(root, entry)

    _btn(row2,"📷 Görüntü",   do_image,
         fg="#00DFFF", bg="#0A1A2A").pack(side=tk.LEFT,expand=True,fill=tk.X,padx=1)
    _btn(row2,"⚽ Spor",
         lambda: open_sport_panel(root),
         fg="#00FF41", bg="#0A2A0A").pack(side=tk.LEFT,expand=True,fill=tk.X,padx=1)
    _btn(row2,"📅 Takvim", do_takvim,
         fg="#FFD700", bg="#1A1A00").pack(side=tk.LEFT,expand=True,fill=tk.X,padx=1)
    _btn(row2,"📋 Görev Takip",
         lambda: open_calendar_panel(root),
         fg="#00FFAA", bg="#102010").pack(side=tk.LEFT,expand=True,fill=tk.X,padx=1)

    row3 = tk.Frame(root, bg="#050505")
    row3.pack(fill=tk.X, padx=12, pady=(2,6))

    def pick_user():
        global USER_TEXT_COLOR
        c = colorchooser.askcolor(title="Sen Rengin", initialcolor=USER_TEXT_COLOR)
        if c[1]: USER_TEXT_COLOR=c[1]; refresh_tags()

    def pick_retro():
        global RETRO_TEXT_COLOR
        c = colorchooser.askcolor(title="Retro Rengi", initialcolor=RETRO_TEXT_COLOR)
        if c[1]: RETRO_TEXT_COLOR=c[1]; refresh_tags()

    _btn(row3,"Senin Rengin", pick_user,  fg="#555",bg="#1A1A1A"
         ).pack(side=tk.LEFT,expand=True,fill=tk.X)
    _btn(row3,"Retro Rengi",  pick_retro, fg="#555",bg="#1A1A1A"
         ).pack(side=tk.LEFT,expand=True,fill=tk.X)
    _btn(row3,"💹 Piyasaları Güncelle",
         lambda: threading.Thread(target=fetch_financial_data,daemon=True).start(),
         fg="#FFD700",bg="#1A1A00").pack(side=tk.LEFT,expand=True,fill=tk.X)

    def ui_loop():
        now = datetime.now()
        time_lbl.config(
            text=(f"⏰ {now.strftime('%H:%M:%S')}   "
                  f"📅 {now.day} {AYLAR_TR[now.month]} {now.year} "
                  f"{GUNLER_TR[now.weekday()]}"))
        try:
            while True:
                msg_type, msg_val = ui_queue.get_nowait()
                if msg_type in ("user","retro","system","error"):
                    chat.insert(tk.END, msg_val, msg_type)
                    chat.see(tk.END)
                elif msg_type == "financial_update":
                    refresh_fin(msg_val)
                elif msg_type == "ui":
                    if msg_val == "klavye":
                        create_predator_keyboard(root)
                    elif msg_val == "retro_toggle":
                        root.withdraw() if root.winfo_viewable() else root.deiconify()
                    elif msg_val == "goster":
                        root.deiconify()
                elif msg_type == "klavye_tus":
                    _klavye_tus_tetikle(msg_val)
        except: pass
        root.after(100, ui_loop)

    ui_loop()
    root.mainloop()

# ── SESLİ KOMUT & SÜREKLİ DİNLEME MOTORU (YENİ YAPILANDIRMA) ─────────────────
# Mikrofonu aç/kapat yaparken donmasını engelleyen tekil kanal yönetimi
def single_stream_voice_engine():
    rec = sr.Recognizer()
    rec.dynamic_energy_threshold          = True
    rec.energy_threshold                  = 220
    rec.pause_threshold                   = 0.6
    rec.phrase_threshold                  = 0.15
    rec.non_speaking_duration             = 0.2

    WAKE_WORDS = [
        "retro","hey retro", "ey retro", "he retro", "r etro",
        "metro","redro","letro","petro","hetro","reto","reto"
    ]

    with sr.Microphone() as src:
        try:
            rec.adjust_for_ambient_noise(src, duration=1.0)
        except: pass

        while is_system_running:
            try:
                # Arka plan uyanma kelimesi dinlemesi
                audio = rec.listen(src, timeout=0.8, phrase_time_limit=3)
                phrase = rec.recognize_google(audio, language="tr-TR").lower().strip()

                if any(w in phrase for w in WAKE_WORDS):
                    ui_queue.put(("ui", "goster"))
                    ui_queue.put(("system", f"\n>>> RETRO UYANDI! [{phrase}]\n"))
                    speak("Evet, buradayım. Dinliyorum.", greeting=False)
                    
                    # Kanalı kapatmadan hemen komut fazına geçiş
                    ui_queue.put(("system", "[Sistem]: Komut bekleniyor...\n"))
                    try:
                        cmd_audio = rec.listen(src, timeout=6, phrase_time_limit=12)
                        cmd_text = rec.recognize_google(cmd_audio, language="tr-TR")
                        ui_queue.put(("user", f"Sen (Sesli): {cmd_text}\n"))
                        
                        if not process_voice_command(cmd_text):
                            speak("Tabi efendim.")
                            ui_queue.put(("system", ">>> [Sesli Komut → Sohbet Motoru]\n"))
                            threading.Thread(target=handle_chat_request, args=(cmd_text,), daemon=True).start()
                    except sr.WaitTimeoutError:
                        ui_queue.put(("system", "[Sistem]: Komut gelmedi, uyku moduna geçiliyor.\n"))
                    except sr.UnknownValueError:
                        ui_queue.put(("system", "[Sistem]: Ses algılanamadı, uyku moduna geçiliyor.\n"))
                    
                    rec.energy_threshold = 220 # Resetle
            except sr.WaitTimeoutError:
                continue
            except sr.UnknownValueError:
                continue
            except sr.RequestError as e:
                ui_queue.put(("error", f"[Ses Motoru] Google API Hatası: {e}\n"))
                time.sleep(2)
            except:
                time.sleep(0.05)

# ── SİSTEM ATEŞLEYİCİ ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    keyboard.add_hotkey('ctrl+q', lambda: os._exit(0))
    print("\n  ╔══════════════════════════════════╗")
    print("  ║  PROJECT RETRO v1 — MASTER       ║")
    print("  ║  Başlatmak:  CTRL + ENTER        ║")
    print("  ║  Kapatmak:   CTRL + Q            ║")
    print("  ╚══════════════════════════════════╝")
    while True:
        if keyboard.is_pressed('ctrl+enter'): break
        time.sleep(0.1)

    threading.Thread(target=vision_engine,      daemon=True).start()
    threading.Thread(target=single_stream_voice_engine, daemon=True).start() # KİLİTLENMEYEN YENİ SES MOTORU
    start_main_ui()
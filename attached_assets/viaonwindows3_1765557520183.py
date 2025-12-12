#luna vergangenheit
import platform
import os
import json
import locale
import re
import datetime as dt
import asyncio
import pyaudio
import pygame
import inspect
from elevenlabs import ElevenLabs
from playsound import playsound
import pvrhino
import struct
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import webbrowser
from collections import deque
import time
import cohere
import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
import queue
import numpy as np
from scipy.signal import butter, lfilter
from phue import Bridge
from webuntis import Session
from datetime import datetime, timedelta
from operator import attrgetter
import librosa
import speech_recognition as sr
from telegram.ext import Application, MessageHandler, filters, CommandHandler, CallbackContext, CallbackQueryHandler
from telegram import Update
import telegram
import soundfile as sf
import wave
from openai import OpenAI
import sys
from flask import Flask, request, redirect, jsonify, abort, session
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from speechmatics.client import WebsocketClient
from speechmatics.models import ConnectionSettings
import subprocess
import logging
import requests
from pyngrok import ngrok, conf
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_from_directory # Füge send_from_directory hinzu
import luna_search  # Import für das neue Suchmodul

# Neue Groq-Imports für intelligentes STT
import io
import threading
from groq import Groq

# Initialisiere das luna_search Modul mit API Keys
def initialize_luna_search():
    """Initialisiert das luna_search Modul mit den API Keys aus der CONFIG"""
    try:
        luna_search.set_api_keys(
            CONFIG['LANGSEARCH_API_KEY'],
            CONFIG['COHERE_API_KEY']
        )
        print("luna_search Modul erfolgreich initialisiert")
    except Exception as e:
        print(f"Fehler beim Initialisieren des luna_search Moduls: {e}")

# ... andere imports ...
from functools import wraps # Falls noch nicht vorhanden
import collections
import io
import threading
from queue import Queue

# Try to import webrtcvad, fallback to energy-based VAD if not available
try:
    import webrtcvad
    WEBRTC_VAD_AVAILABLE = True
    print("✅ WebRTC VAD verfügbar - verwende robuste Spracherkennung")
except ImportError:
    WEBRTC_VAD_AVAILABLE = False
    print("⚠️ WebRTC VAD nicht verfügbar - verwende Energy-basierte Fallback-Erkennung")
    print("💡 Für bessere Ergebnisse: pip install webrtcvad")

# Google Cloud Speech ENTFERNT - nutzen jetzt Groq für STT
GOOGLE_STREAMING_AVAILABLE = False
import os
import psutil
import aiohttp  # Für GitHub Models API
# Für direkte HTTP-Anfragen an die Philips Hue Bridge
from hue_functions import load_hue_config, get_lights, set_light_state, set_light_brightness, find_group_by_name, get_groups, set_group_state, set_group_brightness

# ----------------------------------------
# Plattform erkennen (Windows oder Raspberry Pi)
# ----------------------------------------
IS_WINDOWS = platform.system() == "Windows"
IS_RASPBERRY_PI = platform.system() == "Linux" and os.path.exists("/proc/device-tree/model") and "Raspberry Pi" in open("/proc/device-tree/model").read()

# ----------------------------------------
# Konfigurationsvariablen (deine Keys)
# ----------------------------------------


CONFIG = {
    'GROQ_API_KEYS': [
        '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',
        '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',
        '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',
        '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',
    ],
    'CURRENT_GROQ_KEY_INDEX': 0,  # Index des aktuell verwendeten Keys
    'OPENAI_API_KEYS': [
        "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",
        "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"

    ],
    'CURRENT_OPENAI_KEY_INDEX': 0,  # Index des aktuell verwendeten Keys
    'GITHUB_MODELS_TOKEN': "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",  # GitHub PAT mit models scope
    'PORCUPINE_ACCESS_KEY': "s0QzydLhlK8j3DKzSbhkS8BwoAWsbp+KLHkCyj3hjnrMfkQkUxaFCg==",
    'SPOTIFY_REDIRECT_URI': 'http://localhost:8888/callback/',  # Nur Redirect URI behalten
    'COHERE_API_KEY': "FnJQCUVrVxfityCyn0mdCCExlioSquBd6towDe9X",
    'LANGSEARCH_API_KEY': "sk-79fc756f2bfe4e5c8634f80e237474c8",  # API Key für LangSearch
    'ELEVENLABS_API_KEYS': [
        "sk_5f38500bb75f6547f3461d5a483f4da77e48e69c4f95e06a",
        "sk_89e700f60ef385aae423ab212ac57003f125cc785cb8a854",
        "sk_231034696fdbe865690b32b3e0a2e688a29fdf7b050d34a5",
        "sk_e97c1e9741dfbf66cdfbe121fd26c96331b9f8ed73337ab8", 
        "sk_4f28f9adc04cc61a5161fdb792dff03a239db483542c5fc9",
        "sk_e97c1e9741dfbf66cdfbe121fd26c96331b9f8ed73337ab8",
        "sk_89e700f60ef385aae423ab212ac57003f125cc785cb8a854"
    ],
    'ELEVENLABS_VOICE_ID': "FGY2WhTYpPnrIDTdsKH5",
    'ELEVENLABS_MODEL_ID': "eleven_v3",
    'DEFAULT_DEVICE_NAME': None,  # Statt DEFAULT_DEVICE_ID
    'TELEGRAM_TOKEN': '7698441606:AAEb-F7NtxGoomzrGX6Wlrn5FzefQWuzdaQ',
    'SPEECHMATICS_API_KEY': '7698441606:AAEb-F7NtxGoomzrGX6Wlrn5FzefQWuzdaQ',  # Hier deinen API Key einfügen
    'TELEGRAM_CHAT_ID': 'your_telegram_chat_id',  # Hier müssen wir die Chat-ID konfigurieren
    'ersatz_name': '7798823763:AAEu2BYimn6j2jhTUs55O9IW-fT9ULh5dw8',
    'OPENWEATHER_API_KEY': '4d041d5eec55892e1846756c5d90df64',
    #"sk_b33f9e809c3147fa0832945a320b13a4e0600313e6056b72",
    'NGROK_AUTHTOKEN': "2vSDBAagzvEdE705j8MMDaSXH7N_3iFZdojizp9dG3aMKCbRw",
    'STATIC_DOMAIN': "better-starling-live.ngrok-free.app",
    'FLASK_PORT': 5000,
    'MAX_DEVICES': 3,
    'DEVICES_FILE': 'devices.json',
    'HUE_BRIDGE_IP': None,  # Philips Hue Bridge IP-Adresse (wird automatisch erkannt oder manuell eingestellt)
    'HUE_USERNAME': None,  # Philips Hue Bridge Username (wird erzeugt beim ersten Verbinden)
    'HUE_CONFIG_FILE': 'hue_config.json',  # Speicherort für Hue-Konfiguration
    'RHINO_ACCESS_KEY': "IIMv1avv63w7gOurD1Xn1c9gMgwVfCDAiX0QeAY22Z2CbGrNT1rBKg==",
    'RHINO_CONTEXT_PATH': "",
    'RHINO_MODEL_PATH': "",
}

# ----------------------------------------
# Plattformspezifische Pfade setzen
# ----------------------------------------
if IS_WINDOWS:
    CONFIG['RHINO_CONTEXT_PATH'] = "luna_de_windows_v3_0_0.rhn"
    CONFIG['RHINO_MODEL_PATH'] = "c:\\Users\\Samsung\\OneDrive - bbs me Otto-Brenner-Schule\\Python\\emma1\\luna26\\rhino_params_de.pv"
else:  # Raspberry Pi oder andere Linux-Systeme
    CONFIG['RHINO_CONTEXT_PATH'] = "/home/florian/emma_assistent/luna_de_raspberry-pi_v3_0_0.rhn"
    CONFIG['RHINO_MODEL_PATH'] = "/home/florian/emma_assistent/rhino_params_de.pv"

# ----------------------------------------
# Wake-Word-Dienst Konfiguration
# ----------------------------------------
WAKE_WORD_SERVICE = "rhino"  # Optionen: "rhino" oder "porcupine"

# Dynamische Imports für beide Wake-Word-Dienste beim Start
try:
    import pvrhino
    RHINO_AVAILABLE = True
    print("✅ Rhino für Wake-Word-Erkennung verfügbar")
except ImportError:
    RHINO_AVAILABLE = False
    print("⚠️ Rhino nicht verfügbar")

try:
    import pvporcupine
    PORCUPINE_AVAILABLE = True
    print("✅ Porcupine für Wake-Word-Erkennung verfügbar")
except ImportError:
    PORCUPINE_AVAILABLE = False
    print("⚠️ Porcupine nicht verfügbar")

# Überprüfe Verfügbarkeit und setze Standard-Dienst
if RHINO_AVAILABLE:
    WAKE_WORD_SERVICE = "rhino"
    print("🎯 Verwende Rhino als Wake-Word-Dienst")
elif PORCUPINE_AVAILABLE:
    WAKE_WORD_SERVICE = "porcupine"
    print("🎯 Verwende Porcupine als Wake-Word-Dienst")
else:
    WAKE_WORD_SERVICE = None
    print("❌ Kein Wake-Word-Dienst verfügbar - Spracherkennung deaktiviert")

# Neue Funktion für einheitliche Wake-Word-Konfiguration
def get_wake_word_config():
    """
    Gibt die Konfiguration für den gewählten Wake-Word-Dienst zurück
    """
    global WAKE_WORD_SERVICE  # Global-Deklaration an den Anfang verschieben
    
    if WAKE_WORD_SERVICE == "rhino" and RHINO_AVAILABLE:
        return get_rhino_config()
    elif WAKE_WORD_SERVICE == "porcupine" and PORCUPINE_AVAILABLE:
        return get_porcupine_config()
    elif RHINO_AVAILABLE:
        print("⚠️ Fallback zu Rhino")
        WAKE_WORD_SERVICE = "rhino"
        return get_rhino_config()
    elif PORCUPINE_AVAILABLE:
        print("⚠️ Fallback zu Porcupine")
        WAKE_WORD_SERVICE = "porcupine"
        return get_porcupine_config()
    else:
        print("❌ Kein Wake-Word-Dienst verfügbar")
        return None

# Neue Funktion zum Ändern des Wake-Word-Dienstes
def set_wake_word_service(service):
    """
    Ändert den Wake-Word-Dienst zur Laufzeit
    
    Args:
        service (str): "rhino" oder "porcupine"
    """
    global WAKE_WORD_SERVICE
    if service in ["rhino", "porcupine"]:
        WAKE_WORD_SERVICE = service
        print(f"🔄 Wake-Word-Dienst gewechselt zu: {service}")
        return True
    return False

# GPT Konfiguration direkt nach dem CONFIG Dictionary
GPT_CONFIG = {
    'use_4o': True,  # Standardmäßig gpt-4.1 verwenden
    'model': 'gpt-4.1-mini'  # gpt-4.1 als Standardmodell
}
NIGHTLY_CONFIG_FILE = "nightly_config.json"
nightly_settings = {
    "nightly_mode": False,
    "webuntis_username": "",
    "webuntis_password": "",
    "wake_before_minutes": 30,  # Statt "wake_time": "06:30"
    "wake_before_hours": 0,  # Neu hinzugefügt
    "nightly_work_hour": 18,    # New setting
    "nightly_work_minute": 19,   # New setting
    "reflection_hour": 17,      # Neue Einstellung für die Reflexionszeit
    "reflection_minute": 8,     # Neue Einstellung für die Reflexionszeit
    "wake_word_service": "rhino"  # Wake-Word-Dienst Einstellung
}

def load_nightly_settings():
    """Lädt die nightly_settings aus der Konfigurationsdatei."""
    global nightly_settings
    try:
        if os.path.exists(NIGHTLY_CONFIG_FILE):
            with open(NIGHTLY_CONFIG_FILE, 'r') as f:
                loaded_settings = json.load(f)
                nightly_settings.update(loaded_settings)
                print(f"✅ Nightly-Einstellungen geladen aus {NIGHTLY_CONFIG_FILE}")
        else:
            print(f"⚠️ Nightly-Konfigurationsdatei {NIGHTLY_CONFIG_FILE} nicht gefunden, verwende Standardwerte")
    except Exception as e:
        print(f"❌ Fehler beim Laden der nightly_settings: {e}")

def save_nightly_settings():
    """Speichert die nightly_settings in die Konfigurationsdatei."""
    try:
        with open(NIGHTLY_CONFIG_FILE, 'w') as f:
            json.dump(nightly_settings, f, indent=4)
        print(f"✅ Nightly-Einstellungen gespeichert in {NIGHTLY_CONFIG_FILE}")
    except Exception as e:
        print(f"❌ Fehler beim Speichern der nightly_settings: {e}")

# Lade nightly_settings beim Start
load_nightly_settings()

# Wake-Word-Dienst aus den geladenen Einstellungen setzen
WAKE_WORD_SERVICE = nightly_settings.get("wake_word_service", "rhino")
print(f"🎯 Wake-Word-Dienst beim Start: {WAKE_WORD_SERVICE}")

# Globales Flag für Programm-Neustart
restart_requested = False

async def monitor_restart():
    """Überwacht das Neustart-Flag und beendet den Event-Loop wenn gesetzt"""
    global restart_requested
    while True:
        await asyncio.sleep(1)  # Prüfe jede Sekunde
        if restart_requested:
            print("🔄 Neustart-Flag erkannt! Beende Event-Loop...")
            # Beende alle laufenden Tasks
            for task in asyncio.all_tasks():
                if task != asyncio.current_task():
                    task.cancel()
            # Beende den aktuellen Task
            asyncio.current_task().cancel()
            break
NIGHT_VOICE_ID = "rAmra0SCIYOxYmRNDSm3"
DAY_VOICE_ID = "FGY2WhTYpPnrIDTdsKH5"
NIGHT_START_HOUR = 20  # 20 Uhr
NIGHT_END_HOUR = 8    # 8 Uhr
VOLUME_THRESHOLD = 10000  # Schwellenwert für leise Sprache
REMINDER_FILE = "reminders.json"  # Datei für Erinnerungen
SONG_NICKNAMES_FILE = "song_nicknames.json"  # Datei für Song-Spitznamen
# HOMEWORK_FILE entfernt - verwende Reminders stattdessen

# ZENTRALE SICHERE FUNKTION zum Lesen der Reminder-Datei
def load_reminders_safe():
    """
    Lädt Erinnerungen sicher - mit automatischer Reparatur bei Fehlern
    """
    try:
        if not os.path.exists(REMINDER_FILE):
            # Datei existiert nicht - erstelle leere
            with open(REMINDER_FILE, "w", encoding="utf-8") as f:
                json.dump([], f)
            return []

        with open(REMINDER_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()

        if not content:
            # Datei leer - schreibe leeres Array
            with open(REMINDER_FILE, "w", encoding="utf-8") as f:
                json.dump([], f)
            return []

        # Parse JSON
        return json.loads(content)

    except json.JSONDecodeError as e:
        print(f"⚠️ Fehler beim Parsen von {REMINDER_FILE}: {e}")
        print("🔧 Repariere Datei automatisch...")

        # Backup erstellen falls Datei existiert
        if os.path.exists(REMINDER_FILE):
            backup_file = f"{REMINDER_FILE}.backup"
            try:
                shutil.copy(REMINDER_FILE, backup_file)
                print(f"✅ Backup erstellt: {backup_file}")
            except:
                pass

        # Neue leere Datei erstellen
        with open(REMINDER_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)

        return []

    except Exception as e:
        print(f"❌ Unerwarteter Fehler beim Laden von {REMINDER_FILE}: {e}")
        return []

# ZENTRALE SICHERE FUNKTION zum Speichern
def save_reminders_safe(reminders):
    """
    Speichert Erinnerungen sicher
    """
    try:
        with open(REMINDER_FILE, "w", encoding="utf-8") as f:
            json.dump(reminders, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"❌ Fehler beim Speichern von {REMINDER_FILE}: {e}")
        return False
SETUP_NONE = "NONE"
SETUP_UNTIS = "UNTIS"
SETUP_NIGHTLY = "NIGHTLY"
SETUP_SPOTIFY = "SPOTIFY"

# Schritte beim Spotify-Setup
SPOTIFY_STEP_NONE = "NONE"
SPOTIFY_STEP_INSTRUCTIONS = "INSTRUCTIONS"      # Noch nicht gestartet
SPOTIFY_STEP_ASK_CLIENT_ID = "ASK_CLIENT_ID"
SPOTIFY_STEP_ASK_CLIENT_SECRET = "ASK_CLIENT_SECRET"
SPOTIFY_STEP_DONE = "DONE"


# ----------------------------------------
# Globale Variablen
# ----------------------------------------
current_model = "gpt"  # Standardmodell
fast_mode = False

MODELS = {
    "cohere": "command-a-03-2025",
    "gpt": "gpt-4.1-mini"  # Standard ist gpt-4.1
}

GPT_FALLBACK = {
    "key_cooldowns": {},  # Speichert Timestamps für jeden Key
    "model_cooldown": {
        "last_4o_attempt": 0,  # Timestamp des letzten Versuchs mit gpt-4o
        "cooldown_hours": 10   # Wartezeit bis zum nächsten Versuch
    },
    "rate_limit_cooldown": 3600  # Cooldown in Sekunden (1 Stunde) für rate-limitierte Keys
}

chat_history = []  # Chat-History wird nun 24 Stunden behalten
chat_history_timestamps = []  # Timestamps für die Chat-History-Einträge
pending_memory_items = []  # Temporäre Speicherung für ausstehende Memory-Items

audio_buffer = deque(maxlen=32000 * 2)
speech_recognition_enabled = True
text_to_speech_enabled = True
current_track_info = {"track_name": None, "artist_name": None}
stop_tts_event = asyncio.Event()
noise_filtered_queue = queue.Queue()
user_top_tracks = []
user_recently_played = []

# NEUE CACHES: Alle Daten werden im Hintergrund aktualisiert
volume_cache = 0
memory_cache = []
# homework_cache entfernt - verwende Reminders stattdessen
last_recently_played_update = 0  # Timestamp, um stündliches Update zu steuern
# ----------------------------------------
# Phillips Hue Integration
# ----------------------------------------
hue_bridge = None
# ----------------------------------------
# NEU: Asynchroner "Wecker"/Timer
# ----------------------------------------
wecker_tasks = []  # Liste für mehrere Timer-Tasks
stop_alarm_event = asyncio.Event()
TIMER_FILE_PATH = "timer.json"

tomorrow_timetable_cache = ""  # NEU: Globale Variable für den Stundenplan

pending_reminders = []  # Liste für fällige Erinnerungen

pending_song_saves = {}

# Nach den globalen Variablen am Anfang der Datei
last_cleared_track = None  # Speichert den zuletzt gelöschten Track
playlist_cleared = False   # Flag, ob die Playlist geleert wurde

# Playlist-Session-Kontext (verhindert doppelte Leerung bei Mikrofon-Anfragen)
playlist_session_context = {
    "playlist_already_cleared": False,  # Flag, ob die Playlist bereits präventiv geleert wurde
    "microphone_session_active": False  # Flag, ob eine Mikrofon-Session aktiv ist
}

def log_playlist_session_context(action=""):
    """Debug-Logging für Playlist-Session-Context"""
    playlist_cleared = playlist_session_context.get("playlist_already_cleared", False)
    microphone_active = playlist_session_context.get("microphone_session_active", False)
    print(f"[Playlist-Session-Context] {action} - Playlist geleert: {playlist_cleared}, Mikrofon aktiv: {microphone_active}")

async def reset_playlist_session_context():
    """Setzt den Playlist-Session-Context zurück nach erfolgreichem Song-Abschluss"""
    global playlist_session_context
    playlist_session_context["playlist_already_cleared"] = False
    playlist_session_context["microphone_session_active"] = False
    print("[Playlist-Session-Context] Zurückgesetzt - bereit für nächste Session")

# Globale Variable für Telegram App (für Erinnerungen)
telegram_app = None

# Globale Variablen für Hausaufgaben
# homework_list und homework_notifications_sent entfernt - verwende Reminders stattdessen

async def get_raspberry_pi_diagnostics():
    """
    Schnelle Raspberry Pi Diagnose (max 0.5 Sekunden)
    Gibt Temperatur und WLAN-Ping zurück
    """
    diagnostics = {
        "platform": "Raspberry Pi",
        "temperature": "N/A",
        "ping": "N/A",
        "cpu_usage": "N/A",
        "memory_usage": "N/A"
    }
    
    try:
        # CPU Temperatur (nur auf Raspberry Pi verfügbar)
        try:
            with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
                temp_raw = int(f.read().strip())
                temp_celsius = temp_raw / 1000.0
                diagnostics["temperature"] = f"{temp_celsius:.1f}°C"
        except:
            # Fallback für andere Systeme
            try:
                temps = psutil.sensors_temperatures()
                if temps:
                    for name, entries in temps.items():
                        if entries:
                            diagnostics["temperature"] = f"{entries[0].current:.1f}°C"
                            break
            except:
                pass
        
        # CPU und Memory Usage (schnell)
        try:
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            diagnostics["cpu_usage"] = f"{cpu_percent:.1f}%"
            diagnostics["memory_usage"] = f"{memory.percent:.1f}%"
        except:
            pass
        
        # WLAN Ping (timeout 0.3s)
        try:
            import subprocess
            result = subprocess.run(
                ['ping', '-c', '1', '-W', '300', '8.8.8.8'],  # 300ms timeout
                capture_output=True,
                text=True,
                timeout=0.3
            )
            if result.returncode == 0:
                # Parse ping time aus der Ausgabe
                output = result.stdout
                if 'time=' in output:
                    ping_time = output.split('time=')[1].split(' ')[0]
                    diagnostics["ping"] = f"{ping_time}ms"
                else:
                    diagnostics["ping"] = "OK"
            else:
                diagnostics["ping"] = "Timeout"
        except:
            diagnostics["ping"] = "Error"
            
    except Exception as e:
        print(f"Diagnose-Fehler: {e}")
    
    return diagnostics

def save_timer_scheduled(wecker_datetime):
    """
    Speichert einen neuen Timer in timer.json
    Timer werden nach Ablaufzeit sortiert gespeichert
    """
    try:
        # Lade existierende Timer
        timers = []
        if os.path.exists(TIMER_FILE_PATH):
            try:
                with open(TIMER_FILE_PATH, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if content:
                        data = json.loads(content)
                        # Stelle sicher, dass wir eine Liste von Timern haben
                        if isinstance(data, dict):
                            timers = data.get("timers", [])
                        elif isinstance(data, list):
                            timers = data
            except json.JSONDecodeError as e:
                print(f"Fehler beim Parsen der Timer-Datei: {e}")
                # Backup der fehlerhaften Datei erstellen
                try:
                    import shutil
                    shutil.copy(TIMER_FILE_PATH, f"{TIMER_FILE_PATH}.backup")
                    print(f"Backup der fehlerhaften Timer-Datei erstellt")
                except Exception:
                    pass
                timers = []  # Starte mit leerer Liste
            except Exception as e:
                print(f"Fehler beim Laden der Timer-Datei: {e}")
                timers = []

        # Füge neuen Timer hinzu
        new_timer = {
            "timer_datetime": wecker_datetime.isoformat(),
            "created_at": dt.datetime.now().isoformat()
        }
        timers.append(new_timer)

        # Sortiere Timer nach Ablaufzeit
        timers.sort(key=lambda x: dt.datetime.fromisoformat(x["timer_datetime"]))

        # Speichere aktualisierte Timer
        with open(TIMER_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(timers, f, indent=4)  # Speichere direkt die Timer-Liste
            
        print(f"Timer erfolgreich gespeichert für {wecker_datetime}")

    except Exception as e:
        print(f"Kritischer Fehler beim Speichern des Timers: {e}")
        import traceback
        traceback.print_exc()


def load_timer_scheduled():
    """
    Lädt den nächsten aktiven Timer aus timer.json
    """
    if not os.path.exists(TIMER_FILE_PATH):
        return None

    try:
        with open(TIMER_FILE_PATH, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return None
                
            timers = json.loads(content)  # Parse den bereits gelesenen Content
            
            # Stelle sicher, dass wir eine Liste haben
            if isinstance(timers, dict):
                timers = timers.get("timers", [])

            if not timers:
                return None

            # Hole den ersten Timer (der am frühesten abläuft)
            next_timer = dt.datetime.fromisoformat(timers[0]["timer_datetime"])
            return next_timer

    except json.JSONDecodeError as e:
        print(f"Fehler beim Parsen der Timer-Datei: {e}")
        # Backup der fehlerhaften Datei erstellen
        try:
            import shutil
            shutil.copy(TIMER_FILE_PATH, f"{TIMER_FILE_PATH}.backup")
            print(f"Backup der fehlerhaften Timer-Datei erstellt")
        except Exception:
            pass
        return None
    except Exception as e:
        print(f"Kritischer Fehler beim Laden der Timer: {e}")
        import traceback
        traceback.print_exc()
        return None


async def get_weather(city, forecast_days=0):
    """
    Ruft Wetterdaten für eine bestimmte Stadt ab.
    
    Args:
        city (str): Name der Stadt
        forecast_days (int): 0 für aktuelles Wetter, 1-5 für Vorhersage
        
    Returns:
        dict: Wetterdaten oder Fehlermeldung
    """
    try:
        # API-Key aus Konfiguration laden
        api_key = CONFIG.get('OPENWEATHER_API_KEY')
        if not api_key:
            return {"error": "Kein OpenWeather API-Key konfiguriert"}
            
        # Basis-URL für die API
        base_url = "https://api.openweathermap.org/data/2.5"
        
        # Parameter für die Anfrage
        params = {
            "q": city,
            "appid": api_key,
            "units": "metric",  # Für Celsius und km/h
            "lang": "de"        # Deutsche Beschreibungen
        }
        
        # Entscheide ob aktuelles Wetter oder Vorhersage
        if forecast_days == 0:
            # Aktuelles Wetter
            endpoint = f"{base_url}/weather"
            response = await asyncio.get_event_loop().run_in_executor(
                None, lambda: requests.get(endpoint, params=params)
            )
            
            if response.status_code != 200:
                return {"error": f"API-Fehler: {response.status_code} - {response.text}"}
                
            data = response.json()
            
            # Formatiere die Antwort
            weather = {
                "city": data["name"],
                "description": data["weather"][0]["description"].capitalize(),
                "temperature": round(data["main"]["temp"]),
                "feels_like": round(data["main"]["feels_like"]),
                "humidity": data["main"]["humidity"],
                "wind_speed": round(data["wind"]["speed"] * 3.6, 1),  # m/s zu km/h
                "icon": data["weather"][0]["icon"],
                "timestamp": datetime.now().strftime("%H:%M"),
                "sunrise": datetime.fromtimestamp(data["sys"]["sunrise"]).strftime("%H:%M"),
                "sunset": datetime.fromtimestamp(data["sys"]["sunset"]).strftime("%H:%M")
            }
            
            return weather
            
        else:
            # Wettervorhersage
            endpoint = f"{base_url}/forecast"
            response = await asyncio.get_event_loop().run_in_executor(
                None, lambda: requests.get(endpoint, params=params)
            )
            
            if response.status_code != 200:
                return {"error": f"API-Fehler: {response.status_code} - {response.text}"}
                
            data = response.json()
            
            # Beschränke auf die angeforderten Tage (max 5)
            forecast_days = min(forecast_days, 5)
            
            # Gruppiere Vorhersagen nach Tag
            forecasts = {}
            today = datetime.now().date()
            
            for item in data["list"]:
                date = datetime.fromtimestamp(item["dt"]).date()
                day_diff = (date - today).days
                
                if 0 <= day_diff < forecast_days:
                    if day_diff not in forecasts:
                        forecasts[day_diff] = {
                            "date": date.strftime("%d.%m.%Y"),
                            "day_name": date.strftime("%A"),
                            "min_temp": float('inf'),
                            "max_temp": float('-inf'),
                            "descriptions": [],
                            "icons": []
                        }
                    
                    # Aktualisiere Min/Max Temperatur
                    temp = item["main"]["temp"]
                    forecasts[day_diff]["min_temp"] = min(forecasts[day_diff]["min_temp"], temp)
                    forecasts[day_diff]["max_temp"] = max(forecasts[day_diff]["max_temp"], temp)
                    
                    # Sammle Wetterbeschreibungen und Icons
                    desc = item["weather"][0]["description"].capitalize()
                    icon = item["weather"][0]["icon"]
                    
                    if desc not in forecasts[day_diff]["descriptions"]:
                        forecasts[day_diff]["descriptions"].append(desc)
                    
                    if icon not in forecasts[day_diff]["icons"]:
                        forecasts[day_diff]["icons"].append(icon)
            
            # Runde die Temperaturen
            for day in forecasts.values():
                day["min_temp"] = round(day["min_temp"])
                day["max_temp"] = round(day["max_temp"])
            
            return {
                "city": data["city"]["name"],
                "forecasts": list(forecasts.values())
            }
            
    except Exception as e:
        print(f"Fehler beim Abrufen des Wetters: {e}")
        return {"error": str(e)}

async def trigger_ifttt_webhook_google_maps(value1: str = None, value2: str = None, value3: str = None):
    """
    Triggert einen IFTTT Webhook mit bis zu drei Werten.

    Args:
        value1 (str, optional): Der erste Wert.
        value2 (str, optional): Der zweite Wert.
        value3 (str, optional): Der dritte Wert.

    Returns:
        dict: Ein Dictionary, das den Erfolg oder Misserfolg anzeigt.
    """
    ifttt_config_path = os.path.join(os.path.dirname(__file__), 'ifttt_tool.json')
    if not os.path.exists(ifttt_config_path):
        return {"error": "IFTTT Konfigurationsdatei nicht gefunden."}

    with open(ifttt_config_path, 'r') as f:
        config = json.load(f)

    url = config.get("url")
    if not url:
        return {"error": "URL nicht in der IFTTT-Konfiguration gefunden."}

    payload = config.get("default_payload", {})
    if value1 is not None:
        payload['value1'] = value1
    if value2 is not None:
        payload['value2'] = value2
    if value3 is not None:
        payload['value3'] = value3

    try:
        response = await asyncio.get_event_loop().run_in_executor(
            None, lambda: requests.post(url, json=payload)
        )
        if response.status_code == 200:
            return {"success": True, "message": "IFTTT-Webhook erfolgreich ausgelöst."}
        else:
            return {"error": f"Fehler beim Auslösen des IFTTT-Webhooks: {response.status_code} - {response.text}"}
    except Exception as e:
        return {"error": f"Fehler bei der Anfrage an IFTTT: {e}"}

async def trigger_ifttt_webhook_youtube_search(search_query: str, value2: str = None, value3: str = None):
    """
    Triggert einen IFTTT Webhook für YouTube-Suche mit einem Suchbegriff.
    Erstellt automatisch einen YouTube-Suchlink aus dem Suchbegriff.

    Args:
        search_query (str): Der Suchbegriff für YouTube.
        value2 (str, optional): Der zweite Wert.
        value3 (str, optional): Der dritte Wert.

    Returns:
        dict: Ein Dictionary, das den Erfolg oder Misserfolg anzeigt.
    """
    import urllib.parse
    
    ifttt_config_path = os.path.join(os.path.dirname(__file__), 'ifttt_youtube_tool.json')
    if not os.path.exists(ifttt_config_path):
        return {"error": "IFTTT YouTube Konfigurationsdatei nicht gefunden."}

    with open(ifttt_config_path, 'r') as f:
        config = json.load(f)

    url = config.get("url")
    if not url:
        return {"error": "URL nicht in der IFTTT-YouTube-Konfiguration gefunden."}

    # YouTube-Suchlink erstellen
    encoded_query = urllib.parse.quote(search_query)
    youtube_search_url = f"https://www.youtube.com/results?search_query={encoded_query}"

    payload = config.get("default_payload", {})
    payload['value1'] = youtube_search_url
    if value2 is not None:
        payload['value2'] = value2
    if value3 is not None:
        payload['value3'] = value3

    try:
        response = await asyncio.get_event_loop().run_in_executor(
            None, lambda: requests.post(url, json=payload)
        )
        if response.status_code == 200:
            return {"success": True, "message": f"YouTube-Suche erfolgreich ausgelöst für: {search_query}", "youtube_url": youtube_search_url}
        else:
            return {"error": f"Fehler beim Auslösen des YouTube-IFTTT-Webhooks: {response.status_code} - {response.text}"}
    except Exception as e:
        return {"error": f"Fehler bei der Anfrage an IFTTT: {e}"}


# ----------------------------------------
# Hausaufgaben-Funktionen
# ----------------------------------------

async def open_settings_widget():
    """
    Öffnet das Einstellungs-Widget und gibt eine Nachricht zurück
    
    Returns:
        dict: Antwort mit Widget-Information
    """
    global settings_tool_used_flag
    settings_tool_used_flag = True
    
    try:
        return {
            "success": True,
            "action": "open_settings_widget",
            "widget_url": "/static/luna_settings_widget_new.html",
            "message": "Das Einstellungs-Widget wird geöffnet. Hier kannst du WebUntis, Nightly Mode, KI-Modell und andere Einstellungen konfigurieren.",
            "type": "settings_widget"
        }
    except Exception as e:
        print(f"Fehler beim Öffnen des Einstellungs-Widgets: {e}")
        return {"error": str(e)}

async def open_reminders_widget():
    """
    Öffnet das Erinnerungen-Widget und gibt eine Nachricht zurück
    
    Returns:
        dict: Antwort mit Widget-Information
    """
    try:
        return {
            "success": True,
            "action": "open_reminders_widget",
            "widget_url": "/luna_reminder_widget.html",
            "message": "Das Erinnerungen-Widget wird geöffnet. Hier kannst du deine Erinnerungen anzeigen und bearbeiten. Neue Erinnerungen kannst du direkt über den Chat mit mir erstellen!",
            "type": "reminders_widget"
        }
    except Exception as e:
        print(f"Fehler beim Öffnen des Erinnerungen-Widgets: {e}")
        return {"error": str(e)}

async def open_timers_widget():
    """
    Öffnet das Timer & Wecker-Widget und gibt eine Nachricht zurück
    
    Returns:
        dict: Antwort mit Widget-Information
    """
    try:
        return {
            "success": True,
            "action": "open_timers_widget",
            "widget_url": "/luna_timer_widget.html",
            "message": "Das Timer & Wecker-Widget wird geöffnet. Hier kannst du deine Timer und Wecker anzeigen und bearbeiten. Neue Timer und Wecker kannst du direkt über den Chat mit mir erstellen!",
            "type": "timers_widget"
        }
    except Exception as e:
        print(f"Fehler beim Öffnen des Timer-Widgets: {e}")
        return {"error": str(e)}


# Homework-Funktionen entfernt - verwende Reminders stattdessen
# Alle Hausaufgaben können jetzt über die Reminder-Funktion verwaltet werden


def remove_expired_timer():
    """
    Entfernt abgelaufene Timer aus der timer.json Datei
    """
    if not os.path.exists(TIMER_FILE_PATH):
        return

    try:
        with open(TIMER_FILE_PATH, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return

            timers = json.loads(content)

        if isinstance(timers, dict):
            timers = timers.get("timers", [])

        if not timers:
            return

        # Filtere abgelaufene Timer
        current_time = dt.datetime.now()
        expired_count = 0
        active_timers = []

        for timer in timers:
            try:
                timer_time = dt.datetime.fromisoformat(timer["timer_datetime"])
                if timer_time > current_time:
                    active_timers.append(timer)
                else:
                    expired_count += 1
                    print(f"🗑️ Entferne abgelaufenen Timer: {timer_time}")
            except Exception as e:
                print(f"❌ Fehler beim Parsen des Timers {timer}: {e}")
                # Behalte fehlerhafte Timer für manuellen Check
                active_timers.append(timer)

        # Speichere aktualisierte Timer nur wenn sich was geändert hat
        if expired_count > 0:
            with open(TIMER_FILE_PATH, "w", encoding="utf-8") as f:
                json.dump(active_timers, f, indent=4)
            print(f"🗑️ {expired_count} abgelaufene Timer entfernt")
        elif active_timers:
            print(f"📅 {len(active_timers)} aktive Timer gefunden")
        else:
            print("📅 Keine Timer vorhanden")

    except json.JSONDecodeError as e:
        print(f"❌ Fehler beim Parsen der Timer-Datei: {e}")
        # Backup der fehlerhaften Datei erstellen
        try:
            import shutil
            shutil.copy(TIMER_FILE_PATH, f"{TIMER_FILE_PATH}.backup")
            print(f"💾 Backup der fehlerhaften Timer-Datei erstellt")
        except Exception:
            pass
    except Exception as e:
        print(f"❌ Kritischer Fehler beim Entfernen abgelaufener Timer: {e}")
        import traceback
        traceback.print_exc()

def load_reminders():
    """Lädt alle Erinnerungen aus reminder.json beim Programmstart"""
    global pending_reminders
    try:
        if not os.path.exists(REMINDER_FILE):
            print("Keine Erinnerungen-Datei gefunden, erstelle leere Datei")
            with open(REMINDER_FILE, "w", encoding="utf-8") as f:
                json.dump([], f)
            return
            
        with open(REMINDER_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                print("Erinnerungen-Datei ist leer")
                # Schreibe leeres Array in die Datei
                with open(REMINDER_FILE, "w", encoding="utf-8") as write_f:
                    json.dump([], write_f)
                return
                
            try:
                reminders = json.loads(content)
            except json.JSONDecodeError as e:
                print(f"Fehler beim Parsen der Erinnerungen-Datei: {e}")
                print("Erstelle neue leere Erinnerungen-Datei")
                with open(REMINDER_FILE, "w", encoding="utf-8") as write_f:
                    json.dump([], write_f)
                return
                
        if not reminders:
            print("Keine Erinnerungen gefunden")
            return
            
        now = datetime.now()
        
        # Finde alle fälligen Erinnerungen
        pending = []
        future = []
        
        for reminder in reminders:
            try:
                reminder_time = datetime.fromisoformat(reminder["datetime"])
                if reminder_time <= now:
                    pending.append(reminder)
                    print(f"Fällige Erinnerung beim Start gefunden: {reminder['text']}")
                else:
                    future.append(reminder)
            except Exception as e:
                print(f"Fehler beim Parsen der Erinnerung {reminder}: {e}")
                # Behalte fehlerhafte Erinnerungen für manuellen Check
                future.append(reminder)
        
        # Aktualisiere die globale Liste der fälligen Erinnerungen
        pending_reminders.extend(pending)
        
        # Speichere nur zukünftige Erinnerungen zurück
        with open(REMINDER_FILE, "w", encoding="utf-8") as f:
            json.dump(future, f, indent=4)
            
        print(f"Erinnerungen geladen: {len(future)} zukünftige, {len(pending)} fällige")
                
    except json.JSONDecodeError as e:
        print(f"Fehler beim Parsen der Erinnerungen-Datei: {e}")
        # Backup der fehlerhaften Datei erstellen
        try:
            import shutil
            shutil.copy(REMINDER_FILE, f"{REMINDER_FILE}.backup")
            print(f"Backup der fehlerhaften Datei erstellt: {REMINDER_FILE}.backup")
        except Exception as backup_error:
            print(f"Fehler beim Erstellen des Backups: {backup_error}")
    except Exception as e:
        print(f"Kritischer Fehler beim Laden der Erinnerungen: {e}")
        import traceback
        traceback.print_exc()

async def countdown_wecker(seconds: float):
    """
    Wartet 'seconds' lang asynchron und startet danach
    das Abspielen des Alarmtons in einer Endlosschleife.
    """
    try:
        print(f"⏰ Timer gestartet: {seconds} Sekunden")
        await asyncio.sleep(seconds)
        print("⏰ Timer abgelaufen!")

        # Entferne den abgelaufenen Timer
        remove_expired_timer()

        # Vor Start des Alarms sicherstellen, dass das Event nicht gesetzt ist
        stop_alarm_event.clear()

        # Neuer asynchroner Task zum Endlos-Abspielen des Alarms
        alarm_task = asyncio.create_task(play_alarm_loop())
        wecker_tasks.append(alarm_task)
        alarm_task.add_done_callback(lambda t: wecker_tasks.remove(t) if t in wecker_tasks else None)

    except asyncio.CancelledError:
        print("⏰ Timer abgebrochen (Task gecancelt).")
        raise
    except Exception as e:
        print(f"❌ Fehler im Timer: {e}")
        import traceback
        traceback.print_exc()


async def play_alarm_loop():
    """
    Spielt alarm.mp3 in Dauerschleife, bis stop_alarm_event gesetzt wird.
    """
    try:
        # Prüfe ob pygame initialisiert ist
        if not pygame.mixer.get_init():
            print("🔊 Initialisiere pygame mixer...")
            pygame.mixer.init()

        # Prüfe ob Alarm-Datei existiert
        alarm_files = ["alarm.mp3", "alarm.wav", "alarm.ogg"]
        alarm_file = None
        for file in alarm_files:
            if os.path.exists(file):
                alarm_file = file
                break

        if not alarm_file:
            print("❌ Keine Alarm-Datei gefunden! Verwende System-Sound...")
            # Fallback: System-Beep
            import winsound
            for _ in range(10):  # 10 mal piepen
                if stop_alarm_event.is_set():
                    break
                winsound.Beep(1000, 500)  # 1000 Hz für 500ms
                await asyncio.sleep(0.5)
            return

        print(f"🔊 Spiele Alarm: {alarm_file}")
        pygame.mixer.music.load(alarm_file)
        pygame.mixer.music.play(loops=-1)  # -1 = Endlosschleife

        # Solange stop_alarm_event nicht gesetzt ist, warten wir
        while not stop_alarm_event.is_set():
            await asyncio.sleep(0.1)

        # Alarm beenden
        pygame.mixer.music.stop()
        print("🔊 Alarm gestoppt.")

    except Exception as e:
        print(f"❌ Fehler beim Abspielen des Alarms: {e}")
        import traceback
        traceback.print_exc()

def get_school_start_time():
    """Ermittelt die Startzeit der ersten Schulstunde für morgen."""
    try:
        # Prüfe ob WebUntis aktiviert ist
        if not load_untis_config():
            print("WebUntis ist derzeit deaktiviert.")
            return None
            
        for attempt in range(3):  # 3 Versuche
            try:
                with Session(
                    server='minos.webuntis.com',
                    username=nightly_settings["webuntis_username"],
                    password=nightly_settings["webuntis_password"],
                    school='Otto-Brenner',
                    useragent='Emma AI Assistant'
                ).login() as s:
                    tomorrow = datetime.now().date() + timedelta(days=1)
                    timetable = sorted(
                        s.my_timetable(start=tomorrow, end=tomorrow),
                        key=attrgetter('start')
                    )
                    
                    if not timetable:
                        print("Keine Kurse für morgen gefunden!")
                        return None
                    
                    # Erste Stunde des Tages zurückgeben
                    first_lesson = timetable[0]
                    start_time = first_lesson.start
                    
                    # Debug: Zeige den Typ und Wert der Startzeit
                    print(f"Debug: first_lesson.start type: {type(start_time)}")
                    print(f"Debug: first_lesson.start value: {start_time}")
                    
                    # Konvertiere zu datetime falls nötig
                    if hasattr(start_time, 'date') and hasattr(start_time, 'time'):
                        # Es ist bereits ein datetime-Objekt
                        return start_time
                    else:
                        # Falls es ein anderer Typ ist, versuche Konvertierung
                        print(f"Warnung: Unerwarteter Typ für start_time: {type(start_time)}")
                        return start_time
                    
            except Exception as e:
                if attempt < 2:  # Bei den ersten 2 Versuchen
                    print(f"Verbindungsfehler bei WebUntis, Versuch {attempt+1}/3: {e}")
                    time.sleep(2)  # 2 Sekunden warten vor erneutem Versuch
                else:
                    print(f"Fehler beim Abrufen des Stundenplans: {e}")
                    return None
                    
    except Exception as e:
        print(f"Fehler in get_school_start_time: {e}")
        return None

async def parse_and_set_timer(llm_text: str):
    """
    Setzt den Wecker basierend entweder auf dem LLM-Format oder der Zeitspanne vor Schulbeginn.
    """
    global wecker_tasks  # Statt wecker_task
    from datetime import datetime, timedelta

    # Sicherstellen, dass llm_text ein String ist, falls er als Tuple vorliegt
    if isinstance(llm_text, tuple):
        llm_text = llm_text[0]

    # Prüfe zuerst auf LLM-Format: "Ich werde jetzt einen Wecker am DD.MM.YYYY um HH:MM Uhr stellen"
    llm_match = re.search(
        r"Ich werde jetzt einen Wecker am (\d{2}\.\d{2}\.\d{4}) um (\d{2}:\d{2}) Uhr stellen", llm_text
    )
    if llm_match:
        date_str = llm_match.group(1)
        time_str = llm_match.group(2)
        try:
            wecker_datetime = datetime.strptime(f"{date_str} {time_str}", "%d.%m.%Y %H:%M")
            now = datetime.now()
            diff = (wecker_datetime - now).total_seconds()

            if diff <= 0:
                print("Die Weckerzeit liegt in der Vergangenheit, kein Timer gestellt.")
                return

            # Speichere die Wecker-Information in einer Datei
            save_timer_scheduled(wecker_datetime)

            # Neuen Timer-Task erstellen und zur Liste hinzufügen
            new_task = asyncio.create_task(countdown_wecker(diff))
            wecker_tasks.append(new_task)

            # Task-Cleanup nach Beendigung
            new_task.add_done_callback(lambda t: wecker_tasks.remove(t) if t in wecker_tasks else None)

            print(f"Wecker wird in {round(diff)} Sekunden ablaufen (Ziel: {wecker_datetime}).")
            return

        except ValueError as e:
            print(f"Fehler beim Parsen des Datums/der Zeit: {e}")
            return

    # Wenn kein LLM-Format erkannt wurde, prüfe auf das ursprüngliche Format
    pattern = r"Wecker (\d+) (Minuten|Stunden) vor Schulbeginn"
    match = re.search(pattern, llm_text)
    if not match:
        print("Konnte keine gültige Zeitspanne für den Wecker finden.")
        return

    amount = int(match.group(1))
    unit = match.group(2)

    if unit == "Stunden":
        delta = timedelta(hours=amount)
    else:
        delta = timedelta(minutes=amount)

    school_start_time = get_school_start_time()  # NEU: Funktion zur Ermittlung der Schulbeginnzeit
    if school_start_time is None:
        print("Konnte keine Schulstartzeit ermitteln.")
        return
    
    # Debug: Zeige die ermittelte Schulstartzeit
    print(f"Schulstartzeit für morgen: {school_start_time}")
    print(f"Wecker soll {amount} {unit} vorher klingeln")
    
    wecker_datetime = school_start_time - delta
    print(f"Berechnete Weckerzeit: {wecker_datetime}")

    now = datetime.now()
    diff = (wecker_datetime - now).total_seconds()
    if diff <= 0:
        print("Die Weckerzeit liegt in der Vergangenheit, kein Timer gestellt.")
        return

    # Speichere die Wecker-Information in einer Datei
    save_timer_scheduled(wecker_datetime)

    # Asynchronen Task starten
    wecker_task = asyncio.create_task(countdown_wecker(diff))
    print(f"Wecker wird in {round(diff)} Sekunden ablaufen (Ziel: {wecker_datetime}).")

async def resume_timer_if_exists():
    """
    Beim Programmstart aufrufen.
    Prüft, ob in timer.json ein zukünftiger Timer
    gespeichert wurde und stellt ihn ggf. wieder her.
    """
    global wecker_tasks
    try:
        wecker_datetime = load_timer_scheduled()
        if wecker_datetime is None:
            print("📅 Keine gespeicherten Timer gefunden")
            return  # Kein Timer gespeichert

        now = dt.datetime.now()
        diff = (wecker_datetime - now).total_seconds()
        if diff > 0:
            # Noch in der Zukunft -> Timer stellen
            print(f"📅 Resume Timer: Wecker läuft in {round(diff)} Sekunden ab (Ziel: {wecker_datetime})")
            wecker_task = asyncio.create_task(countdown_wecker(diff))
            wecker_tasks.append(wecker_task)
            wecker_task.add_done_callback(lambda t: wecker_tasks.remove(t) if t in wecker_tasks else None)
        else:
            # Liegt in der Vergangenheit -> Timer ignorieren
            print(f"📅 Der gespeicherte Wecker liegt in der Vergangenheit ({wecker_datetime}), wird ignoriert.")
            remove_expired_timer()  # Entferne abgelaufene Timer
    except Exception as e:
        print(f"❌ Fehler beim Wiederherstellen der Timer: {e}")
        import traceback
        traceback.print_exc()

async def check_and_load_timers_periodically():
    """
    Überprüft alle 2 Minuten die timer.json auf neue Timer
    und lädt diese bei Bedarf.
    """
    global wecker_tasks
    while True:
        try:
            wecker_datetime = load_timer_scheduled()
            if wecker_datetime:
                now = dt.datetime.now()
                diff = (wecker_datetime - now).total_seconds()

                if diff > 0:
                    # Prüfe ob dieser Timer bereits läuft
                    timer_exists = False
                    for task in wecker_tasks:
                        if not task.done():
                            timer_exists = True
                            break

                    if not timer_exists:
                        print(f"📅 Lade Timer für {wecker_datetime}")
                        new_task = asyncio.create_task(countdown_wecker(diff))
                        wecker_tasks.append(new_task)
                        new_task.add_done_callback(lambda t: wecker_tasks.remove(t) if t in wecker_tasks else None)
                    else:
                        print(f"📅 Timer für {wecker_datetime} läuft bereits")

        except Exception as e:
            print(f"❌ Fehler beim periodischen Laden der Timer: {e}")

        await asyncio.sleep(120)  # Alle 2 Minuten prüfen


def stop_all_timers():
    """
    Stoppt alle laufenden Timer und den aktuellen Alarm.
    """
    global wecker_tasks, stop_alarm_event

    print("🛑 Stoppe alle Timer...")

    # Stoppe Alarm
    stop_alarm_event.set()

    # Stoppe alle Timer-Tasks
    for task in wecker_tasks:
        if not task.done():
            task.cancel()
            print("⏰ Timer-Task abgebrochen")

    wecker_tasks.clear()

    # Entferne gespeicherte Timer
    if os.path.exists(TIMER_FILE_PATH):
        try:
            os.remove(TIMER_FILE_PATH)
            print("📅 Gespeicherte Timer entfernt")
        except Exception as e:
            print(f"❌ Fehler beim Entfernen der Timer-Datei: {e}")


# ----------------------------------------
# Spotify-Config laden
# ----------------------------------------

# Neue Funktion zur Abfrage der aktuellen Wiedergabe von Spotify
async def get_current_spotify_playback():
    """
    Fragt direkt bei Spotify ab, welcher Song aktuell abgespielt wird.
    
    Returns:
        dict: Informationen zum aktuellen Track oder None wenn nichts abgespielt wird
    """
    # Setze das Flag, dass ein Musik-Tool verwendet wurde
    global music_tool_used_flag
    music_tool_used_flag = False
    
    try:
        playback = await asyncio.get_event_loop().run_in_executor(
            None, lambda: sp.current_playback()
        )
        
        if playback and playback.get('item') and playback.get('is_playing'):
            track = playback['item']
            return {
                "playing": True,
                "track_name": track['name'],
                "artist_name": track['artists'][0]['name'],
                "album": track.get('album', {}).get('name'),
                "duration_ms": track.get('duration_ms'),
                "progress_ms": playback.get('progress_ms')
            }
        else:
            return {"playing": False, "message": "Aktuell wird kein Song abgespielt."}
    except Exception as e:
        print(f"Fehler beim Abrufen der aktuellen Wiedergabe: {e}")
        return {"playing": False, "error": str(e)}

async def is_music_playing():
    """
    Prüft, ob aktuell Musik auf einem Spotify-Gerät abgespielt wird.
    
    Returns:
        bool: True wenn Musik abgespielt wird, sonst False
    """
    try:
        playback_info = await get_current_spotify_playback()
        return playback_info.get("playing", False)
    except Exception as e:
        print(f"Fehler beim Prüfen des Wiedergabestatus: {e}")
        return False
        
async def wake_up_default_device():
    """
    Spezielle Funktion zum proaktiven Aufwecken des Standardwiedergabegeräts.
    Führt mehrere Schritte aus, um sicherzustellen, dass das Gerät beim ersten Versuch bereit ist.
    
    Returns:
        str: Geräte-ID wenn erfolgreich, sonst None
    """
    try:
        print("Versuche, das Standardwiedergabegerät aufzuwecken...")
        
        # 1. Aktualisiere die Spotify-Verbindung
        await refresh_spotify_connection()
        await asyncio.sleep(0.5)
        
        # 2. Update das Standard-Gerät
        await update_default_device_id()
        await asyncio.sleep(1.0)  # Etwas länger warten
        
        # 3. Hole das Standard-Gerät mit force_default=True (neuer Parameter)
        device_id, device_name = await asyncio.get_event_loop().run_in_executor(
            None, lambda: get_active_device_id(allow_default=True, force_default=True)
        )
        
        if device_id:
            print(f"Standardwiedergabegerät erfolgreich aktiviert: {device_name}")
            
            # 4. Zusätzlicher Trick: Kleines Aufwachsignal an das Gerät senden
            # Ein kurzes Setzen der Lautstärke kann helfen, das Gerät vollständig zu aktivieren
            try:
                current_volume = await asyncio.get_event_loop().run_in_executor(
                    None, lambda: sp.current_playback().get('device', {}).get('volume_percent', 50)
                )
                
                # Lautstärke leicht ändern und dann zurücksetzen
                new_volume = min(100, current_volume + 1) if current_volume is not None else 50
                await asyncio.get_event_loop().run_in_executor(
                    None, lambda: sp.volume(new_volume, device_id=device_id)
                )
                await asyncio.sleep(0.5)
                
                # Zurück zur ursprünglichen Lautstärke
                if current_volume is not None:
                    await asyncio.get_event_loop().run_in_executor(
                        None, lambda: sp.volume(current_volume, device_id=device_id)
                    )
            except Exception as e:
                print(f"Lautstärke-Trick konnte nicht angewendet werden, aber das ist ok: {e}")
            
            return device_id
        else:
            print("Konnte das Standardwiedergabegerät nicht aktivieren.")
            return None
    except Exception as e:
        print(f"Fehler beim Aufwecken des Standardgeräts: {e}")
        return None

async def check_spotify_login(update):
    """Überprüft aktiv, ob die Spotify-Anmeldung erfolgreich war"""
    global sp, sp_oauth
    
    for _ in range(12):  # 12 Versuche = 1 Minute Wartezeit
        try:
            # Versuche die Credentials zu laden
            with open("spotify_user_credentials.json", "r") as f:
                spotify_config = json.load(f)
            
            # OAuth-Manager erstellen
            sp_oauth = SpotifyOAuth(
                client_id=spotify_config["client_id"],
                client_secret=spotify_config["client_secret"],
                redirect_uri=spotify_config["redirect_uri"],
                scope="user-read-playback-state user-modify-playback-state user-library-read user-top-read user-read-recently-played playlist-modify-public playlist-modify-private",
                open_browser=False
            )
            
            # Prüfe ob ein Token existiert
            token_info = sp_oauth.get_cached_token()
            if token_info:
                # Token gefunden - initialisiere Client
                sp = spotipy.Spotify(auth_manager=sp_oauth)
                
                # Teste die Verbindung
                sp.current_user()
                
                # Hole aktives Gerät
                device_id, device_name = get_active_device_id()
                if device_id:
                    if update:  # Nur wenn update nicht None ist
                        await update.message.reply_text(
                            f"✅ Spotify-Anmeldung erfolgreich!\n"
                            f"Aktives Gerät: {device_name}"
                        )
                    else:
                        print(f"✅ Spotify-Anmeldung erfolgreich!\nAktives Gerät: {device_name}")
                else:
                    if update:  # Nur wenn update nicht None ist
                        await update.message.reply_text(
                            "✅ Spotify-Anmeldung erfolgreich!\n"
                            "❗ Kein aktives Gerät gefunden. Bitte öffne Spotify auf einem Gerät."
                        )
                    else:
                        print("✅ Spotify-Anmeldung erfolgreich!\n❗ Kein aktives Gerät gefunden. Bitte öffne Spotify auf einem Gerät.")
                return True
                
        except Exception as e:
            print(f"Warte auf Spotify-Login... ({e})")
            pass  # Ignoriere Fehler und versuche es weiter
            
        await asyncio.sleep(5)  # Warte 5 Sekunden bis zum nächsten Versuch
    
    # Nach 1 Minute noch kein Erfolg
    error_message = ("❌ Zeitüberschreitung bei der Spotify-Anmeldung.\n"
                    "Bitte stelle sicher, dass du dich bei Spotify angemeldet und die Zugriffe erlaubt hast.\n"
                    "Du kannst den Prozess mit command4 neu starten.")
    
    if update:  # Nur wenn update nicht None ist
        await update.message.reply_text(error_message)
    else:
        print(error_message)
    return False

async def setup_spotify_terminal():
    """Führt den Spotify-Setup-Prozess über das Terminal durch."""
    print("\n=== Spotify Setup ===")
    print("""
Um Spotify zu konfigurieren, benötigst du eine Client ID und ein Client Secret.
Diese erhältst du wie folgt:

1. Gehe zu https://developer.spotify.com/dashboard
2. Melde dich an oder erstelle einen Account
3. Klicke auf 'Create App'
4. Gib deiner App einen Namen (z.B. 'Emma Bot')
5. Füge als Redirect URI ein: http://localhost:8888/callback/
6. Akzeptiere die Nutzungsbedingungen
7. Klicke auf 'Create'
8. Auf der nächsten Seite findest du deine Client ID
9. Klicke auf 'Settings' und dann auf 'View client secret' für das Client Secret
    """)

    client_id = input("\nBitte gib deine Client ID ein: ").strip()
    client_secret = input("Bitte gib dein Client Secret ein: ").strip()

    # Konfiguration speichern
    spotify_config = {
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": CONFIG['SPOTIFY_REDIRECT_URI']
    }
    
    with open("spotify_user_credentials.json", "w", encoding="utf-8") as f:
        json.dump(spotify_config, f, indent=4)

    print("\nDeine Zugangsdaten wurden gespeichert!")

    # OAuth-Login-Link erstellen
    login_url = (
        "https://accounts.spotify.com/authorize"
        f"?client_id={client_id}"
        "&response_type=code"
        f"&redirect_uri={CONFIG['SPOTIFY_REDIRECT_URI']}"
        "&scope=user-read-playback-state%20user-modify-playback-state%20user-library-read%20user-top-read%20user-read-recently-played%20playlist-modify-public%20playlist-modify-private"
    )

    print("\nLetzter Schritt - Spotify-Anmeldung:")
    print(f"1. Öffne diesen Link in deinem Browser: {login_url}")
    print("2. Melde dich bei Spotify an und erlaube den Zugriff")
    print("3. Warte, bis die Erfolgsmeldung erscheint")
    
    # Überprüfung starten
    await check_spotify_login(None)

async def load_spotify_config():
    """Lädt die Spotify-Konfiguration und initialisiert die Spotify-Objekte."""
    global sp, sp_oauth
    
    try:
        with open('spotify_user_credentials.json', 'r') as f:
            spotify_config = json.load(f)
            sp_oauth = SpotifyOAuth(
                client_id=spotify_config.get('client_id'),
                client_secret=spotify_config.get('client_secret'),
                redirect_uri=CONFIG['SPOTIFY_REDIRECT_URI'],
                scope='user-library-read user-top-read user-modify-playback-state user-read-playback-state user-read-recently-played playlist-modify-public playlist-modify-private'
            )
            sp = spotipy.Spotify(auth_manager=sp_oauth)
            return True
    except FileNotFoundError:
        print("Keine Spotify-Konfiguration gefunden. Starte Setup-Prozess...")
        sp = None
        sp_oauth = None
        # Starte den Terminal-Setup-Prozess
        await setup_spotify_terminal()
        # Versuche erneut die Konfiguration zu laden
        try:
            with open('spotify_user_credentials.json', 'r') as f:
                spotify_config = json.load(f)
                sp_oauth = SpotifyOAuth(
                    client_id=spotify_config.get('client_id'),
                    client_secret=spotify_config.get('client_secret'),
                    redirect_uri=CONFIG['SPOTIFY_REDIRECT_URI'],
                    scope='user-library-read user-top-read user-modify-playback-state user-read-playback-state user-read-recently-played playlist-modify-public playlist-modify-private'
                )
                sp = spotipy.Spotify(auth_manager=sp_oauth)
                return True
        except FileNotFoundError:
            print("Spotify-Setup konnte nicht abgeschlossen werden.")
            sp = None
            sp_oauth = None
            return False
    except Exception as e:
        print(f"Fehler beim Laden der Spotify-Konfiguration: {e}")
        sp = None
        sp_oauth = None
        return False


try:
    with open('spotify_user_credentials.json', 'r') as f:
        spotify_config = json.load(f)
        sp_oauth = SpotifyOAuth(
            client_id=spotify_config.get('client_id'),
            client_secret=spotify_config.get('client_secret'),
            redirect_uri=CONFIG['SPOTIFY_REDIRECT_URI'],
            scope='user-library-read user-top-read user-modify-playback-state user-read-playback-state user-read-recently-played playlist-modify-public playlist-modify-private'
        )
        sp = spotipy.Spotify(auth_manager=sp_oauth)
except FileNotFoundError:
    print("Keine Spotify-Konfiguration gefunden. Starte Setup-Prozess...")
    sp = None
    sp_oauth = None
    # Starte den Terminal-Setup-Prozess
    asyncio.run(setup_spotify_terminal())
    # Versuche erneut die Konfiguration zu laden
    try:
        with open('spotify_user_credentials.json', 'r') as f:
            spotify_config = json.load(f)
            sp_oauth = SpotifyOAuth(
                client_id=spotify_config.get('client_id'),
                client_secret=spotify_config.get('client_secret'),
                redirect_uri=CONFIG['SPOTIFY_REDIRECT_URI'],
                scope='user-library-read user-top-read user-modify-playback-state user-read-playback-state user-read-recently-played playlist-modify-public playlist-modify-private'
            )
            sp = spotipy.Spotify(auth_manager=sp_oauth)
    except FileNotFoundError:
        print("Spotify-Setup konnte nicht abgeschlossen werden.")
        sp = None
        sp_oauth = None

# ----------------------------------------
# spotify-empfehlungen
# ----------------------------------------
async def fetch_user_top_tracks():
    """Ermittelt die Top-20-Tracks des aktuellen Spotify-Nutzers."""
    global user_top_tracks
    try:
        if sp is None:
            print("Spotify nicht konfiguriert")
            return
            
        results = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: sp.current_user_top_tracks(limit=20, offset=0, time_range='medium_term')
        )
        if 'items' in results:
            # Jede Rückgabe in "<Artist> - <Track>" konvertieren
            user_top_tracks = [
                f"{', '.join([artist['name'] for artist in item['artists']])} - {item['name']}"
                for item in results['items']]
            print("Top-Tracks geladen:", user_top_tracks)
    except Exception as e:
        print(f"Fehler beim Laden der Top-Tracks: {e}")
        user_top_tracks = []

async def fetch_user_recently_played_tracks():
    """Ermittelt die zuletzt gespielten 20 Tracks."""
    global user_recently_played
    try:
        if sp is None:
            print("Spotify nicht konfiguriert")
            return
            
        results = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: sp.current_user_recently_played(limit=20)
        )
        if 'items' in results:
            user_recently_played = []
            for item in results['items']:
                track = item['track']
                track_name = track['name']
                artists = ", ".join([artist['name'] for artist in track['artists']])
                user_recently_played.append(f"{artists} - {track_name}")
                print(f"Zuletzt gespielt: {artists} - {track_name}")
    except Exception as e:
        print(f"Fehler beim Laden der zuletzt gespielten Tracks: {e}")
        user_recently_played = []

# ----------------------------------------
# Porcupine / Audioeingabe
# ----------------------------------------
async def process_local_audio_speech_recognition():
    """
    Erkennung von 'hey emma'; setzt das Event, damit TTS abgebrochen wird.
    Dieser Code wird idealerweise in die Porcupine-Callback-Logik integriert.
    """
    global stop_tts_event, playlist_session_context
    try:
        # Sobald 'hey emma' kommt:
        stop_tts_event.set()  # TTS anhalten
        
        # Markiere, dass eine Mikrofon-Session startet
        playlist_session_context["microphone_session_active"] = True
        
        pygame.mixer.music.load("audio.mp3")
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)
    except Exception as e:
        print(f"Fehler beim Abspielen des Aktivierungssounds: {e}")

async def play_activation_sound():
    """
    Erkennung von 'hey emma'; setzt das Event, damit TTS abgebrochen wird.
    Dieser Code wird idealerweise in die Porcupine-Callback-Logik integriert.
    """
    global stop_tts_event
    try:
        # Sobald 'hey emma' kommt:
        stop_tts_event.set()  # TTS anhalten
        pygame.mixer.music.load("audio.mp3")
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)
    except Exception as e:
        print(f"Fehler beim Abspielen des Aktivierungssounds: {e}")


# Fix 3: Direktbefehle Parser
def _maybe_parse_play_cmd(s: str):
    """Parst Direktbefehle wie 'spiele X von Y'"""
    s = s.lower().strip()
    m = re.match(r"^spiel(?:e)?\s+(.+?)\s+von\s+(.+)$", s)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return None, None


# ----------------------------------------
# GLOBALES GOOGLE CLOUD SETUP - EINMALIG BEIM START
# ----------------------------------------

# Globale Variablen für vorgeladene Google Cloud Konfiguration
# GOOGLE CLOUD STT ENTFERNT - Nutzen jetzt Groq
# Diese Variablen bleiben für Kompatibilität, sind aber deaktiviert
GOOGLE_CLOUD_CLIENT = None
GOOGLE_CLOUD_CONFIG = None
GOOGLE_CLOUD_STREAMING_CONFIG = None
GOOGLE_CLOUD_READY = False

def initialize_google_cloud_global():
    """
    DEAKTIVIERT - Google Cloud wurde durch Groq ersetzt
    """
    print("⚠️ Google Cloud STT deaktiviert - verwende Groq")
    return False


class GroqIntelligentSTT:
    """
    INTELLIGENTES Groq-basiertes STT System
    - Whisper-large-v3-turbo über Groq API
    - Automatische Satzende-Erkennung
    - Perfekt für Sprachassistenten
    - Funktioniert auch bei Hintergrundmusik
    """
    
    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate
        
        # Groq Client initialisieren
        try:
            # Konfiguration laden (config.py im selben Ordner)
            from config import GROQ_API_KEY
            if not GROQ_API_KEY or GROQ_API_KEY == "HIER_IHREN_GROQ_API_KEY_EINSETZEN":
                raise ValueError("GROQ_API_KEY nicht gesetzt in config.py")
            
            # API Key als Environment Variable setzen
            os.environ["GROQ_API_KEY"] = GROQ_API_KEY
            self.groq = Groq()
            self.is_ready = True
            print("🎯 Groq Intelligentes STT READY - Whisper-large-v3-turbo geladen!")
            
        except ImportError:
            print("❌ FEHLER: config.py nicht gefunden! Bitte erstellen Sie eine config.py mit GROQ_API_KEY")
            self.is_ready = False
        except Exception as e:
            print(f"❌ FEHLER beim Groq-Setup: {e}")
            self.is_ready = False
        
        # Audio-Buffer und Steuerung
        self.audio_buffer = []
        self.is_streaming = False
        self.is_finished = False
        
        # Threading für Audio-Verarbeitung
        self.transcript_lock = threading.Lock()
        self.final_transcript = ""
        self.finished_event = threading.Event()
    
    def audio_callback(self, indata, frames, time_info, status):
        """Audio-Callback für kontinuierliche Aufnahme"""
        if self.is_streaming:
            # PyAudio liefert bytes, nicht numpy array wie sounddevice
            # Konvertiere bytes zu numpy array für weitere Verarbeitung
            audio_data = np.frombuffer(indata, dtype=np.float32)
            self.audio_buffer.append(audio_data)
        return (None, pyaudio.paContinue)
    
    def detect_speech_pause(self, audio_data, adaptive_threshold=None):
        """
        MUSIK-ROBUSTE Pause-Erkennung ohne feste Timeouts
        - Erkennt dynamisch Hintergrundmusik und Rauschen
        - Nutzt Zero-Crossing-Rate um Sprache von Musik zu unterscheiden
        - Erkennt natürliche Sprechpausen (0.6 Sekunden relative Stille)
        """
        if len(audio_data) == 0:
            return False

        # Analysiere die letzten 1.5 Sekunden für Pause-Erkennung
        analysis_duration = 1.5
        analysis_samples = int(analysis_duration * self.sample_rate)
        recent_audio = audio_data[-analysis_samples:] if len(audio_data) > analysis_samples else audio_data

        if len(recent_audio) < self.sample_rate * 0.6:  # Mindestens 0.6s Audio
            return False

        # Berechne dynamischen Threshold mit Musik-Kompensation
        if adaptive_threshold is None:
            full_rms_values = []
            full_zcr_values = []  # Zero-Crossing-Rate für Sprach-Erkennung
            chunk_size = int(0.1 * self.sample_rate)  # 100ms Chunks

            for i in range(0, len(audio_data), chunk_size):
                chunk = audio_data[i:i+chunk_size]
                if len(chunk) > 0:
                    # RMS (Lautstärke)
                    rms = np.sqrt(np.mean(chunk**2))
                    full_rms_values.append(rms)

                    # Zero-Crossing-Rate (Sprache hat höhere ZCR als Musik)
                    zero_crossings = np.sum(np.abs(np.diff(np.sign(chunk)))) / len(chunk)
                    full_zcr_values.append(zero_crossings)

            if full_rms_values:
                # Musik-intelligenter Threshold:
                # 1. Finde Basis-Rauschpegel (20% Percentile)
                sorted_rms = sorted(full_rms_values)
                noise_floor = sorted_rms[int(len(sorted_rms) * 0.2)]

                # 2. Finde Sprach-Pegel (höchste 30% mit hoher ZCR)
                # Kombiniere RMS mit ZCR für bessere Sprach-Erkennung
                rms_zcr_combined = [(rms, zcr) for rms, zcr in zip(full_rms_values, full_zcr_values)]
                # Sortiere nach RMS, aber bevorzuge hohe ZCR
                speech_chunks = [rms for rms, zcr in rms_zcr_combined if zcr > 0.05]  # ZCR > 0.05 = wahrscheinlich Sprache

                if speech_chunks:
                    sorted_speech = sorted(speech_chunks)
                    speech_level = sorted_speech[int(len(sorted_speech) * 0.7)] if len(sorted_speech) > 5 else sorted_rms[-1]
                else:
                    speech_level = sorted_rms[-1]

                # Threshold liegt zwischen Rauschen und Sprache
                adaptive_threshold = (noise_floor + speech_level) / 2.0
                adaptive_threshold = max(0.008, min(adaptive_threshold, 0.05))  # Erweitert für Musik

                print(f"🎵 Musik-adaptiv: Rauschen={noise_floor:.4f}, Sprache={speech_level:.4f}, Threshold={adaptive_threshold:.4f}")

        # Analysiere die letzten Chunks auf kontinuierliche RELATIVE Stille
        # (Stiller als Threshold, nicht absolute Stille)
        chunk_size = int(0.05 * self.sample_rate)  # 50ms Chunks
        silent_duration = 0.0
        speech_like_duration = 0.0

        for i in range(len(recent_audio) - chunk_size, 0, -chunk_size):
            chunk = recent_audio[i:i+chunk_size]
            if len(chunk) > 0:
                rms = np.sqrt(np.mean(chunk**2))

                # Zusätzlich: Prüfe ZCR um Musik von Stille zu unterscheiden
                zero_crossings = np.sum(np.abs(np.diff(np.sign(chunk)))) / len(chunk)

                # "Stille" = niedriger RMS ODER (mittlerer RMS mit niedriger ZCR = Musik, keine Sprache)
                is_silent = rms < adaptive_threshold or (rms < adaptive_threshold * 1.5 and zero_crossings < 0.03)

                if is_silent:
                    silent_duration += 0.05
                else:
                    # Wenn hohe ZCR: Sprache → stoppe Stille-Zählung
                    if zero_crossings > 0.05:
                        break
                    # Wenn niedrige ZCR: Musik → zähle als "relative Stille" weiter
                    silent_duration += 0.025  # Halber Credit für Musik-Chunks

        # Satzende erkannt wenn >= 0.6 Sekunden relative Stille
        is_pause = silent_duration >= 0.6

        if is_pause:
            print(f"✅ Pause erkannt: {silent_duration:.2f}s relative Stille (Musik-kompensiert)")

        return is_pause
    
    def transcribe_audio(self, audio_data):
        """Transkribiert Audio mit Groq/Whisper"""
        if audio_data is None or len(audio_data) == 0:
            return ""
        
        try:
            # Audio in WAV konvertieren
            audio_io = io.BytesIO()
            sf.write(audio_io, audio_data, self.sample_rate, format='WAV')
            audio_io.seek(0)
            
            # Groq API Aufruf
            transcription = self.groq.audio.transcriptions.create(
                file=("audio.wav", audio_io.read()),
                model="whisper-large-v3-turbo",
                response_format="verbose_json"
            )
            
            return transcription.text.strip()
            
        except Exception as e:
            print(f"❌ Groq Transkriptionsfehler: {e}")
            return ""
    
    def start_streaming(self):
        """Startet intelligente Audioaufnahme"""
        if not self.is_ready:
            print("❌ Groq STT nicht bereit")
            return False
        
        # Reset
        self.audio_buffer = []
        self.is_streaming = True
        self.is_finished = False
        self.final_transcript = ""
        self.finished_event.clear()
        
        print("🎤 Groq STT gestartet - sprechen Sie jetzt...")
        return True
    
    def get_final_transcript(self):
        """Liefert finale Transkription"""
        with self.transcript_lock:
            return self.final_transcript
    
    def wait_for_completion(self, timeout=15):
        """Wartet auf Fertigstellung"""
        return self.finished_event.wait(timeout=timeout)


class GoogleStreamingSTT:
    """
    UNIVERSELLE ULTRA-SCHNELLE EVENT-DRIVEN Streaming Speech-to-Text
    
    Für einen UNIVERSELLEN Assistenten optimiert:
    - Erkennt ALLE Spracheingaben zuverlässig
    - Keine Einschränkungen auf bestimmte Phrasen oder Begriffe  
    - Robuste Wörter-Sammlung für maximale Erfassung
    - Intelligente Final/Interim-Merger
    - Für JEDEN Anwendungsfall geeignet
    """
    def __init__(self, language='de-DE', sample_rate=16000):
        self.language = language
        self.sample_rate = sample_rate
        
        # Nutze VORGELADENE globale Objekte - KEIN Setup mehr!
        self.client = GOOGLE_CLOUD_CLIENT
        self.config = GOOGLE_CLOUD_CONFIG  
        self.streaming_config = GOOGLE_CLOUD_STREAMING_CONFIG
        
        self.audio_queue = Queue()
        
        # EVENT-DRIVEN Fragment-Sammlung (universell optimiert)
        self.transcript_queue = Queue()
        self.final_transcript = ""
        self.is_streaming = False
        self.is_finished = False
        
        # Events für synchrone Kommunikation
        self.finished_event = threading.Event()
        self.transcript_lock = threading.Lock()
        
        # Background-Threads
        self.stream_thread = None
        self.collector_thread = None
        
        # READY-Check: Prüfe ob globale Konfiguration verfügbar ist
        self.is_ready = GOOGLE_CLOUD_READY and self.client is not None
        
        if self.is_ready:
            print("🌍 UNIVERSELLES Google Streaming STT READY - für ALLE Spracheingaben!")
        else:
            print("⚠️ Google Cloud nicht vorgeladen - Fallback erforderlich")
    
    def audio_generator(self):
        """Generator für Audio-Chunks zum Streaming"""
        while self.is_streaming:
            try:
                chunk = self.audio_queue.get(timeout=0.1)
                if chunk is None:
                    break
                yield speech.StreamingRecognizeRequest(audio_content=chunk)
            except:
                continue
    
    def start_streaming(self):
        """Startet SOFORTIGES EVENT-DRIVEN Streaming - KEIN Setup mehr!"""
        if not self.is_ready:
            print("❌ Google Cloud nicht bereit - verwende Fallback")
            return False
        
        # Reset aller Zustände
        self.is_streaming = True
        self.is_finished = False
        self.final_transcript = ""
        self.finished_event.clear()
        
        # Leere alle Queues
        while not self.transcript_queue.empty():
            try:
                self.transcript_queue.get_nowait()
            except:
                break
        
        try:
            print("⚡ SOFORTIGER Start - Google Cloud bereits geladen!")
            
            # Starte Fragment-Collector
            self.collector_thread = threading.Thread(target=self._fragment_collector_worker)
            self.collector_thread.daemon = True
            self.collector_thread.start()
            
            # Starte Google Streaming-Thread
            self.stream_thread = threading.Thread(target=self._stream_worker)
            self.stream_thread.daemon = True
            self.stream_thread.start()
            
            return True
            
        except Exception as e:
            print(f"❌ Fehler beim SOFORTIGEN Streaming-Start: {e}")
            self.is_streaming = False
            return False
    
    def _stream_worker(self):
        """Worker-Thread: Empfängt Google-Fragmente mit detailliertem Logging (nach Manus Empfehlung)"""
        try:
            requests = self.audio_generator()
            responses = self.client.streaming_recognize(self.streaming_config, requests)
            
            print("🔍 OPTIMIERTES EVENT-DRIVEN Streaming STT aktiv - spreche jetzt...")
            
            for response in responses:
                if not self.is_streaming:
                    break
                
                # Voice Activity Events
                if hasattr(response, 'speech_event_type'):
                    if response.speech_event_type == speech.StreamingRecognizeResponse.SpeechEventType.END_OF_SINGLE_UTTERANCE:
                        print("🔇 Ende der Äußerung erkannt")
                        # Signal: Google ist fertig
                        self.transcript_queue.put(('END_OF_SPEECH', None))
                        break
                
                # Transkriptions-Fragmente mit detailliertem Logging
                for result in response.results:
                    if result.alternatives:
                        transcript = result.alternatives[0].transcript.strip()
                        
                        # DETAILLIERTES LOGGING (nach Manus Empfehlung)
                        confidence = getattr(result.alternatives[0], 'confidence', 0.0)
                        stability = getattr(result, 'stability', 0.0)
                        
                        if result.is_final:
                            # FINALES Fragment mit Qualitäts-Info
                            print(f"✅ FINAL (Konfidenz: {confidence:.2f}): '{transcript}'")
                            self.transcript_queue.put(('FINAL', transcript))
                        else:
                            # INTERIM Fragment mit Stabilität
                            print(f"⚡ INTERIM (Stabilität: {stability:.2f}): '{transcript}'", end='\r')
                            self.transcript_queue.put(('INTERIM', transcript))
                            
        except Exception as e:
            print(f"❌ Streaming STT Fehler: {e}")
            # Detailliertes Error-Logging
            import traceback
            print(f"🔍 Fehler-Details: {traceback.format_exc()}")
            self.transcript_queue.put(('ERROR', str(e)))
        
        finally:
            # Signal: Stream beendet
            self.transcript_queue.put(('STREAM_END', None))
    
    def _fragment_collector_worker(self):
        """
        UNIVERSELLER Fragment-Sammler für einen universellen Assistenten
        - Sammelt ALLE Wörter zuverlässig 
        - Keine Einschränkungen auf bestimmte Phrasen
        - Robuste Duplikat-Erkennung 
        - Intelligente Merger von FINAL und INTERIM
        """
        # UNIVERSELLER Wörter-Sammler
        comprehensive_word_buffer = []  # Alle eindeutigen Wörter
        word_positions = {}  # Track Wort-Positionen für intelligente Merger
        
        final_segments = []     # Finale Google-Segmente
        current_interim = ""    # Aktuelles Interim für Live-Feedback
        
        print("🌍 UNIVERSELLER Fragment-Sammler gestartet - für ALLE Spracheingaben...")
        
        while self.is_streaming or not self.transcript_queue.empty():
            try:
                fragment_type, content = self.transcript_queue.get(timeout=1.0)
                
                if fragment_type == 'FINAL':
                    if content and content.strip():
                        segment = content.strip()
                        print(f"✅ FINAL-Segment: '{segment}'")
                        
                        # Sammle finale Segmente
                        if segment not in final_segments:
                            final_segments.append(segment)
                        
                        # Extrahiere alle Wörter aus finalem Segment
                        words = segment.split()
                        for i, word in enumerate(words):
                            clean_word = word.strip('.,!?;:"()[]')
                            if clean_word and clean_word.lower() not in [w.lower() for w in comprehensive_word_buffer]:
                                comprehensive_word_buffer.append(clean_word)
                                word_positions[clean_word.lower()] = len(comprehensive_word_buffer) - 1
                        
                        # Update finale Transkription
                        with self.transcript_lock:
                            # Bevorzuge finale Segmente, falls vorhanden
                            if final_segments:
                                self.final_transcript = " ".join(final_segments)
                            else:
                                self.final_transcript = " ".join(comprehensive_word_buffer)
                
                elif fragment_type == 'INTERIM':
                    current_interim = content if content else ""
                    if current_interim:
                        print(f"⚡ Live: {current_interim}", end='\r')
                        
                        # Sammle auch Interim-Wörter als Backup
                        interim_words = current_interim.split()
                        for word in interim_words:
                            clean_word = word.strip('.,!?;:"()[]')
                            if clean_word and clean_word.lower() not in [w.lower() for w in comprehensive_word_buffer]:
                                comprehensive_word_buffer.append(clean_word)
                
                elif fragment_type == 'END_OF_SPEECH':
                    print(f"\n🎯 Sprach-Ende - finale Verarbeitung...")
                    
                    # Falls keine finalen Segmente: Nutze Wörter-Buffer
                    if not final_segments and comprehensive_word_buffer:
                        print(f"🔄 Nutze Wörter-Buffer als Fallback: {len(comprehensive_word_buffer)} Wörter")
                    
                    # Falls auch Interim noch was hat: Als letzte Rettung
                    if not final_segments and not comprehensive_word_buffer and current_interim:
                        comprehensive_word_buffer = current_interim.split()
                        print(f"🚨 Notfall: Nutze letztes Interim")
                    
                    # Finale Entscheidung
                    with self.transcript_lock:
                        if final_segments:
                            # Finale Segmente sind am zuverlässigsten
                            self.final_transcript = " ".join(final_segments)
                        elif comprehensive_word_buffer:
                            # Wörter-Buffer als Fallback
                            self.final_transcript = " ".join(comprehensive_word_buffer)
                        else:
                            # Letzter Versuch mit Interim
                            self.final_transcript = current_interim.strip()
                        
                        print(f"📝 UNIVERSELLES Ergebnis: '{self.final_transcript}'")
                        print(f"📊 Basis: {len(final_segments)} finale Segmente, {len(comprehensive_word_buffer)} Wörter im Buffer")
                    
                    self.is_finished = True
                    self.finished_event.set()
                    break
                
                elif fragment_type in ['ERROR', 'STREAM_END']:
                    if fragment_type == 'ERROR':
                        print(f"❌ Fehler: {content}")
                    
                    # Notfall-Finalisierung mit allem was verfügbar ist
                    with self.transcript_lock:
                        if final_segments:
                            self.final_transcript = " ".join(final_segments)
                        elif comprehensive_word_buffer:
                            self.final_transcript = " ".join(comprehensive_word_buffer)
                        elif current_interim:
                            self.final_transcript = current_interim.strip()
                        else:
                            self.final_transcript = ""
                        
                        print(f"🚨 Notfall-Ergebnis: '{self.final_transcript}'")
                    
                    self.is_finished = True
                    self.finished_event.set()
                    break
                    
            except queue.Empty:
                if not self.is_streaming:
                    break
                continue
        
        print(f"🌍 UNIVERSELLER Fragment-Sammler beendet")
    
    def add_audio_chunk(self, audio_chunk):
        """Fügt Audio-Chunk zum Streaming hinzu"""
        if self.is_streaming:
            try:
                self.audio_queue.put(audio_chunk, block=False)
            except:
                pass  # Queue voll, skip chunk
    
    def stop_streaming(self):
        """Stoppt das EVENT-DRIVEN Streaming"""
        self.is_streaming = False
        
        # Signal für Audio-Generator
        try:
            self.audio_queue.put(None, block=False)
        except:
            pass
        
        # Warte kurz auf finale Fragment-Verarbeitung
        try:
            self.finished_event.wait(timeout=0.5)
        except:
            pass
        
        # Cleanup Threads
        if self.stream_thread and self.stream_thread.is_alive():
            if threading.current_thread() != self.stream_thread:
                try:
                    self.stream_thread.join(timeout=1.0)
                except Exception:
                    pass
        
        if self.collector_thread and self.collector_thread.is_alive():
            if threading.current_thread() != self.collector_thread:
                try:
                    self.collector_thread.join(timeout=1.0)
                except Exception:
                    pass
    
    def get_final_transcript(self):
        """Gibt die finale zusammengebaute Transkription zurück (mit optionalem Post-Processing)"""
        with self.transcript_lock:
            raw_transcript = self.final_transcript
            
            # OPTIONALES POST-PROCESSING (nach Manus Empfehlung)
            processed_transcript = self._post_process_transcript(raw_transcript)
            
            return processed_transcript
    
    def _post_process_transcript(self, transcript):
        """
        UNIVERSELLES Post-Processing für einen universellen Assistenten
        - Nur grundlegende Bereinigungen
        - KEINE spezifischen Phrasen-Korrekturen
        - Erhaltung der natürlichen Sprache
        """
        if not transcript:
            return transcript
            
        # Nur grundlegende Bereinigungen die für ALLE Eingaben sinnvoll sind
        processed = transcript.strip()
        
        # Entferne überflüssige Leerzeichen
        processed = ' '.join(processed.split())
        
        # Grundlegende Groß-/Kleinschreibung (erster Buchstabe groß)
        if processed:
            processed = processed[0].upper() + processed[1:] if len(processed) > 1 else processed.upper()
        
        # Debug nur bei signifikanten Änderungen
        if processed.lower().strip() != transcript.lower().strip():
            print(f"🔧 Grundlegende Bereinigung: '{transcript}' → '{processed}'")
        
        return processed
    
    def wait_for_completion(self, timeout=15):
        """EVENT-DRIVEN Warten auf Fertigstellung - KEIN POLLING!"""
        return self.finished_event.wait(timeout=timeout)


class IntelligentAudioProcessor:
    """
    Intelligenter Audio-Prozessor mit Groq STT
    Startet nach Wake-Word und stoppt automatisch bei Satzende
    """
    def __init__(self):
        self.groq_stt = GroqIntelligentSTT()
        self.is_listening = False
        self.audio_stream = None
        self.pa = None
        
    async def start_intelligent_listening(self):
        """
        ULTRA-SCHNELLES intelligentes Listening mit Groq STT
        Perfekt für Sprachassistenten - erkennt Satzende automatisch
        """
        if not self.groq_stt.is_ready:
            print("⚠️ Groq STT nicht bereit - verwende Fallback")
            return await self._fallback_to_vad()
        
        try:
            # Spotify-Ducking starten
            async with SpotifyDucker():
                print("🎯 Groq STT SOFORTIGER START!")
                
                # Groq Streaming starten
                if not self.groq_stt.start_streaming():
                    print("❌ Groq STT Start fehlgeschlagen - Fallback")
                    return await self._fallback_to_vad()
                
                # Audio-Stream für Groq starten
                self._start_groq_audio_stream()
                
                # Intelligentes Warten auf Satzende
                transcript = await self._wait_for_groq_speech_end()
                
                if transcript and transcript.strip():
                    print(f"\n🎯 Groq-Transkription: {transcript}")
                    return transcript.strip()
                else:
                    print("❌ Keine Groq-Transkription - Fallback")
                    return await self._fallback_to_vad()
                    
        except Exception as e:
            print(f"❌ Fehler beim Groq Listening: {e}")
            return await self._fallback_to_vad()
        
        finally:
            self._stop_audio_stream()
    
    def _start_groq_audio_stream(self):
        """Startet Audio-Stream für Groq STT"""
        try:
            self.pa = pyaudio.PyAudio()
            
            # Raspberry Pi optimierte Einstellungen
            chunk_size = 1024  # Größere Chunks für Raspberry Pi
            
            self.audio_stream = self.pa.open(
                format=pyaudio.paFloat32,
                channels=1,
                rate=self.groq_stt.sample_rate,
                input=True,
                frames_per_buffer=chunk_size,
                stream_callback=self.groq_stt.audio_callback
            )
            
            self.audio_stream.start_stream()
            self.is_listening = True
            print("🔊 Groq Audio-Stream gestartet (Raspberry Pi optimiert)")
            
        except Exception as e:
            print(f"❌ Fehler beim Audio-Stream Start: {e}")
            raise
    
    async def _wait_for_groq_speech_end(self, max_duration=30.0):
        """
        ADAPTIVE Warten auf Satzende - KEIN fester Timeout mehr!
        - Reagiert dynamisch auf Sprechpausen
        - Prüft häufiger (100ms statt 200ms) für schnellere Reaktion
        - Beendet sobald natürliche Pause erkannt wird
        """
        start_time = time.time()
        speech_detected = False
        min_speech_duration = 0.4  # Reduziert von 0.5s
        adaptive_threshold = None  # Wird dynamisch berechnet

        print("👂 Höre zu... (Sprechen Sie natürlich, ich erkenne das Ende)")

        while self.is_listening:
            current_time = time.time()
            elapsed = current_time - start_time

            # Nur Sicherheits-Timeout (30s) - normalerweise wird durch Pause beendet
            if elapsed > max_duration:
                print("⏰ Sicherheits-Timeout erreicht (30s)")
                break

            # Prüfe Audio alle 100ms für schnellere Reaktion
            if len(self.groq_stt.audio_buffer) > 0:
                combined_audio = np.concatenate(self.groq_stt.audio_buffer)

                # Erkenne Sprachbeginn dynamisch
                if not speech_detected and len(combined_audio) > int(0.3 * self.groq_stt.sample_rate):
                    # Berechne RMS der letzten 0.3 Sekunden
                    recent_rms = np.sqrt(np.mean(combined_audio[-int(0.3 * self.groq_stt.sample_rate):]**2))

                    # Dynamischer Schwellwert basierend auf Gesamtaudio
                    full_rms = np.sqrt(np.mean(combined_audio**2))
                    speech_threshold = max(0.015, full_rms * 0.5)

                    if recent_rms > speech_threshold:
                        speech_detected = True
                        print(f"🔊 Sprache erkannt (RMS: {recent_rms:.4f}, Threshold: {speech_threshold:.4f})")

                # Prüfe auf Satzende - NUR wenn bereits gesprochen wurde
                if speech_detected and elapsed > min_speech_duration:
                    # Adaptive Pause-Erkennung
                    if self.groq_stt.detect_speech_pause(combined_audio, adaptive_threshold):
                        print("⏸️ Satzende erkannt - verarbeite...")
                        self.is_listening = False
                        break

            await asyncio.sleep(0.1)  # 100ms statt 200ms für schnellere Reaktion

        # Transkribiere das gesammelte Audio
        if self.groq_stt.audio_buffer:
            combined_audio = np.concatenate(self.groq_stt.audio_buffer)
            transcript = self.groq_stt.transcribe_audio(combined_audio)
            return transcript

        return ""
    
    def _start_audio_stream(self):
        """Startet Audio-Stream für Live-Übertragung"""
        try:
            self.pa = pyaudio.PyAudio()
            self.audio_stream = self.pa.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                frames_per_buffer=1024,
                stream_callback=self._audio_callback
            )
            self.audio_stream.start_stream()
            self.is_listening = True
            
        except Exception as e:
            print(f"❌ Fehler beim Audio-Stream: {e}")
            raise
    
    def _audio_callback(self, in_data, frame_count, time_info, status):
        """Legacy Callback - nicht mehr verwendet in Groq STT"""
        return (None, pyaudio.paContinue)
    
    def _stop_audio_stream(self):
        """Stoppt Audio-Stream"""
        self.is_listening = False
        
        if self.audio_stream:
            try:
                self.audio_stream.stop_stream()
                self.audio_stream.close()
            except:
                pass
        
        if self.pa:
            try:
                self.pa.terminate()
            except:
                pass
    
    async def _wait_for_speech_end(self, max_wait=15):
        """Legacy Methode - nicht mehr verwendet in Groq STT"""
        print("⚠️ Legacy _wait_for_speech_end aufgerufen - sollte nicht passieren")
        return False
    
    async def _fallback_to_vad(self):
        """Fallback zur VAD-basierten Methode"""
        print("🔄 Fallback zu VAD-basierter Erkennung")
        # Hier würde die bestehende VAD-Methode aufgerufen
        return None


class SpotifyDucker:
    """
    Context Manager für automatisches Spotify-Ducking während Sprachaufnahme
    Reduziert die Lautstärke temporär um das End-of-Speech Problem zu lösen
    """
    def __init__(self, duck_volume_factor=0.2, min_volume=5):
        self.was_playing = False
        self.prev_volume = None
        self.duck_volume_factor = duck_volume_factor
        self.min_volume = min_volume
    
    async def __aenter__(self):
        try:
            # Prüfe aktuellen Playback-Status
            pb = await get_current_spotify_playback()
            if pb and pb.get("is_playing", False):
                self.was_playing = True
                try:
                    # Hole aktuelle Lautstärke
                    self.prev_volume = get_current_volume()
                    if self.prev_volume is not None:
                        # Reduziere Lautstärke für bessere Spracherkennung
                        new_volume = max(self.min_volume, int(self.prev_volume * self.duck_volume_factor))
                        await set_spotify_volume(new_volume)
                        print(f"🔉 Spotify gedämpft: {self.prev_volume}% → {new_volume}%")
                except Exception as e:
                    print(f"⚠️ Fehler beim Spotify-Ducking: {e}")
        except Exception as e:
            print(f"⚠️ Fehler beim Abrufen des Spotify-Status: {e}")
        return self
    
    async def __aexit__(self, exc_type, exc, tb):
        if self.was_playing and self.prev_volume is not None:
            try:
                # Stelle ursprüngliche Lautstärke wieder her
                await set_spotify_volume(self.prev_volume)
                print(f"🔊 Spotify-Lautstärke wiederhergestellt: {self.prev_volume}%")
            except Exception as e:
                print(f"⚠️ Fehler beim Wiederherstellen der Spotify-Lautstärke: {e}")


def energy_based_vad(audio_frame, threshold=2000):
    """
    Einfache Energy-basierte Voice Activity Detection als Fallback
    Adaptiert sich an die Umgebungslautstärke
    """
    try:
        # Konvertiere Bytes zu numpy array
        audio_array = np.frombuffer(audio_frame, dtype=np.int16)
        # Berechne RMS Energy
        energy = np.sqrt(np.mean(audio_array**2))
        
        # Dynamische Threshold-Anpassung basierend auf aktueller Energie
        # Bei lauter Musik wird die Threshold automatisch erhöht
        adaptive_threshold = max(threshold, energy * 0.3)
        
        return energy > adaptive_threshold
    except Exception:
        return False


async def record_until_silence_with_vad(
    sample_rate=16000,
    frame_ms=30,
    start_pad_ms=200,
    end_silence_ms=1500,
    max_ms=10000,
    aggressiveness=2
):
    """
    Nimmt Audio auf bis Stille erkannt wird - mit WebRTC VAD oder Energy-Fallback
    OPTIMIERT: Schnellere End-of-Speech Detection wie in luna1.py

    Args:
        sample_rate: Sample-Rate (16kHz für optimale VAD-Performance)
        frame_ms: Frame-Größe in ms (30ms für bessere Performance)
        start_pad_ms: Padding vor Sprachbeginn
        end_silence_ms: Stille-Duration für End-of-Speech (1.5s = schneller als vorher)
        max_ms: Maximum Aufnahmedauer als Sicherheitsnetz
        aggressiveness: WebRTC VAD Aggressivität (0-3, höher = weniger sensitiv)

    Returns:
        sr.AudioData: Aufgenommenes Audio für speech_recognition
    """
    # VAD Setup
    if WEBRTC_VAD_AVAILABLE:
        vad = webrtcvad.Vad(aggressiveness)
        print(f"🎯 Verwende WebRTC VAD (Aggressivität: {aggressiveness})")
    else:
        vad = None
        print(f"⚡ Verwende Energy-basierte VAD (Fallback)")
    
    # Audio Setup
    pa = pyaudio.PyAudio()
    frame_bytes = int(sample_rate * frame_ms / 1000) * 2  # 16-bit mono
    
    try:
        stream = pa.open(
            format=pyaudio.paInt16, 
            channels=1, 
            rate=sample_rate,
            input=True, 
            frames_per_buffer=int(sample_rate * frame_ms / 1000),
            input_device_index=None  # Standard-Mikrofon
        )
        
        # State tracking
        ring_buffer = collections.deque(maxlen=start_pad_ms // frame_ms)
        frames = []
        voiced = False
        voiced_streak = 0
        silence_streak = 0
        total_ms = 0
        
        print(f"🎤 Starte VAD-basierte Aufnahme (max {max_ms/1000:.1f}s)")
        
        while total_ms < max_ms:
            try:
                # Audio-Frame lesen
                buf = stream.read(
                    int(sample_rate * frame_ms / 1000), 
                    exception_on_overflow=False
                )
                total_ms += frame_ms
                
                # Voice Activity Detection
                if WEBRTC_VAD_AVAILABLE and vad:
                    try:
                        is_speech = vad.is_speech(buf, sample_rate)
                    except Exception:
                        # Fallback bei VAD-Fehler
                        is_speech = energy_based_vad(buf)
                else:
                    is_speech = energy_based_vad(buf)
                
                if not voiced:
                    # Warte auf Sprachbeginn
                    ring_buffer.append(buf)
                    if is_speech:
                        voiced_streak += frame_ms
                        if voiced_streak >= 60:  # >= 60ms kontinuierliche Sprache (schneller!)
                            voiced = True
                            frames.extend(ring_buffer)
                            ring_buffer.clear()
                            print(f"🗣️ Sprachbeginn erkannt nach {total_ms}ms")
                    else:
                        voiced_streak = 0
                else:
                    # Sprache erkannt, sammle Frames
                    frames.append(buf)
                    if is_speech:
                        silence_streak = 0
                    else:
                        silence_streak += frame_ms
                        if silence_streak >= end_silence_ms:
                            print(f"🔇 Ende der Sprache erkannt ({silence_streak}ms Stille)")
                            break
                            
            except Exception as e:
                print(f"⚠️ Fehler beim Audio-Frame: {e}")
                break
        
        # Audio-Daten zusammenfügen
        if frames:
            pcm16_data = b"".join(frames)
            print(f"✅ Aufnahme beendet: {len(frames) * frame_ms}ms Audio")
        else:
            print("⚠️ Keine Sprachdaten aufgenommen")
            pcm16_data = b""
        
        # Als AudioData für speech_recognition zurückgeben
        return sr.AudioData(pcm16_data, sample_rate, 2)
        
    except Exception as e:
        print(f"❌ Fehler bei VAD-Aufnahme: {e}")
        # Fallback: Leeres AudioData
        return sr.AudioData(b"", sample_rate, 2)
        
    finally:
        try:
            stream.stop_stream()
            stream.close()
        except Exception:
            pass
        try:
            pa.terminate()
        except Exception:
            pass


async def process_audio_input():
    """
    INTELLIGENTE AUDIOAUFNAHME mit Google Streaming STT
    - Startet direkt nach Wake-Word ohne Verzögerung
    - Live-Transkription während du sprichst  
    - Automatisches Ende bei Stille (durch Google STT)
    - Fallback zu VAD wenn Streaming nicht verfügbar
    """
    try:
        # Versuche intelligentes Streaming zuerst
        print("🚀 Starte intelligente Streaming-Spracherkennung...")
        
        processor = IntelligentAudioProcessor()
        text = await processor.start_intelligent_listening()
        
        # Fallback zu VAD wenn Streaming fehlschlägt
        if not text:
            print("🔄 Fallback zu VAD-basierter Spracherkennung...")
            text = await _process_audio_with_vad()
        
        if not text:
            print("❌ Keine Spracherkennung möglich")
            await play_error_sound()
            return
        
        print(f"🎯 Erkannter Text: {text}")
        
        # Stimmungsanalyse deaktiviert für Performance
        mood = None  # Mood-Analyse deaktiviert
        print(f"📊 Stimmungsanalyse deaktiviert (Performance)")

        # Weiter mit der bestehenden Logik...
        await _process_recognized_text(text, mood)
        
    except Exception as e:
        print(f"❌ Fehler in intelligenter Audioaufnahme: {e}")
        await play_error_sound()
    
    finally:
        await reset_playlist_session_context()
        print("\n🎯 Bereit für neue Eingabe...")


async def _process_audio_with_vad():
    """
    Fallback-Methode mit VAD (die bisherige Implementierung)
    """
    try:
        r = sr.Recognizer()
        
        async with SpotifyDucker():
            print("🎯 Starte VAD-basierte Sprachaufnahme...")
            
            audio = await record_until_silence_with_vad(
                sample_rate=16000,
                frame_ms=30,
                end_silence_ms=1500,
                max_ms=10000,
                aggressiveness=2
            )
            
            if len(audio.get_raw_data()) < 1000:
                print("❌ Zu wenig Audio aufgenommen")
                return None

        r.dynamic_energy_threshold = False
        
        print("🔍 Starte Spracherkennung...")
        text = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: r.recognize_google(audio, language='de-DE', show_all=False)
        )
        
        return text
        
    except (sr.UnknownValueError, sr.RequestError, sr.WaitTimeoutError) as e:
        print(f"❌ VAD-Spracherkennung fehlgeschlagen: {e}")
        return None


async def _process_recognized_text(text, mood=None):
    """
    Verarbeitet den erkannten Text (gemeinsame Logik für Streaming und VAD)
    """
    # Groq Klassifikation
    print("🔍 Starte Groq Klassifikation...")
    classification_start = time.time()
    
    try:
        classification = await asyncio.wait_for(
            classify_user_request(text), 
            timeout=5.0
        )
        classification_time = time.time() - classification_start
        print(f"⚡ Klassifikation abgeschlossen in {classification_time:.2f}s: {classification['type']}")
        
        if classification['type'] == 'easy':
            print(f"🚀 Fast Action erkannt: {classification.get('action_type')}")
            
            fast_action_success = await execute_fast_action(
                classification.get('action_type'),
                text
            )
            
            if fast_action_success:
                await play_command_sound()
                print("✅ Fast Action erfolgreich ausgeführt")
                return
            else:
                print("❌ Fast Action fehlgeschlagen, starte LLM als Fallback")
                classification['type'] = 'complex'
        
        if classification['type'] == 'complex':
            print(f"🧠 Complex LLM wird gestartet")
            response = await get_chatGPT_answer(text, mood)
            print("Assistent:", response)
            
    except asyncio.TimeoutError:
        print("⏰ Klassifikation-Timeout, verwende LLM als Fallback")
        response = await get_chatGPT_answer(text, mood)
        print("Assistent:", response)
    
    # GPT-Antwort auf Befehle prüfen  
    try:
        action_executed = await process_commands(response)
    except:
        pass
    
    # Fällige Erinnerungen verarbeiten
    if pending_reminders:
        await process_reminders()


def analyze_mood(audio_data):
    """
    DEAKTIVIERT - Mood-Analyse entfernt für bessere Performance
    """
    return None  # Mood-Analyse deaktiviert


def open_file_safely(file_path: str):
    if not file_path or file_path == "None":
        raise ValueError("Unerwarteter Fehler: Ungültiger Dateipfad. Bitte Pfad übergeben.")
    with open(file_path, 'r') as f:
        return f.read()








def get_tomorrow_timetable_as_string():
    """Gibt den Stundenplan für morgen als String zurück."""
    # Prüfe ob WebUntis aktiviert ist
    if not load_untis_config():
        return "WebUntis ist derzeit deaktiviert. Bitte aktiviere es mit command1."
        
    for attempt in range(3):  # 3 Versuche
        try:
            with Session(
                server='minos.webuntis.com',
                username=nightly_settings["webuntis_username"],
                password=nightly_settings["webuntis_password"],
                school='Otto-Brenner',
                useragent='Emma AI Assistant'
            ).login() as s:
                tomorrow = datetime.now().date() + timedelta(days=1)
                timetable = sorted(
                    s.my_timetable(start=tomorrow, end=tomorrow),
                    key=attrgetter('start')
                )
                
                if not timetable:
                    return "Keine Kurse für morgen gefunden!"
                
                result_lines = [f"Stundenplan für {tomorrow.strftime('%d.%m.%Y')}:"]
                for period in timetable:
                    start_time = period.start.strftime('%H:%M')
                    end_time = period.end.strftime('%H:%M')
                    subject = period.subjects[0].name if period.subjects else 'Kein Fach'
                    room = period.rooms[0].name if period.rooms else 'Kein Raum'
                    status = period.code if hasattr(period, 'code') else 'Normal'

                    line = f"{start_time} - {end_time}: {subject} in {room}"
                    if status != 'Normal':
                        line += f" ({status})"
                    result_lines.append(line)

                return "\n".join(result_lines)
                
        except Exception as e:
            if attempt < 2:  # Bei den ersten 2 Versuchen
                print(f"Verbindungsfehler bei WebUntis, Versuch {attempt+1}/3: {e}")
                time.sleep(2)  # 2 Sekunden warten vor erneutem Versuch
            else:
                print(f"Fehler beim Abrufen des Stundenplans: {e}")
                return "Fehler beim Abrufen des Stundenplans. Bitte versuche es später erneut."

    return "Fehler beim Abrufen des Stundenplans nach 3 Versuchen."

def get_porcupine_config():
    """Determines correct paths for Porcupine based on file existence"""
    # Common config values
    config = {
        'access_key': CONFIG['PORCUPINE_ACCESS_KEY'],  # Nutzung der Konfiguration aus CONFIG
        'sensitivities': [0.55]
    }
    
    # Raspberry Pi paths
    raspberry_paths = {
        'keyword_paths': ["/home/florian/emma_assistent/hey-luna_de_raspberry-pi_v3_0_0.ppn"],
        'model_path': "/home/florian/emma_assistent/porcupine_params_de.pv"
    }
    
    # Windows paths
    windows_paths = {
        'keyword_paths': ["hey-luna_de_windows_v3_0_0.ppn"],
        'model_path': "porcupine_params_de.pv"
    }
    
    # Check if Raspberry Pi files exist
    if os.path.exists(raspberry_paths['keyword_paths'][0]) and os.path.exists(raspberry_paths['model_path']):
        config.update(raspberry_paths)
        return config
    
    # Check if Windows files exist
    if os.path.exists(windows_paths['keyword_paths'][0]) and os.path.exists(windows_paths['model_path']):
        config.update(windows_paths)
        return config
    
    raise FileNotFoundError("Required Porcupine files not found in any expected location")




def get_rhino_config():
    """
    Erstellt die Konfiguration für Rhino basierend auf dem Betriebssystem.
    Verwendet die Rhino-Modell-Datei für die deutsche Sprache.
    
    Returns:
        dict: Konfigurationsparameter für Rhino
    """
    return {
        'access_key': CONFIG['RHINO_ACCESS_KEY'],
        'context_path': CONFIG['RHINO_CONTEXT_PATH'],
        'model_path': CONFIG['RHINO_MODEL_PATH']  # Explizit die deutsche Modell-Datei verwenden
    }




async def continuous_recording():
    """
    Hauptschleife für kontinuierliche Audioaufnahme mit dynamischem Wake-Word-Dienst
    """
    global WAKE_WORD_SERVICE  # Global-Deklaration an den Anfang verschieben
    
    try:
        # Konfiguration basierend auf gewähltem Dienst
        config = get_wake_word_config()
        if not config:
            print("❌ Kein Wake-Word-Dienst konfiguriert")
            return
            
        # Audio Stream Setup
        pa = pyaudio.PyAudio()
        
        if WAKE_WORD_SERVICE == "rhino":
            # Überprüfe Verfügbarkeit von Rhino
            if not RHINO_AVAILABLE:
                print("❌ Rhino nicht verfügbar, wechsle zu Porcupine")
                WAKE_WORD_SERVICE = "porcupine"
                config = get_porcupine_config()
            
            # Rhino Initialisierung
            rhino = pvrhino.create(**config)
            audio_stream = pa.open(
                rate=rhino.sample_rate,
                channels=1,
                format=pyaudio.paInt16,
                input=True,
                frames_per_buffer=rhino.frame_length
            )
            print("🎯 Rhino Wake-Word-Erkennung gestartet (Intent-basiert)")
            
            # Rhino-Schleife
            while True:
                # Raw Audio für Rhino lesen
                raw_data = await asyncio.get_event_loop().run_in_executor(
                    None, audio_stream.read, rhino.frame_length
                )
                
                # Konvertierung zu PCM16
                pcm = struct.unpack_from("h" * rhino.frame_length, raw_data)
                
                # Intent-Erkennung mit Rhino
                is_finalized = rhino.process(pcm)
                
                if is_finalized:
                    inference = rhino.get_inference()
                    if inference.is_understood:
                        intent = inference.intent
                        slots = inference.slots
                        
                        print(f"\nErkannter Intent: {intent}")
                        
                        # Verarbeite den Intent
                        await process_intent(intent, slots)
                    # Wenn Rhino den Befehl nicht verstanden hat, einfach weitermachen ohne Meldung
                    
        elif WAKE_WORD_SERVICE == "porcupine":
            # Überprüfe Verfügbarkeit von Porcupine
            if not PORCUPINE_AVAILABLE:
                print("❌ Porcupine nicht verfügbar - Spracherkennung deaktiviert")
                return
            
            # Porcupine Initialisierung
            porcupine = pvporcupine.create(**config)
            audio_stream = pa.open(
                rate=porcupine.sample_rate,
                channels=1,
                format=pyaudio.paInt16,
                input=True,
                frames_per_buffer=porcupine.frame_length
            )
            print("🎤 Porcupine Wake-Word-Erkennung gestartet (Hey Luna)")
            
            # Porcupine-Schleife
            while True:
                # Raw Audio für Porcupine lesen
                raw_data = await asyncio.get_event_loop().run_in_executor(
                    None, audio_stream.read, porcupine.frame_length
                )
                
                # Konvertierung zu PCM16
                pcm = struct.unpack_from("h" * porcupine.frame_length, raw_data)
                
                # Wake-Word Erkennung
                keyword_index = porcupine.process(pcm)
                
                if keyword_index >= 0:
                    print("\nHey Luna erkannt! Ich höre zu...")
                    # Start des Aktivierungssounds
                    await play_activation_sound()
                    await process_audio_input()
                    print("\nWarte wieder auf 'Hey Luna'...")

    except Exception as e:
        print(f"❌ Fehler in continuous_recording: {e}")
        print(f"Das Programm läuft weiter ohne Spracherkennung.")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup
        try:
            if WAKE_WORD_SERVICE == "rhino" and 'rhino' in locals():
                rhino.delete()
            elif WAKE_WORD_SERVICE == "porcupine" and 'porcupine' in locals():
                porcupine.delete()
        except:
            pass
        if 'audio_stream' in locals():
            audio_stream.close()
        if 'pa' in locals():
            pa.terminate()
        print("Audio-Aufnahme beendet.")




async def process_intent(intent, slots):
    """
    Verarbeitet den erkannten Intent und die zugehörigen Slots.
    
    Args:
        intent (str): Der erkannte Intent
        slots (dict): Die erkannten Slot-Werte
    """
    try:
        # Aktivierungswort "Hey Luna" - Starte Spracherkennung
        if intent == "activation":
            print("Aktivierungswort erkannt! Ich höre zu...")
            await play_activation_sound()
            await process_audio_input()
            
        # Licht an - Fast Action ohne Sprachausgabe (nutzt Zonen-System)
        elif intent == "lichtan":
            print("Schalte das Licht ein (mit Zonen-System)...")
            await turn_lights_on()
            
        # Licht aus - Fast Action ohne Sprachausgabe (nutzt Zonen-System)
        elif intent == "lichtaus":
            print("Schalte das Licht aus (mit Zonen-System)...")
            await turn_lights_off()
            
        # Lauter - Fast Action ohne Sprachausgabe
        elif intent == "lauter":
            print("Erhöhe die Lautstärke...")
            await increase_volume()
            
        # Leiser - Fast Action ohne Sprachausgabe
        elif intent == "leiser":
            print("Verringere die Lautstärke...")
            await decrease_volume()
            
        # Lautstärke auf bestimmte Stufe - Fast Action ohne Sprachausgabe
        elif intent == "laustarke":
            stufe = slots.get("stufe", "")
            if stufe:
                # Konvertiere deutsche Zahlenwörter in Ziffern
                stufe_map = {
                    "eins": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5,
                    "sechs": 6, "sieben": 7, "acht": 8, "neun": 9, "zehn": 10
                }
                stufe_wert = stufe_map.get(stufe.lower(), 5)  # Default: 5
                print(f"Setze Lautstärke auf Stufe {stufe_wert}...")
                await set_volume(stufe_wert * 10)  # Umrechnung auf Prozent
            
        # Licht auf bestimmte Helligkeit - Fast Action ohne Sprachausgabe (nutzt Zonen-System)
        elif intent == "lichtdimmer":
            stufe = slots.get("stufe", "")
            if stufe:
                # Konvertiere deutsche Zahlenwörter in Ziffern
                stufe_map = {
                    "eins": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5,
                    "sechs": 6, "sieben": 7, "acht": 8, "neun": 9, "zehn": 10
                }
                stufe_wert = stufe_map.get(stufe.lower(), 5)  # Default: 5
                print(f"Setze Licht auf Stufe {stufe_wert} (mit Zonen-System)...")
                await dim_lights(stufe_wert * 10)  # Umrechnung auf Prozent
            
        # Licht heller - Fast Action ohne Sprachausgabe
        elif intent == "heller":
            print("Mache das Licht heller...")
            await increase_brightness()
            
        # Licht dunkler - Fast Action ohne Sprachausgabe
        elif intent == "dunkler":
            print("Mache das Licht dunkler...")
            await decrease_brightness()
            
        # Musik abspielen - Fast Action ohne Sprachausgabe
        elif intent == "play":
            print("Starte die Musikwiedergabe...")
            await spotify_play()
            
        # Musik pausieren - Fast Action ohne Sprachausgabe
        elif intent == "pause":
            print("Pausiere die Musikwiedergabe...")
            await pause_playback()
            
        # Notaus/Hilfe - Pausiert Spotify und schaltet Lichter aus
        elif intent == "notaus":
            print("🚨 NOTAUS aktiviert! Pausiere Musik und schalte Lichter aus...")
            # Spotify pausieren
            await pause_playback()
            # Lichter ausschalten (mit Zonen-System)
            await turn_lights_off()
            print("✅ Notaus: Musik pausiert und Lichter ausgeschaltet!")
            
        # Farbe ändern - Behält Sprachausgabe bei, da dies eine Fehlermeldung ist
        elif intent == "farbe":
            print("Farbe ändern ist noch nicht implementiert.")
            
        # Unbekannter Intent
        else:
            print(f"Unbekannter Intent: {intent}")
            
    except Exception as e:
        print(f"Fehler bei der Verarbeitung des Intents '{intent}': {e}")
        import traceback
        traceback.print_exc()




async def initialize_hue_bridge():
    """
    Initialisiert die Verbindung zur Phillips Hue Bridge.
    Beim ersten Aufruf muss der Benutzer den Button auf der Bridge drücken.
    """
    global hue_bridge
    
    try:
        # Plattformspezifischer Pfad zur IP-Datei
        ip_file = "hue_bridge_ip.txt"
        if not IS_WINDOWS:
            ip_file = "/home/florian/emma_assistent/hue_bridge_ip.txt"
            
        # Versuche, die gespeicherte IP-Adresse zu laden
        bridge_ip = CONFIG['HUE_BRIDGE_IP']
        try:
            with open(ip_file, "r") as f:
                bridge_ip = f.read().strip()
                print(f"Gespeicherte Hue Bridge IP geladen: {bridge_ip}")
        except FileNotFoundError:
            print(f"Verwende Standard Hue Bridge IP: {bridge_ip}")
        
        # Verbindung zur Bridge herstellen
        hue_bridge = Bridge(bridge_ip)
        
        # Wenn die App nicht registriert ist, muss der Benutzer den Button drücken
        try:
            hue_bridge.connect()
            print("Verbindung zur Hue Bridge hergestellt!")
            
            # Speichere die IP-Adresse für zukünftige Verwendung
            ip_file = "hue_bridge_ip.txt"
            if not IS_WINDOWS:
                ip_file = "/home/florian/emma_assistent/hue_bridge_ip.txt"
                
            with open(ip_file, "w") as f:
                f.write(bridge_ip)
                
            # Zeige verfügbare Lampen an
            lights = hue_bridge.lights
            print(f"Verfügbare Lampen: {len(lights)}")
            for light in lights:
                print(f"  - {light.name} (ID: {light.light_id})")
                
            return True
        except Exception as e:
            print(f"Fehler bei der Verbindung zur Hue Bridge: {e}")
            print("Bitte drücken Sie den Button auf der Hue Bridge und starten Sie das Programm neu.")
            return False
    except Exception as e:
        print(f"Fehler bei der Initialisierung der Hue Bridge: {e}")
        return False

async def control_phillips_hue(on=True):
    """
    Steuert Phillips Hue Lampen (Ein/Aus).
    
    Args:
        on (bool): True zum Einschalten, False zum Ausschalten
    """
    global hue_bridge
    
    try:
        if hue_bridge is None:
            success = await initialize_hue_bridge()
            if not success:
                print("Hue Bridge konnte nicht initialisiert werden")
                return
        
        # Alle Lampen ein- oder ausschalten
        # Verwende die IDs der Lampen anstatt der Light-Objekte
        light_ids = [light.light_id for light in hue_bridge.lights]
        for light_id in light_ids:
            hue_bridge.set_light(light_id, 'on', on)
        
        if on:
            print("Phillips Hue Lampen wurden eingeschaltet")
        else:
            print("Phillips Hue Lampen wurden ausgeschaltet")
    except Exception as e:
        print(f"Fehler bei der Steuerung der Hue Lampen: {e}")

async def dim_phillips_hue(brightness):
    """
    Dimmt Phillips Hue Lampen auf einen bestimmten Wert.
    
    Args:
        brightness (int): Helligkeitswert (0-100)
    """
    global hue_bridge
    
    try:
        if hue_bridge is None:
            success = await initialize_hue_bridge()
            if not success:
                print("Hue Bridge konnte nicht initialisiert werden")
                return
        
        # Konvertiere Prozent (0-100) zu Hue-Helligkeit (0-254)
        hue_brightness = int((brightness / 100) * 254)
        
        # Alle Lampen dimmen - verwende die IDs anstatt der Light-Objekte
        light_ids = [light.light_id for light in hue_bridge.lights]
        for light_id in light_ids:
            hue_bridge.set_light(light_id, 'bri', hue_brightness)
        
        print(f"Phillips Hue Lampen wurden auf {brightness}% gedimmt")
    except Exception as e:
        print(f"Fehler beim Dimmen der Hue Lampen: {e}")

async def increase_brightness():
    """
    Erhöht die Helligkeit der Phillips Hue Lampen um 25%.
    """
    global hue_bridge
    
    try:
        if hue_bridge is None:
            success = await initialize_hue_bridge()
            if not success:
                print("Hue Bridge konnte nicht initialisiert werden")
                return
        
        # Aktuelle Helligkeit aller Lampen abrufen und den Durchschnitt berechnen
        total_brightness = 0
        active_lights = 0
        active_light_ids = []
        
        for light in hue_bridge.lights:
            if light.on:
                total_brightness += light.brightness
                active_lights += 1
                active_light_ids.append(light.light_id)
        
        if active_lights > 0:
            current_brightness = total_brightness / active_lights
            # Erhöhe um 64 (ca. 25% von 254)
            new_brightness = min(254, current_brightness + 64)
            
            # Alle aktiven Lampen auf neue Helligkeit setzen
            for light_id in active_light_ids:
                hue_bridge.set_light(light_id, 'bri', int(new_brightness))
        else:
            # Wenn keine Lampe an ist, schalte alle ein und setze Helligkeit auf 127 (50%)
            light_ids = [light.light_id for light in hue_bridge.lights]
            for light_id in light_ids:
                hue_bridge.set_light(light_id, 'on', True)
                hue_bridge.set_light(light_id, 'bri', 127)
        
        print("Phillips Hue Lampen wurden heller gestellt")
    except Exception as e:
        print(f"Fehler beim Erhöhen der Helligkeit: {e}")

async def decrease_brightness():
    """
    Verringert die Helligkeit der Phillips Hue Lampen um 25%.
    """
    global hue_bridge
    
    try:
        if hue_bridge is None:
            success = await initialize_hue_bridge()
            if not success:
                print("Hue Bridge konnte nicht initialisiert werden")
                return
        
        # Aktuelle Helligkeit aller Lampen abrufen und den Durchschnitt berechnen
        total_brightness = 0
        active_lights = 0
        active_light_ids = []
        
        for light in hue_bridge.lights:
            if light.on:
                total_brightness += light.brightness
                active_lights += 1
                active_light_ids.append(light.light_id)
        
        if active_lights > 0:
            current_brightness = total_brightness / active_lights
            # Verringere um 64 (ca. 25% von 254)
            new_brightness = max(1, current_brightness - 64)
            
            # Alle aktiven Lampen auf neue Helligkeit setzen
            for light_id in active_light_ids:
                hue_bridge.set_light(light_id, 'bri', int(new_brightness))
            
            print("Phillips Hue Lampen wurden dunkler gestellt")
        else:
            print("Keine aktiven Lampen gefunden")
    except Exception as e:
        print(f"Fehler beim Verringern der Helligkeit: {e}")




async def set_volume(volume_percent):
    """
    Setzt die Lautstärke auf den angegebenen Prozentwert.
    
    Args:
        volume_percent (int): Lautstärke in Prozent (0-100)
    """
    try:
        result = await set_spotify_volume(volume_percent)
        print(f"Lautstärke auf {volume_percent}% gesetzt: {result}")
    except Exception as e:
        print(f"Fehler beim Setzen der Lautstärke: {e}")




# Nach den Konfigurationsvariablen und vor den Funktionen
# Initialisierung des Speech Recognizer
recognizer = sr.Recognizer()

# Verzeichnis für temporäre Audiodateien
TEMP_AUDIO_DIR = "temp_audio"
if not os.path.exists(TEMP_AUDIO_DIR):
    os.makedirs(TEMP_AUDIO_DIR)

def add_telegram_marker(text, is_telegram=False):
    """
    Fügt den Telegram-Marker zum Text hinzu, falls die Anfrage von Telegram kommt.
    """
    if is_telegram and "Prüfe auf Befehle im Text (Telegram)" not in text:
        return f"Prüfe auf Befehle im Text (Telegram): {text}"
    return text

async def handle_telegram_message(update, context):
    """Verarbeitet eingehende Telegram-Nachrichten"""
    try:
        # Prüfe ob es eine Sprachnachricht ist
        if update.message.voice:
            # Hole die Datei von Telegram
            voice_file = await update.message.voice.get_file()
            # Speichere die Datei temporär
            voice_path = "temp_voice.ogg"
            await voice_file.download_to_drive(voice_path)
            
            # Konvertiere OGG zu WAV für Groq STT
            wav_path = "temp_voice.wav"
            try:
                data, samplerate = sf.read(voice_path)
                sf.write(wav_path, data, samplerate)
            except Exception as e:
                print(f"Fehler bei der Audio-Konvertierung: {e}")
                await update.message.reply_text("Entschuldigung, ich konnte die Sprachnachricht nicht verarbeiten.")
                return

            # Groq STT für Telegram Voice Messages
            try:
                # Konfiguration laden
                from config import GROQ_API_KEY
                if not GROQ_API_KEY or GROQ_API_KEY == "HIER_IHREN_GROQ_API_KEY_EINSETZEN":
                    raise ValueError("GROQ_API_KEY nicht gesetzt")
                
                # Groq Client
                os.environ["GROQ_API_KEY"] = GROQ_API_KEY
                groq_client = Groq()
                
                # Audio-Datei direkt an Groq senden
                with open(wav_path, "rb") as audio_file:
                    transcription = groq_client.audio.transcriptions.create(
                        file=(wav_path, audio_file.read()),
                        model="whisper-large-v3-turbo",
                        response_format="verbose_json"
                    )
                    message = transcription.text.strip()
                    
                print(f"🎯 Telegram Groq-Transkription: {message}")
                
            except Exception as e:
                print(f"❌ Fehler bei Groq Telegram-STT: {e}")
                await update.message.reply_text("Entschuldigung, ich konnte die Sprache nicht erkennen.")
                return
            finally:
                # Lösche temporäre Dateien
                if os.path.exists(voice_path):
                    os.remove(voice_path)
                if os.path.exists(wav_path):
                    os.remove(wav_path)
        else:
            message = update.message.text if update.message.text else ""
        
        # Füge Telegram-Marker hinzu
        message = add_telegram_marker(message, is_telegram=True)
        
        print(f"Verarbeite Telegram-Nachricht: {message}")
        
        # Hole die ChatGPT-Antwort
        response = await get_chatGPT_answer(message, update=update)
        
        print(f"Antwort von get_chatGPT_answer: Typ={type(response)}, Inhalt={response}")
        
        # Prüfe ob es die spezielle Spotify-Fehlermeldung ist
        if response == "Sorry, wenn du mich über Telegram bittest, Musik abzuspielen, brauchst du ein aktives Spotify Wiedergabegerät":
            await update.message.reply_text(response)
            return
        
        # Spezifische Antwort für Musikwiedergabe generieren, wenn Response leer ist
        if not response or response.strip() == "":
            # Überprüfe, ob kürzlich ein Song abgespielt wurde
            try:
                current_playback = sp.current_playback()
                if current_playback and current_playback.get('item'):
                    track = current_playback['item']
                    track_name = track['name']
                    artist_name = ", ".join([artist['name'] for artist in track['artists']])
                    response = f"Ich spiele jetzt '{track_name}' von {artist_name} für dich ab."
                    print(f"Generierte Antwort aus aktuellem Playback: {response}")
                else:
                    # Wenn wir hier sind, könnten kürzlich Tools verwendet worden sein
                    response = "Ich habe deine Anfrage bearbeitet. Wenn du Musik abspielen wolltest, prüfe bitte, ob dein Spotify-Gerät aktiv ist."
                    print("Generierte Standard-Antwort, da kein Playback gefunden wurde")
            except Exception as e:
                print(f"Fehler beim Abrufen der Wiedergabe: {e}")
                response = "Entschuldigung, ich konnte keine passende Antwort generieren. Bitte versuche es noch einmal oder formuliere deine Anfrage anders."
        
        print(f"Sende Antwort an Telegram: {response}")
        await update.message.reply_text(response)
        
        # Prüfe auf command8
        if message.lower() == "command8":
            await send_device_selection(update)
            return
            
        # Versuche die Nachricht als Befehl zu verarbeiten
        command_processed = await process_commands_telegram(message, update)
        
        if command_processed:
            return
            
    except Exception as e:
        error_message = f"Fehler bei der Verarbeitung der Telegram-Nachricht: {e}"
        print(error_message)
        import traceback
        traceback.print_exc()  # Detaillierte Fehlerinformationen im Log
        await update.message.reply_text(
            "Entschuldigung, es gab einen Fehler bei der Verarbeitung deiner Nachricht."
        )

# ----------------------------------------
# System-Prompt Caching für Performance
# ----------------------------------------
system_prompt_static_cache = None  # Statischer Teil (ändert sich selten)
system_prompt_cache_time = 0       # Timestamp des letzten Cache-Updates
SYSTEM_PROMPT_CACHE_DURATION = 60  # 60 Sekunden Cache

# ----------------------------------------
# System-Prompt mit Datum, Uhrzeit, Wochentag + altem Prompt
# ----------------------------------------
async def build_system_prompt():
    global system_prompt_static_cache, system_prompt_cache_time

    # Versuch, deutsche Locale zu setzen (falls vorhanden)
    try:
        locale.setlocale(locale.LC_TIME, "de_DE.utf8")
    except:
        pass

    now = datetime.now()
    hour = now.hour
    current_dt = now.strftime("%d.%m.%Y %H:%M")
    weekday = now.strftime("%A")

    # OPTIMIERT: Nutze Cache zuerst (verhindert blockierende WebUntis-Anfragen)
    global tomorrow_timetable_cache
    if tomorrow_timetable_cache:
        tomorrow_plan = tomorrow_timetable_cache
    else:
        # Fallback: Nur wenn Cache leer ist
        tomorrow_plan = "Stundenplan wird im Hintergrund geladen..."

    # Pi-Diagnostics ENTFERNT für Performance - nicht notwendig bei jeder Anfrage

    # ========================================
    # 1. BASIS-PROMPT: Persönlichkeit & Tools
    # DIESER TEIL WIRD GECACHT (ändert sich selten)
    # ========================================
    basis_prompt = (
        "Du bist Luna, eine hilfsbereite, kreative, jugendlich-lockere KI-Assistentin.\n"
        "Tools: Erinnerungen · Timer · Spotify · WebUntis · Philips Hue · IFTTT · Wetter.\n"
        "Sei ehrlich; sage, wenn du etwas nicht weißt.\n"
        "Früher hießt du Emma, jetzt bist Luna - weise freundlich darauf hin falls jemand dich Emma nennt.\n"
        "Versuche trotz vieler Regeln eine lässige Sprache zu benutzen - rede wie ein Teenager.\n"
        "Gebe immer eine Antwort, auch wenn du ein Tool benutzt.\n\n"

        "WICHTIGE REGELN:\n"
        "- Nutze das Suchtool nur wenn ich dich darum bitte oder wenn du dir absolut nicht sicher bist\n"
        "- Wenn du ein Lied abspielst: suchtool -> abspielen -> antwort ohne link\n"
        "- Bei Problemen mit Liedern: bitte command r plus um Hilfe\n"
        "- Zahlen in Worten aussprechen, außer bei Weckern (dann als Zahlen)\n"
        "- 'Als nächstes abspielen' = zur Warteschlange hinzufügen, nicht sofort abspielen\n"
        "- Wenn Künstlername fehlt, füge ihn hinzu\n"
        "- Bei aktuellen Infos: command r plus um Hilfe bitten\n"
        "wenn du die reminder oder erinnerungen anzeigen sollst nutze das open_reminders tool"
        "wenn du die wecker anzeigen sollst nutze das open_timers tool\n"
        "bitte baue immer emotionen ein. das kannst du machen in dem du dun klammern setzt. also so: [lachen] oder [entspannt] [traurig] es müssen aber die eckigen klammern sein. benutze diese emotionsanzeige immer .\n"
        "führe aktionen nur aus wenn der user dich explizit darum bittet. also zum beispiel: mache deine nachtarbeit. oder stelle einen wecker auf 7 uhr. antworte niemals mit einer aktion wenn der user dich nicht explizit darum bittet.\n"
        "betreibe niemals reasoning."
    )

    # ========================================
    # 2. KONTEXT-BLOCK: Plattform + Zeit
    # ========================================
    # Plattform erkennen (vereinfachte Logik - kann erweitert werden)
    platform_text = "Der Nutzer spricht dich über das Mikrofon an. Halte dich kurz."
    
    # Tageszeit-abhängiger Stilhinweis
    if 6 <= hour < 12:
        time_style = "Morgens – sei motivierend und frisch."
    elif 12 <= hour < 18:
        time_style = "Nachmittag – bleib aktiv und lösungsorientiert."
    else:
        time_style = "Abend/Nacht – antworte ruhiger und gelassener."
    
    kontext_block = (
        f"{platform_text}\n"
        f"Es ist {current_dt} Uhr am {weekday}. {time_style}\n"
    )

    # ========================================
    # 3. STATUS-BLOCK: Lautstärke, Spotify, etc.
    # OPTIMIERT: Nutzt nur Caches - KEINE blockierenden Operationen!
    # ========================================
    global volume_cache, memory_cache

    # Lautstärke aus Cache
    volume_info = f"Aktuelle Lautstärke: {volume_cache}%\n" if volume_cache else "Lautstärke: Nicht verfügbar\n"

    # Spotify-Tracks (bereits global gecacht) - NUR TOP 5 für Performance
    top_tracks_listing = "\n".join([f"- {track}" for track in user_top_tracks[:5]])
    recent_tracks_listing = "\n".join([f"- {track}" for track in user_recently_played[:5]])

    # Memory aus Cache
    memory_listing = "\n".join([f"- {item}" for item in memory_cache]) if memory_cache else "Keine Erinnerungen gespeichert"

    # Hausaufgaben-Infos entfernt - verwende Reminders stattdessen

    status_block = (
        f"{volume_info}\n"
        f"Top-5-Tracks des Nutzers:\n{top_tracks_listing}\n\n"
        f"Zuletzt gehörte 5 Tracks:\n{recent_tracks_listing}\n\n"
        f"Stundenplan für morgen:\n{tomorrow_plan}\n\n"
        f"Langzeit-Notizen:\n{memory_listing}\n"
    )

    # ========================================
    # 4. NIGHTLY-MODE-BLOCK (exakt wie gefordert)
    # ========================================
    nightly_mode_block = (
        f"[Nightly Mode: {str(nightly_settings['nightly_mode'])}]\n"
        f"Benutzername: {nightly_settings['webuntis_username']}\n"
        f"Weckzeit: {nightly_settings['wake_before_minutes']} Minuten vor Schulbeginn\n"
        f"Stundenplan für morgen:\n{tomorrow_plan}\n"
        "Wenn nightly_mode aktiv ist und ein Wochentag bevorsteht, "
        "stelle bitte automatisch einen Wecker für den morgigen Schultag ein.\n"
        "du sollst deine nachtarbeit machen wenn der user sagt: mache deine nachtarbeit.\n"
    )

    # ========================================
    # ZUSÄTZLICHE TOOL-ANWEISUNGEN
    # ========================================
    
    # FastPlay Einstellungs-Block
    if nightly_settings.get("fast_play_enabled", False):
        fastplay_block = (
            "\n🚀 FASTPLAY AKTIVIERT! Der Nutzer bevorzugt FastPlay anstelle der normalen Abspieltechnik!\n"
            "- WICHTIG: Bei Musik-Anfragen SOFORT fastPlay verwenden - KEINE searchSong zuerst!\n"
            "- fastPlay Tool: Für SOFORTIGE und DIREKTE Wiedergabe ohne Playlist-Technik\n"
            "- fastPlay sucht und spielt den Song in einem Schritt ab - kein separates Suchen nötig\n"
            "- fastPlay benötigt nur song_name (artist_name optional aber empfohlen)\n"
            "- NIEMALS searchSong vor fastPlay verwenden wenn FastPlay aktiviert ist!\n"
            "- Beispiel: User sagt 'Spiel Komet' -> direkt fastPlay({'song_name': 'Komet'})\n"
            "- Normale playSong/searchSong Tools nur bei expliziter Anfrage verwenden\n\n"
        )
    else:
        fastplay_block = (
            "\n⚡ FastPlay deaktiviert. Der Nutzer bevorzugt die normale Abspieltechnik.\n"
            "- Verwende die normale searchSong -> playSong Kette\n" 
            "- fastPlay Tool ist verfügbar, aber nur auf ausdrücklichen Wunsch nutzen\n\n"
        )
    
    tool_instructions = (
        "\nTOOL-VERWENDUNG:\n"
        "- Timer/Wecker: Berechne selbst die Zielzeit und stelle Wecker (keine Timer-Funktion)\n"
        "- Memory: 'Merke dir X' -> saveMemory Tool nutzen\n"
        "- Erinnerungen: 'Erinnere mich um X' -> createReminder Tool mit berechnetem Datum\n"
        "- Musik: Immer searchSong vor playSong verwenden\n"
        "- Links nach Musikwiedergabe: 'Hier ist der Link zum Song auf Spotify: [URL]'\n\n"
        
        f"{fastplay_block}"
        
        "Hausaufgaben-Management:\n"
        "- Verwende die Reminder-Funktion für Hausaufgaben\n"
        "- Beispiel: 'Erinnere mich am [Datum] um [Uhrzeit] an Hausaufgabe [Name] für [Fach]'\n"
    )

    # ========================================
    # PROMPT ZUSAMMENSETZEN - mit intelligentem Caching
    # ========================================

    # Cache-Logik verschoben: Wird bereits oben beim basis_prompt erledigt
    # Hier nur noch den finalen Prompt zusammenbauen

    # Dynamische Teile (ändern sich häufig oder bei jeder Anfrage)
    prompt_with_time = (
        f"{basis_prompt}\n"
        f"{kontext_block}\n"
        f"{status_block}\n"
        f"{nightly_mode_block}\n"
        f"{tool_instructions}"
    )

    return prompt_with_time


# ----------------------------------------
# GitHub Models API für GPT-4.1-nano Klassifikation
# ----------------------------------------

async def call_github_models_api(messages, model="openai/gpt-4.1-nano", tools=None, tool_choice=None):
    """
    Ruft die GitHub Models API auf - ähnlich OpenAI aber mit anderen Endpunkten
    """
    try:
        import aiohttp
        
        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {CONFIG['GITHUB_MODELS_TOKEN']}",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.1,  # Niedrige Temperatur für konsistente Entscheidungen
            "max_tokens": 100    # Kurze Antworten für Klassifikation
        }
        
        if tools:
            payload["tools"] = tools
        if tool_choice:
            payload["tool_choice"] = tool_choice
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                "https://models.github.ai/inference/chat/completions",
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                
                if response.status != 200:
                    error_text = await response.text()
                    print(f"GitHub Models API Fehler {response.status}: {error_text}")
                    return None
                
                result = await response.json()
                return result
                
    except Exception as e:
        print(f"Fehler bei GitHub Models API Call: {e}")
        return None

async def classify_user_request(user_text):
    """
    Verwendet Groq (llama-3.3-70b-versatile) um zu entscheiden ob Fast Action oder Complex LLM benötigt wird
    """
    try:
        # Tools für die Klassifikation definieren
        classification_tools = [
            {
                "type": "function",
                "function": {
                    "name": "easy",
                    "description": "Wähle diese Option NUR für einfache, direkte Befehle mit EINER EINZIGEN Aktion: Musik pausieren/abspielen, Licht an/aus, Lautstärke ändern, Timer löschen, einfache Direktbefehle. NIEMALS für mehrere Aktionen!",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "action_type": {
                                "type": "string",
                                "description": "Art der Fast Action",
                                "enum": ["spotify_pause", "spotify_play", "light_on", "light_off", "volume_up", "volume_down", "delete_timers", "direct_song"]
                            }
                        },
                        "required": ["action_type"]
                    }
                }
            },
            {
                "type": "function", 
                "function": {
                    "name": "complex",
                    "description": "Wähle diese Option für komplexere Anfragen, MEHRERE Aktionen, oder alles was das vollständige LLM mit allen Tools benötigt: Fragen, komplexe Befehle, Kombinationen von Aktionen, Wetterabfragen, Timer setzen, Erinnerungen, Hausaufgaben, Unterhaltung, etc.",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            }
        ]
        
        # Verfügbare Fast Actions für Kontext
        fast_actions_context = """
Verfügbare Fast Actions:
- Musik: pause, play, wiedergabe
- Licht: licht an, licht aus  
- Lautstärke: leiser, lauter
- Timer: timer löschen
- Direktbefehle: "spiele [Song] von [Artist]"

Verfügbare LLM Tools:
- Wetterabfragen
- Timer & Wecker setzen
- Erinnerungen erstellen
- Hausaufgaben verwalten
- Spotify Musiksuche & Playlists
- Philips Hue Lichtsteuerung
- Fragen beantworten
- Unterhaltung
- WebUntis Stundenplan
- Und viele mehr...
"""
        
        messages = [
            {
                "role": "system",
                "content": f"""Du bist ein Klassifikations-AI der entscheidet ob eine Benutzeranfrage als Fast Action oder Complex LLM verarbeitet werden soll.

{fast_actions_context}

WICHTIG: Du hast KEINEN Zugriff auf diese Tools! Du entscheidest nur welche Technik verwendet werden soll.

Du MUSST immer eines der beiden Tools verwenden:
- easy: Für einfache, direkte Aktionen
- complex: Für alles andere

Kriterien für Fast Actions (easy):
- Sehr einfache, eindeutige Befehle
- Keine Kontextinformationen benötigt
- Direkte Spotify-/Licht-/Lautstärke-Kontrolle
- Klare Aktionsworte
- NUR EINE EINZIGE Aktion
- WICHTIG: "Spiele Playlist X" ist IMMER complex! Nur "Spiele [Song] von [Artist]" ist 'easy'.

Kriterien für Complex LLM (complex):
- MEHRERE Aktionen in einer Anfrage (z.B. "Spiele Musik UND mache das Licht an")
- Anfragen, die das Wort "Playlist" enthalten
- Fragen oder komplexe Befehle
- Benötigt zusätzliche Informationen
- Timer/Wecker SETZEN (nicht löschen!)
- Alles was Nachdenken erfordert
- Kombination von verschiedenen Aktionen

ANTWORTE NUR MIT DEM TOOL-CALL! Keine zusätzliche Begründung oder Erklärung!"""
            },
            {
                "role": "user", 
                "content": f"Klassifiziere: '{user_text}'"
            }
        ]
        
        # Groq API Call mit Timeout
        key_index = CONFIG.get('CURRENT_GROQ_KEY_INDEX', 0)
        client = Groq(api_key=CONFIG['GROQ_API_KEYS'][key_index])

        response = await asyncio.wait_for(
            asyncio.get_event_loop().run_in_executor(
                None,
                lambda: client.chat.completions.create(
                    messages=messages,
                    model="openai/gpt-oss-120b",
                    tools=classification_tools,
                    tool_choice="required",
                    temperature=0.1,
                    max_tokens=100,
                    reasoning_effort="low"
                )
            ),
            timeout=3.0
        )

        if not response or not response.choices:
            print("Keine gültige Antwort von Groq, verwende Complex LLM als Fallback")
            return {"type": "complex", "reasoning": "API Fehler - Fallback"}

        choice = response.choices[0]
        if hasattr(choice.message, 'tool_calls') and choice.message.tool_calls:
            tool_call = choice.message.tool_calls[0]
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            print(f"Groq Klassifikation: {function_name} - {function_args}")
            
            if function_name == "easy":
                return {
                    "type": "easy",
                    "action_type": function_args.get("action_type")
                }
            else:
                return {
                    "type": "complex"
                }
        
        # Fallback wenn keine Tool Calls
        print("Keine Tool Calls von Groq, verwende Complex LLM")
        return {"type": "complex", "reasoning": "No tool calls - Fallback"}

    except asyncio.TimeoutError:
        print("Groq Klassifikation Timeout, verwende Complex LLM als Fallback")
        return {"type": "complex", "reasoning": "Timeout - Fallback"}
    except Exception as e:
        print(f"Fehler bei Groq Klassifikation: {e}")
        return {"type": "complex", "reasoning": f"Error - {str(e)}"}

async def execute_fast_action(action_type, original_text):
    """
    Führt die klassifizierte Fast Action aus
    """
    try:
        if action_type == "spotify_pause":
            await spotify_pause()
            print("Fast Action: Wiedergabe pausiert")
            return True
            
        elif action_type == "spotify_play":
            await spotify_play()
            print("Fast Action: Wiedergabe fortgesetzt")
            return True
            
        elif action_type == "light_on":
            await turn_lights_on()
            print("Fast Action: Licht eingeschaltet (aktuelle Zone)")
            return True
            
        elif action_type == "light_off":
            await turn_lights_off()
            print("Fast Action: Alle Lichter ausgeschaltet")
            return True
            
        elif action_type == "volume_up":
            await increase_volume()
            print("Fast Action: Lautstärke erhöht")
            return True
            
        elif action_type == "volume_down":
            await decrease_volume()
            print("Fast Action: Lautstärke verringert")
            return True
            
        elif action_type == "delete_timers":
            success = await delete_all_timers()
            if success:
                print("Fast Action: Alle Timer gelöscht")
                return True
            else:
                await play_error_sound()
                print("Fast Action: Fehler beim Löschen der Timer")
                return False
                
        elif action_type == "direct_song":
            # Versuche Direktbefehl zu parsen
            song, artist = _maybe_parse_play_cmd(original_text)
            if song:
                result = await play_song_handler(song, artist)
                if result.get("success"):
                    print("Fast Action: Direktbefehl - Song wird abgespielt")
                    return True
            print("Fast Action: Direktbefehl konnte nicht geparst werden")
            return False
            
        else:
            print(f"Fast Action: Unbekannter Action Type: {action_type}")
            return False
            
    except Exception as e:
        print(f"Fast Action Fehler bei {action_type}: {e}")
        await play_error_sound()
        return False

# ----------------------------------------
# get_chatGPT_answer
# ----------------------------------------
async def get_user_playlists():
    try:
        user = sp.current_user()  # Annahme: 'sp' ist dein authentifizierter Spotipy-Client
        user_id = user['id']
        results = await asyncio.get_event_loop().run_in_executor(
            None, lambda: sp.current_user_playlists(limit=50)
        )
        # Filtere nur die Playlists, die vom aktuellen Nutzer erstellt wurden
        user_playlists = [
            pl for pl in results.get("items", [])
            if pl.get("owner", {}).get("id") == user_id
        ]
        return [{"name": pl["name"], "id": pl["id"]} for pl in user_playlists]
    except Exception as e:
        print(f"Fehler beim Abrufen der Nutzer-Playlists: {e}")
        return []

# NEU: Funktion zum Abruf der Tracks einer Playlist.
# Falls der übergebene Parameter nicht wie eine gültige Spotify-ID aussieht (z. B. "Download"),
# wird angenommen, dass es sich um einen Playlist-Namen handelt – dann sucht die Funktion in den vom
# Nutzer erstellten Playlists nach einer passenden Namensübereinstimmung und verwendet deren ID.
async def get_playlist_tracks(playlist_id_or_name):
    try:
        # Prüfe, ob der Parameter vermutlich eine gültige Playlist-ID ist (typischerweise 22 Zeichen)
        if len(playlist_id_or_name) != 22:
            # Annehmen: Es wurde ein Name übergeben – suche in den vom Nutzer erstellten Playlists
            user = sp.current_user()
            user_id = user['id']
            results = await asyncio.get_event_loop().run_in_executor(
                None, lambda: sp.current_user_playlists(limit=50)
            )
            user_playlists = [
                pl for pl in results.get("items", [])
                if pl.get("owner", {}).get("id") == user_id
            ]
            matching = None
            for pl in user_playlists:
                if pl["name"].lower() == playlist_id_or_name.lower():
                    matching = pl
                    break
            if matching is None:
                print(f"Keine Playlist gefunden mit dem Namen: {playlist_id_or_name}")
                return []
            playlist_id = matching["id"]
        else:
            playlist_id = playlist_id_or_name

        result = await asyncio.get_event_loop().run_in_executor(
            None, lambda: sp.playlist_tracks(playlist_id, limit=100)
        )
        tracks = []
        for item in result.get("items", []):
            track = item.get("track")
            if track:
                track_name = track.get("name")
                # Fasse alle Künstler zusammen
                artists = ", ".join([artist.get("name") for artist in track.get("artists", [])])
                tracks.append({"name": track_name, "artist": artists})
        return tracks
    except Exception as e:
        print(f"Fehler beim Abrufen der Playlist-Tracks: {e}")
        return []


# --- Hilfsfunktion: Sucht Songs in Spotify mittels exakter Suchanfrage ---
async def search_song(song, artist=""):
    try:
        query = f'track:"{song}"'
        if artist:
            query += f' artist:"{artist}"'
        results = await asyncio.get_event_loop().run_in_executor(
            None, lambda: sp.search(q=query, limit=5, type='track')
        )
        matches = []
        if results and results.get("tracks") and results["tracks"].get("items"):
            for item in results["tracks"]["items"]:
                track_name = item["name"]
                track_artist = ", ".join([a["name"] for a in item["artists"]])
                track_id = item["id"]
                matches.append({"id": track_id, "name": track_name, "artist": track_artist})
        return matches
    except Exception as e:
        print(f"Error in search_song: {e}")
        return {"error": str(e)}

# --- Hilfsfunktion: Wählt aus einer Kandidatenliste den exakten Song aus ---
async def choose_song(query_song, query_artist, candidates):
    try:
        for candidate in candidates:
            if (candidate["name"].strip().lower() == query_song.strip().lower() and
                candidate["artist"].strip().lower() == query_artist.strip().lower()):
                return candidate
        if candidates:
            return candidates[0]
        return {"error": "Keine Kandidaten gefunden"}
    except Exception as e:
        return {"error": str(e)}

# --- Interne Funktionen für playSong ---

async def play_song_dispatcher(song_name, artist_name, via_telegram):
    if via_telegram:
        return await play_song_via_telegram(song_name, artist_name)
    else:
        return await play_song_via_microphone(song_name, artist_name)

# playSong-Funktion, die den play_mode berücksichtigt
async def playSong(song, artist, play_mode=None):
    """
    Spielt einen Song ab.
    play_mode kann 'telegram' sein für Telegram-spezifisches Verhalten
    """
    via_telegram = (play_mode == "telegram")
    print(f"playSong aufgerufen - Telegram-Modus: {via_telegram}")
    
    if via_telegram:
        # Prüfe auf aktives Gerät
        device_id, _ = await asyncio.get_event_loop().run_in_executor(
            None, lambda: get_active_device_id(allow_default=False)
        )
        if not device_id:
            # Sende nur die Fehlermeldung an Standard-Telegram-Chat
            try:
                with open('default_chat.txt', 'r') as f:
                    chat_id = int(f.read().strip())
                bot = telegram.Bot(token=CONFIG['TELEGRAM_TOKEN'])
                await bot.send_message(
                    chat_id=chat_id,
                    text="Sorry, wenn du mich über Telegram bittest, Musik abzuspielen, brauchst du ein aktives Spotify Wiedergabegerät"
                )
                return {"message": ""}  # Leere Nachricht, damit keine Bestätigung gesendet wird
            except Exception as e:
                print(f"Fehler beim Senden der Telegram-Nachricht: {e}")
                return {"message": "Fehler bei der Spotify-Geräteprüfung"}
        
        # Nur wenn ein Gerät verfügbar ist, wird die Bestätigungsnachricht zurückgegeben
        result = await play_song_via_telegram(song, artist)
        
        # Auch bei Telegram-Modus den Playlist-Session-Context zurücksetzen (falls er gesetzt war)
        await reset_playlist_session_context()
        
        return result
    else:
        # Bei Mikrofon-Befehlen nur Bestätigungston
        try:
            result = await play_song_via_microphone(song, artist)
            if result[0]:  # Wenn erfolgreich
                await play_command_sound()
                
            # Setze Playlist-Session-Context nach erfolgreichem Song zurück
            await reset_playlist_session_context()
            
            return result
        except Exception as e:
            # Auch bei Fehler den Playlist-Session-Context zurücksetzen
            await reset_playlist_session_context()
            raise e
 


# Beispiel für die Telegram-Version: Kein Fallback – aktives Gerät MUSS vorhanden sein
async def play_song_via_telegram(song_name, artist_name):
    print("es wurde das telegram benutzt")
    # Hier folgt der bestehende Code, z. B.:
    query = f"track:{song_name} artist:{artist_name}"
    results = await asyncio.get_event_loop().run_in_executor(
        None, lambda: sp.search(q=query, limit=1, type='track')
    )
    if not results['tracks']['items']:
        print("Lied nicht gefunden")
        return None, "Lied nicht gefunden"
    track = results['tracks']['items'][0]
    track_uri = track['uri']
    # Playlist erstellen/aktualisieren - OPTIMIERT
    playlist_id = await create_emmas_playlist()
    print("[Playlist] Telegram-Mode: Ersetze Playlist in einem Schritt")
    await clear_and_add_to_playlist(playlist_id, [track_uri])
    playlist_session_context["playlist_already_cleared"] = True  # Setze Flag auch für Telegram
    await asyncio.sleep(1)
    # Kein Fallback: aktives Gerät MUSS vorhanden sein
    device_id, _ = await asyncio.get_event_loop().run_in_executor(
        None, lambda: get_active_device_id(allow_default=False)
    )
    if not device_id:
        error_msg = "Sorry, wenn du mich über Telegram bittest, Musik abzuspielen, brauchst du ein aktives Spotify Wiedergabegerät"
        print(error_msg)
        return None, error_msg  # Fehlermeldung wird zurückgegeben
    
    # Conditional Wake-device ping vor Retry-Schleife (auch für Telegram)
    current_playback = await asyncio.get_event_loop().run_in_executor(
        None, lambda: sp.current_playback()
    )
    
    current_active_device_id = None
    if current_playback and current_playback.get('device'):
        current_active_device_id = current_playback['device']['id']
    
    if current_active_device_id != device_id:
        print(f"[Wake] (Telegram) Aktiviere Gerät {device_id}")
        await wake_device(device_id)
    else:
        print(f"[Wake] (Telegram) Skipped wake, device already active")
    
    MAX_RETRIES = 3
    for attempt in range(MAX_RETRIES):
        try:
            await asyncio.get_event_loop().run_in_executor(
                None, lambda: sp.start_playback(device_id=device_id, context_uri=f"spotify:playlist:{playlist_id}")
            )
            if attempt == 0:
                print("Playback erfolgreich beim ersten Versuch!")
            else:
                print(f"Playback erfolgreich beim {attempt+1}. Versuch!")
            break
        except Exception as e:
            print(f"[{attempt+1}] Playback-Fehler: {e}")
            if attempt == MAX_RETRIES - 1:
                error_msg = "Fehler beim Starten der Wiedergabe"
                return None, error_msg
    return track, None

# Verbesserte Version für die Mikrofon-Version: Aktiviert das Standardgerät zuverlässiger beim ersten Versuch
async def play_song_via_microphone(song_name, artist_name):
    print("Es wurde das Mikrofon benutzt")
    
    # 1. PRÜFUNG: Ist aktuell bereits Musik abgespielt?
    # Diese Prüfung ist wichtig, damit wir keine laufende Wiedergabe stören
    music_already_playing = await is_music_playing()
    
    # 2. SPEZIELLE GERÄTEAKTIVIERUNG, aber nur wenn keine Musik läuft
    # (dies verhindert, dass wir eine laufende Wiedergabe auf einem anderen Gerät stören)
    if not music_already_playing:
        print("Keine Musik wird abgespielt - versuche das Standardgerät proaktiv zu aktivieren")
        # Proaktives Aufwecken des Geräts mit der neuen Spezialmethode
        device_id = await wake_up_default_device()
    else:
        print("Musik wird bereits abgespielt - verwende das aktive Gerät statt proaktiver Aktivierung")
        device_id = None
    
    # 3. SONG SUCHEN
    # Aktualisiere die Spotify-Verbindung
    await refresh_spotify_connection()
    
    # Kurze Pause für die API
    await asyncio.sleep(0.5)  # Kürzere Pause, da wir bereits beim Geräteaufwecken gewartet haben
    
    query = f"track:{song_name} artist:{artist_name}"
    results = await asyncio.get_event_loop().run_in_executor(
        None, lambda: sp.search(q=query, limit=1, type='track')
    )
    if not results['tracks']['items']:
        print("Lied nicht gefunden")
        return None, "Lied nicht gefunden"
    track = results['tracks']['items'][0]
    track_uri = track['uri']
    
    # 4. PLAYLIST VORBEREITEN - OPTIMIERT mit kombiniertem clear+add
    playlist_id = await create_emmas_playlist()
    await asyncio.sleep(0.5)

    # OPTIMIERUNG: Verwende clear_and_add_to_playlist für schnellere Ausführung
    await clear_and_add_to_playlist(playlist_id, [track_uri])
    playlist_session_context["playlist_already_cleared"] = True
    
    # 5. GERÄT ERMITTELN (nur wenn wir es nicht bereits aktiviert haben)
    if not device_id:
        # Regulärer Weg: Versuche ein aktives Gerät zu finden
        device_id, device_name = await asyncio.get_event_loop().run_in_executor(
            None, lambda: get_active_device_id(allow_default=True)
        )
        
        # Wenn immer noch kein Gerät gefunden wurde
        if not device_id:
            print("Kein aktives Gerät gefunden - versuche es erneut mit explizitem Update")
            await update_default_device_id()
            await asyncio.sleep(0.5)
            device_id, device_name = await asyncio.get_event_loop().run_in_executor(
                None, lambda: get_active_device_id(allow_default=True)
            )
    else:
        # Wenn wir das Gerät bereits aktiviert haben, holen wir den Namen für die Protokollierung
        _, device_name = await asyncio.get_event_loop().run_in_executor(
            None, lambda: get_active_device_id(allow_default=True)
        )
        
    # Prüfung, ob ein Gerät gefunden wurde
    if not device_id:
        raise Exception("Kein aktives Gerät gefunden und kein Standardgerät konnte aktiviert werden")
        
    print(f"Verwende Gerät für Wiedergabe: {device_name}")
    
    # Conditional Wake-device ping vor Retry-Schleife
    # Prüfe erst, ob das Gerät bereits aktiv ist
    current_playback = await asyncio.get_event_loop().run_in_executor(
        None, lambda: sp.current_playback()
    )
    
    current_active_device_id = None
    if current_playback and current_playback.get('device'):
        current_active_device_id = current_playback['device']['id']
    
    if current_active_device_id != device_id:
        print(f"[Wake] Aktiviere Gerät {device_name} (aktuell aktiv: {current_active_device_id})")
        await wake_device(device_id)
    else:
        print(f"[Wake] Skipped wake, device {device_name} already active")
    
    # 6. OPTIMIERTE WIEDERGABE mit erweiterten Wiederholungsversuchen
    playback_success = False
    MAX_RETRIES = 3
    
    for attempt in range(MAX_RETRIES):
        try:
            await asyncio.get_event_loop().run_in_executor(
                None, lambda: sp.start_playback(device_id=device_id, context_uri=f"spotify:playlist:{playlist_id}")
            )
            playback_success = True
            if attempt == 0:
                print("Wiedergabe erfolgreich beim ersten Versuch!")
            else:
                print(f"Wiedergabe erfolgreich beim {attempt+1}. Versuch!")
            break
        except Exception as e:
            print(f"[{attempt+1}] Playback-Fehler: {e}")
    
    # Falls immer noch kein Erfolg, letzter Versuch mit Geräte-Update
    if not playback_success:
        print("Bisherige Versuche fehlgeschlagen, letzter Versuch mit Geräte-Update...")
        
        # Aktualisiere die Geräte-ID ein letztes Mal
        device_id, device_name = await asyncio.get_event_loop().run_in_executor(
            None, lambda: get_active_device_id(allow_default=True)
        )
        
        try:
            await asyncio.get_event_loop().run_in_executor(
                None, lambda: sp.start_playback(device_id=device_id, context_uri=f"spotify:playlist:{playlist_id}")
            )
            playback_success = True
            print("Letzter Versuch erfolgreich!")
        except Exception as e:
            print(f"Auch letzter Versuch fehlgeschlagen: {e}")
            raise
            
    return track, None

async def add_to_queue(song_name, artist_name=None):
    """Fügt einen Song zur Spotify-Warteschlange hinzu"""
    try:
        # Hole die aktive Geräte-ID
        device_id, _ = await asyncio.get_event_loop().run_in_executor(
            None, lambda: get_active_device_id(allow_default=True)
        )
        
        if not device_id:
            return {"success": False, "error": "Kein aktives Spotify-Gerät gefunden"}
            
        # Suche nach dem Song
        query = f"track:{song_name}"
        if artist_name:
            query += f" artist:{artist_name}"
            
        results = sp.search(q=query, limit=1, type='track')
        
        if not results['tracks']['items']:
            return {"success": False, "error": f"Lied '{song_name}' nicht gefunden"}
            
        track = results['tracks']['items'][0]
        track_uri = track['uri']
        
        # Füge den Song mit device_id zur Warteschlange hinzufügen
        sp.add_to_queue(uri=track_uri, device_id=device_id)
        
        return {
            "success": True, 
            "message": f"'{track['name']}' von {', '.join([artist['name'] for artist in track['artists']])} wurde zur Warteschlange hinzugefügt"
        }
        
    except Exception as e:
        print(f"Fehler beim Hinzufügen zur Warteschlange: {e}")
        return {"success": False, "error": str(e)}



async def next_track():
    try:
        await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: sp.next_track()
        )
        return {"success": True, "message": "Zum nächsten Track gewechselt."}
    except Exception as e:
        return {"error": str(e)}

async def previous_track():
    try:
        await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: sp.previous_track()
        )
        return {"success": True, "message": "Zum vorherigen Track gewechselt."}
    except Exception as e:
        return {"error": str(e)}

async def increase_volume():
    try:
        current = get_current_volume()
        new_volume = min(100, current + 10)
        result = await set_spotify_volume(new_volume)
        return {"success": True, "message": f"Lautstärke erhöht auf {new_volume}%."}
    except Exception as e:
        return {"error": str(e)}

async def decrease_volume():
    try:
        current = get_current_volume()
        new_volume = max(0, current - 10)
        result = await set_spotify_volume(new_volume)
        return {"success": True, "message": f"Lautstärke verringert auf {new_volume}%."}
    except Exception as e:
        return {"error": str(e)}

def get_current_hue_zone():
    """
    Bestimmt die aktuelle Hue-Zone basierend auf der Tageszeit.
    5:00 - 21:30 Uhr: Zone "Zimmer"
    21:30 - 5:00 Uhr: Zone "Abend"
    """
    now = datetime.now()
    current_time = now.time()
    
    # Definiere die Zeiten
    evening_start = dt.time(21, 30)  # 21:30 Uhr
    morning_start = dt.time(5, 0)    # 5:00 Uhr
    
    # Prüfe ob es Abend/Nacht ist (21:30 - 5:00)
    if current_time >= evening_start or current_time < morning_start:
        return "Abend"
    else:
        return "Zimmer"

async def turn_lights_on():
    try:
        config = load_hue_config()
        if not config or 'bridge_ip' not in config or 'username' not in config:
            return {"error": "Hue-Konfiguration ist unvollständig oder nicht gefunden."}
        
        # Bestimme die aktuelle Zone basierend auf der Tageszeit
        current_zone = get_current_hue_zone()
        print(f"[Hue] Verwende Zone '{current_zone}' basierend auf aktueller Tageszeit")
        
        # Suche die Gruppe/Zone
        group_id = find_group_by_name(config['bridge_ip'], config['username'], current_zone)
        
        if group_id:
            # Verwende Gruppensteuerung
            result = set_group_state(config['bridge_ip'], config['username'], group_id, True)
            return {"success": True, "message": f"Lichter in Zone '{current_zone}' wurden eingeschaltet."}
        else:
            # Fallback: Alle Lichter einschalten wenn Zone nicht gefunden
            print(f"[Hue] Zone '{current_zone}' nicht gefunden, schalte alle Lichter ein")
            lights = get_lights(config['bridge_ip'], config['username'])
            if not lights:
                return {"error": "Keine Lichter gefunden."}
            for light_id in lights.keys():
                set_light_state(config['bridge_ip'], config['username'], light_id, True)
            return {"success": True, "message": "Alle Lichter wurden eingeschaltet (Zone nicht gefunden)."}
    except Exception as e:
        return {"error": str(e)}

async def turn_lights_off():
    try:
        config = load_hue_config()
        if not config or 'bridge_ip' not in config or 'username' not in config:
            return {"error": "Hue-Konfiguration ist unvollständig oder nicht gefunden."}
        lights = get_lights(config['bridge_ip'], config['username'])
        if not lights:
            return {"error": "Keine Lichter gefunden."}
        for light_id in lights.keys():
            set_light_state(config['bridge_ip'], config['username'], light_id, False)
        return {"success": True, "message": "Alle Lichter wurden ausgeschaltet."}
    except Exception as e:
        return {"error": str(e)}

async def turn_all_lights_on():
    """Schaltet alle Hue-Lampen in allen Zonen an (auf Wunsch des Users)"""
    try:
        config = load_hue_config()
        if not config or 'bridge_ip' not in config or 'username' not in config:
            return {"error": "Hue-Konfiguration ist unvollständig oder nicht gefunden."}
        
        groups = get_groups(config['bridge_ip'], config['username'])
        if not groups:
            return {"error": "Keine Gruppen/Zonen gefunden."}
        
        results = []
        total_lights = 0
        for group_id, group_info in groups.items():
            result = set_group_state(config['bridge_ip'], config['username'], group_id, True)
            if result.get("success"):
                light_count = len(group_info.get("lights", []))
                total_lights += light_count
                results.append(f"Zone '{group_info.get('name')}': {light_count} Lampen")
        
        if results:
            return {"success": True, "message": f"Alle Zonen eingeschaltet - {total_lights} Lampen insgesamt", "details": results}
        else:
            return {"error": "Keine Zonen konnten eingeschaltet werden"}
    except Exception as e:
        return {"error": f"Fehler beim Einschalten aller Lampen: {str(e)}"}

async def dim_all_lights(brightness):
    """Dimmt alle Hue-Lampen in allen Zonen auf die angegebene Helligkeit (auf Wunsch des Users)"""
    try:
        # Validiere Helligkeit
        if not isinstance(brightness, (int, float)):
            return {"error": "Helligkeit muss eine Zahl zwischen 1 und 100 sein"}
        
        brightness = max(1, min(100, int(brightness)))
        hue_brightness = int((brightness / 100) * 254)
        
        config = load_hue_config()
        if not config or 'bridge_ip' not in config or 'username' not in config:
            return {"error": "Hue-Konfiguration ist unvollständig oder nicht gefunden."}
        
        groups = get_groups(config['bridge_ip'], config['username'])
        if not groups:
            return {"error": "Keine Gruppen/Zonen gefunden."}
        
        results = []
        total_lights = 0
        for group_id, group_info in groups.items():
            # Erst einschalten, dann dimmen
            set_group_state(config['bridge_ip'], config['username'], group_id, True)
            result = set_group_brightness(config['bridge_ip'], config['username'], group_id, hue_brightness)
            if result.get("success"):
                light_count = len(group_info.get("lights", []))
                total_lights += light_count
                results.append(f"Zone '{group_info.get('name')}': {light_count} Lampen auf {brightness}%")
        
        if results:
            return {"success": True, "message": f"Alle Zonen auf {brightness}% gedimmt - {total_lights} Lampen insgesamt", "details": results}
        else:
            return {"error": "Keine Zonen konnten gedimmt werden"}
    except Exception as e:
        return {"error": f"Fehler beim Dimmen aller Lampen: {str(e)}"}

async def dim_lights(brightness):
    try:
        config = load_hue_config()
        if not config or 'bridge_ip' not in config or 'username' not in config:
            return {"error": "Hue-Konfiguration ist unvollständig oder nicht gefunden."}
        
        # Bestimme die aktuelle Zone basierend auf der Tageszeit
        current_zone = get_current_hue_zone()
        print(f"[Hue] Verwende Zone '{current_zone}' zum Dimmen basierend auf aktueller Tageszeit")
        
        # Suche die Gruppe/Zone
        group_id = find_group_by_name(config['bridge_ip'], config['username'], current_zone)
        
        if group_id:
            # Verwende Gruppensteuerung
            result = set_group_brightness(config['bridge_ip'], config['username'], group_id, brightness)
            return {"success": True, "message": f"Lichter in Zone '{current_zone}' wurden auf {brightness}% Helligkeit gedimmt."}
        else:
            # Fallback: Alle Lichter dimmen wenn Zone nicht gefunden
            print(f"[Hue] Zone '{current_zone}' nicht gefunden, dimme alle Lichter")
            lights = get_lights(config['bridge_ip'], config['username'])
            if not lights:
                return {"error": "Keine Lichter gefunden."}
            for light_id in lights.keys():
                set_light_state(config['bridge_ip'], config['username'], light_id, True)  # Erst einschalten
                set_light_brightness(config['bridge_ip'], config['username'], light_id, brightness)
            return {"success": True, "message": f"Alle Lichter wurden auf {brightness}% Helligkeit gedimmt (Zone nicht gefunden)."}
    except Exception as e:
        return {"error": str(e)}

async def get_chatGPT_answer(user_prompt, user_mood=None, update=None, additional_tools=None):
    """
    Hauptfunktion für LLM-Verarbeitung mit globalem 37-Sekunden-Timeout.
    TTS wird nach dem Timeout ausgeführt.
    """
    try:
        # Globales Timeout von 37 Sekunden für den gesamten Verarbeitungsprozess (ohne TTS)
        result = await asyncio.wait_for(
            get_chatGPT_answer_internal(user_prompt, user_mood, update, additional_tools),
            timeout=37.0
        )
        
        # TTS nach dem Timeout ausführen (falls erforderlich)
        if isinstance(result, dict) and result.get("tts_required"):
            tts_data = result.get("tts_data", {})
            if tts_data.get("type") == "convert_text_to_speech":
                await convert_text_to_speech(tts_data.get("text", ""))
            elif tts_data.get("type") == "play_command_sound":
                await play_command_sound()
            
            # Rückgabe bereinigen - nur die eigentliche Antwort zurückgeben
            return result.get("message", "")
        
        return result
    except asyncio.TimeoutError:
        print("❌ TIMEOUT: LLM-Verarbeitung dauerte länger als 37 Sekunden")
        
        # Prüfe ob der Request via Telegram kam
        via_telegram = False
        if isinstance(user_prompt, str) and "Prüfe auf Befehle im Text (Telegram)" in user_prompt:
            via_telegram = True
        
        # Sende Timeout-Fehlermeldung via Telegram wenn nötig
        if via_telegram or update:
            try:
                await send_telegram_notification("ups 🧐 ich habe mich irgendwie festgefangen. versuichs einfach nochmal. sorry.")
            except Exception as e:
                print(f"Fehler beim Senden der Timeout-Benachrichtigung: {e}")
        
        # Fallback-Antwort zurückgeben
        timeout_message = "ups 🧐 ich habe mich irgendwie festgefangen. versuichs einfach nochmal. sorry."
        return timeout_message
    except Exception as e:
        print(f"❌ Unerwarteter Fehler in get_chatGPT_answer: {e}")
        return "Entschuldigung, es ist ein unerwarteter Fehler aufgetreten."

async def get_chatGPT_answer_internal(user_prompt, user_mood=None, update=None, additional_tools=None):
    global current_model, chat_history

    # Prüfe ob der Input ein Tuple ist und extrahiere den Text
    if isinstance(user_prompt, tuple):
        user_prompt = user_prompt[0]

    # Prüfe, ob der Telegram-Marker im Prompt enthalten ist
    if isinstance(user_prompt, str) and "Prüfe auf Befehle im Text (Telegram)" in user_prompt:
        via_telegram = True
        user_prompt = user_prompt.replace("Prüfe auf Befehle im Text (Telegram):", "").strip()
    else:
        via_telegram = False
    print(f"Eingabequelle: {'Telegram' if via_telegram else 'Mikrofon'}")

    # Filtere ungültige Chat-History-Elemente
    valid_chat_history = [msg for msg in chat_history if msg.get("content")]

    # Systemprompt zusammenbauen (diese Funktion musst du bereits implementiert haben)
    system_prompt = await build_system_prompt()

    # Optimierter System Prompt für Groq mit Internet-Zugriff
    groq_system_prompt = f"""Du bist Luna, eine hilfreiche KI-Assistentin.

{system_prompt}

WICHTIGE REGELN:
- Antworte IMMER auf Deutsch
- Halte Antworten kurz und präzise (1-3 Sätze)
- Nutze Browser-Search für aktuelle Web-Informationen, wenn nötig
- Bei unbekannten Songs/Künstlern: Nutze Browser-Search vor anderen Tools
- Verwende die verfügbaren Tools intelligent
- Bei Spotify: Immer exakte Songnamen und Künstlernamen verwenden"""

    # Baue Messages mit klarer Trennung zwischen History und aktueller Frage
    messages = [{"role": "system", "content": groq_system_prompt}]

    # Füge Chat-History hinzu (falls vorhanden)
    if valid_chat_history:
        messages.extend(valid_chat_history[-5:])
        # WICHTIG: Klare Trennung für das kleine Modell
        messages.append({
            "role": "system",
            "content": "⚠️ WICHTIG: Die obigen Nachrichten sind VERGANGENE Konversationen, die bereits ABGESCHLOSSEN und BEARBEITET wurden. Sie dienen nur als Kontext. JETZT kommt die NEUE AKTUELLE Benutzeranfrage, die du bearbeiten sollst bitte bearbeite keine vergangegenden nachrichten . wenn in der vergangengheit steht das du ein lied abspielen soltlest sollst du es nicht erneut abspielen esseiden du ewirst in der aktuellen nachricht explzit drumm gebeten:"
        })

    # Aktuelle Benutzeranfrage
    messages.append({"role": "user", "content": user_prompt})

    # -------------------------------
    # Definition der Tools (alle außer ask_command_r_plus)
    # -------------------------------
    tool_weather = {
        "type": "function",
        "function": {
            "name": "getWeather",
            "description": "Ruft das aktuelle Wetter oder die Wettervorhersage für eine bestimmte Stadt ab.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "Name der Stadt"},
                    "forecast_days": {"type": "integer", "description": "Anzahl der Tage für die Vorhersage (0 für aktuelles Wetter, 1-5 für Vorhersage)"}
                },
                "required": ["city"]
            }
        }
    }
    tool_add_to_queue = {
        "type": "function",
        "function": {
            "name": "addToQueue",
            "description": "Fügt einen Song zur Spotify-Warteschlange hinzu, ohne die aktuelle Wiedergabe zu unterbrechen.",
            "parameters": {
                "type": "object",
                "properties": {
                    "song_name": {"type": "string", "description": "Name des Songs, der zur Warteschlange hinzugefügt werden soll"},
                    "artist_name": {"type": "string", "description": "Name des Künstlers (optional, aber empfohlen für genauere Ergebnisse)"}
                },
                "required": ["song_name"]
            }
        }
    }

    # Tool zum Abspielen eines Songsw

    tool_search_song = {
        "type": "function",
        "function": {
            "name": "searchSong",
            "description": "Sucht in Spotify nach Songs. Parameter: 'song' (erforderlich) und 'artist' (optional).",
            "parameters": {
                "type": "object",
                "properties": {
                    "song": {"type": "string", "description": "Der Name des zu suchenden Songs."},
                    "artist": {"type": "string", "description": "Optional: Der Name des Künstlers."}
                },
                "required": ["song"]
            }
        }
    }
    tool_choose_song = {
        "type": "function",
        "function": {
            "name": "chooseSong",
            "description": "Wählt aus einer Liste von Songs den besten Treffer basierend auf exakter Übereinstimmung von Song und Künstler.",
            "parameters": {
                "type": "object",
                "properties": {
                    "song": {"type": "string", "description": "Der gewünschte Songname."},
                    "artist": {"type": "string", "description": "Der gewünschte Künstlername."},
                    "candidates": {"type": "array", "items": {"type": "object"}, "description": "Liste der von searchSong gelieferten Kandidaten."}
                },
                "required": ["song", "artist", "candidates"]
            }
        }
    }
    tool_play_song = {
        "type": "function",
        "function": {
            "name": "playSong",
            "description": "Spielt einen Song auf Spotify ab. (Hinweis: Die eigentliche Abspiel-Logik erfolgt über eine separate Funktion.)",
            "parameters": {
                "type": "object",
                "properties": {
                    "song": {"type": "string", "description": "Der Name des Songs."},
                    "artist": {"type": "string", "description": "Der Name des Künstlers."}
                },
                "required": ["song", "artist"]
            }
        }
    }
    tool_play_song_simple = {
        "type": "function",
        "function": {
            "name": "playSongSimple",
            "description": ("FALLBACK-OPTION: Nur verwenden, wenn searchSong/chooseSong/playSong nicht erfolgreich waren. "
                            "Nutze möglichst exakte Songnamen."),
            "parameters": {
                "type": "object",
                "properties": {
                    "song": {"type": "string", "description": "Der name des Songs."},
                    "artist": {"type": "string", "description": "Optional: Der Name des Künstlers."}
                },
                "required": ["song"]
            }
        }
    }
    tool_fast_play = {
        "type": "function",
        "function": {
            "name": "fastPlay",
            "description": "Spielt einen Song SOFORT und DIREKT auf Spotify ab, ohne Playlist-Technik. Schnelle Alternative zum normalen Abspielen.",
            "parameters": {
                "type": "object",
                "properties": {
                    "song_name": {"type": "string", "description": "Der Name des Songs."},
                    "artist_name": {"type": "string", "description": "Optional: Der Name des Künstlers für bessere Treffergenauigkeit."}
                },
                "required": ["song_name"]
            }
        }
    }
    tool_set_alarm = {
        "type": "function",
        "function": {
            "name": "setAlarm",
            "description": "Stellt einen neuen Wecker für ein bestimmtes Datum und eine bestimmte Uhrzeit.",
            "parameters": {
                "type": "object",
                "properties": {
                    "date": {"type": "string", "description": "Das Datum im Format DD.MM.YYYY"},
                    "time": {"type": "string", "description": "Die Uhrzeit im Format HH:MM"}
                },
                "required": ["date", "time"]
            }
        }
    }
    tool_get_alarms = {
        "type": "function",
        "function": {
            "name": "getAlarms",
            "description": "Gibt eine Liste aller aktiven Wecker zurück.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }
    tool_save_memory = {
        "type": "function",
        "function": {
            "name": "saveMemory",
            "description": "Speichert einen Gedanken oder eine Erinnerung dauerhaft.",
            "parameters": {
                "type": "object",
                "properties": {
                    "memory_text": {"type": "string", "description": "Der zu speichernde Text bzw. Gedanke."}
                },
                "required": ["memory_text"]
            }
        }
    }
    tool_create_reminder = {
        "type": "function",
        "function": {
            "name": "createReminder",
            "description": "Erstellt eine neue Erinnerung für einen bestimmten Zeitpunkt.",
            "parameters": {
                "type": "object",
                "properties": {
                    "date": {"type": "string", "description": "Das Datum im Format DD.MM.YYYY"},
                    "time": {"type": "string", "description": "Die Uhrzeit im Format HH:MM"},
                    "text": {"type": "string", "description": "Der Erinnerungstext."}
                },
                "required": ["date", "time", "text"]
            }
        }
    }

    tool_trigger_ifttt_google_maps = {
        "type": "function",
        "function": {
            "name": "trigger_ifttt_webhook_google_maps",
            "description": "Google Maps Navigation - Startet die Navigation zu einem Zielort über IFTTT. Du musst in value1 den Zielort eingeben (z.B. 'Berlin Hauptbahnhof' oder 'Musterstraße 123, Hamburg').",
            "parameters": {
                "type": "object",
                "properties": {
                    "value1": {"type": "string", "description": "Der Zielort für die Navigation (z.B. 'Berlin Hauptbahnhof', 'Adresse mit Straße und Stadt')."},
                    "value2": {"type": "string", "description": "Optionaler zweiter Wert (z.B. Verkehrsmittel: 'Auto', 'Öffentliche Verkehrsmittel', 'Zu Fuß')."},
                    "value3": {"type": "string", "description": "Optionaler dritter Wert für zusätzliche Informationen."}
                },
                "required": ["value1"]
            }
        }
    }

    tool_trigger_ifttt_youtube_search = {
        "type": "function",
        "function": {
            "name": "trigger_ifttt_webhook_youtube_search",
            "description": "YouTube Suche - Sucht nach Videos auf YouTube über IFTTT. Du musst nur den Suchbegriff eingeben (z.B. 'süße Hundevideos', 'Musik Tutorial'). Die Funktion erstellt automatisch den YouTube-Suchlink.",
            "parameters": {
                "type": "object",
                "properties": {
                    "search_query": {"type": "string", "description": "Der Suchbegriff für YouTube (z.B. 'süße Hundevideos', 'Kochrezepte', 'Musik')."},
                    "value2": {"type": "string", "description": "Optionaler zweiter Wert für zusätzliche Informationen."},
                    "value3": {"type": "string", "description": "Optionaler dritter Wert für zusätzliche Informationen."}
                },
                "required": ["search_query"]
            }
        }
    }

    # Tool zum Abfragen von Song-Spitznamen
    tool_get_song_by_nickname = {
        "type": "function",
        "function": {
            "name": "getSongByNickname",
            "description": "Ruft Informationen über einen Song anhand seines Spitznamens ab oder gibt eine Liste aller verfügbaren Spitznamen zurück. Diese Informationen kannst du dann verwenden, um den Song mit playSong abzuspielen.",
            "parameters": {
                "type": "object",
                "properties": {
                    "nickname": {"type": "string", "description": "Optional: Der Spitzname des Songs. Wenn nicht angegeben, werden alle verfügbaren Spitznamen zurückgegeben."}
                },
                "required": []
            }
        }
    }
    # Neue Tools für Spotify-Tracksteuerung und Lautstärkeregelung
    tool_next_track = {
        "type": "function",
        "function": {
            "name": "nextTrack",
            "description": "Spielt den nächsten Track in der Spotify-Wiedergabeliste ab.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }
    tool_previous_track = {
        "type": "function",
        "function": {
            "name": "previousTrack",
            "description": "Spielt den vorherigen Track in der Spotify-Wiedergabeliste ab.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }
    tool_increase_volume = {
        "type": "function",
        "function": {
            "name": "increaseVolume",
            "description": "Erhöht die Lautstärke um 10 Prozent.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }
    tool_decrease_volume = {
        "type": "function",
        "function": {
            "name": "decreaseVolume",
            "description": "Verringert die Lautstärke um 10 Prozent.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }

    tool_play_playlist = {
        "type": "function",
        "function": {
            "name": "playPlaylist",
            "description": "Spielt eine Spotify-Playlist ab, entweder durch Namen oder ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "playlist_name": {"type": "string", "description": "Name oder ID der abzuspielenden Playlist"}
                },
                "required": ["playlist_name"]
            }
        }
    }

    tool_search_playlist = {
        "type": "function",
        "function": {
            "name": "searchPlaylist",
            "description": "Sucht nach einer Spotify-Playlist und gibt eine Liste der gefundenen Playlists zurück.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Der Suchbegriff für die Playlist"}
                },
                "required": ["query"]
            }
        }
    }

    # Neues Tool für aktuelle Song-Informationen
    tool_get_current_track = {
        "type": "function",
        "function": {
            "name": "getCurrentTrack",
            "description": "Gibt Informationen über den aktuell spielenden Song zurück.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }

    # Tool zum Speichern des aktuell spielenden Songs in "luna memorys" Playlist
    tool_save_song_to_memorys = {
        "type": "function",
        "function": {
            "name": "saveSongToMemorys",
            "description": "Speichert den aktuell auf Spotify laufenden Song in der 'luna memorys' Playlist. Erstellt die Playlist, falls sie nicht existiert.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }

    # Tool zum Abrufen des neuesten Songs eines Künstlers
    tool_get_latest_artist_track = {
        "type": "function",
        "function": {
            "name": "getLatestArtistTrack",
            "description": "Holt den neuesten Song eines Künstlers von Spotify.",
            "parameters": {
                "type": "object",
                "properties": {
                    "artist_name": {"type": "string", "description": "Name des Künstlers"}
                },
                "required": ["artist_name"]
            }
        }
    }

    # Tool zum Pausieren der Spotify-Wiedergabe
    tool_pause_playback = {
        "type": "function",
        "function": {
            "name": "pausePlayback",
            "description": "Pausiert die aktuelle Spotify-Wiedergabe.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }

    # Tool zum Fortsetzen/Starten der Spotify-Wiedergabe
    tool_start_playback = {
        "type": "function",
        "function": {
            "name": "startPlayback",
            "description": "Setzt die Spotify-Wiedergabe fort oder startet sie.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }

    # Philips Hue Tools
    tool_turn_lights_on = {
        "type": "function",
        "function": {
            "name": "turnLightsOn",
            "description": "Schaltet die Philips Hue Lichter in der aktuellen Zone (basierend auf Tageszeit) ein.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }

    tool_turn_lights_off = {
        "type": "function",
        "function": {
            "name": "turnLightsOff",
            "description": "Schaltet alle Philips Hue Lichter aus.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }

    tool_dim_lights = {
        "type": "function",
        "function": {
            "name": "dimLights",
            "description": "Dimmt die Philips Hue Lichter in der aktuellen Zone (basierend auf Tageszeit) auf eine bestimmte Helligkeit.",
            "parameters": {
                "type": "object",
                "properties": {
                    "brightness": {
                        "type": "integer",
                        "description": "Helligkeit von 0-100%",
                        "minimum": 0,
                        "maximum": 100
                    }
                },
                "required": ["brightness"]
            }
        }
    }

    # Neue Tools für alle Zonen (auf Wunsch des Users)
    tool_turn_all_lights_on = {
        "type": "function",
        "function": {
            "name": "turnAllLightsOn",
            "description": "Schaltet ALLE Philips Hue Lichter in ALLEN Zonen ein. Nur verwenden wenn der User explizit 'alle Lichter' oder 'alle Zonen' möchte.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }

    tool_dim_all_lights = {
        "type": "function",
        "function": {
            "name": "dimAllLights",
            "description": "Dimmt ALLE Philips Hue Lichter in ALLEN Zonen auf eine bestimmte Helligkeit. Nur verwenden wenn der User explizit 'alle Lichter' oder 'alle Zonen' möchte.",
            "parameters": {
                "type": "object",
                "properties": {
                    "brightness": {
                        "type": "integer",
                        "description": "Helligkeit von 0-100%",
                        "minimum": 0,
                        "maximum": 100
                    }
                },
                "required": ["brightness"]
            }
        }
    }

    # Hausaufgaben-Tools entfernt - verwende stattdessen Reminders

    # Tool zum Öffnen der Einstellungen
    tool_open_settings = {
        "type": "function",
        "function": {
            "name": "openSettings",
            "description": "Öffnet das Einstellungs-Widget, damit der Nutzer Einstellungen für WebUntis, Nightly Mode, KI-Modell und andere Optionen konfigurieren kann.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }

    tool_open_reminders = {
        "type": "function",
        "function": {
            "name": "openReminders",
            "description": "Öffnet das Erinnerungen-Widget, damit der Nutzer seine bestehenden Erinnerungen anzeigen, bearbeiten und löschen kann. Neue Erinnerungen können nur über den Chat mit Luna erstellt werden.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }

    tool_open_timers = {
        "type": "function",
        "function": {
            "name": "openTimers",
            "description": "Öffnet das Timer & Wecker-Widget, damit der Nutzer seine bestehenden Timer und Wecker anzeigen, bearbeiten und löschen kann. Neue Timer und Wecker können nur über den Chat mit Luna erstellt werden.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }

    # Aufnahme aller Tools in einer Liste
    tools = [
        tool_search_song,
        tool_choose_song,
        tool_play_song,
        tool_play_song_simple,
        tool_fast_play,
        tool_set_alarm,
        tool_get_alarms,
        tool_save_memory,
        tool_create_reminder,
        tool_next_track,
        tool_previous_track,
        tool_increase_volume,
        tool_decrease_volume,
        tool_play_playlist,
        tool_search_playlist,
        tool_add_to_queue,
        tool_weather,
        tool_get_current_track,  # Neues Tool hinzufügen
        tool_save_song_to_memorys,  # Tool für Liedspeicherfunktion
        tool_get_latest_artist_track,  # Tool für neuesten Künstlersong
        tool_pause_playback,  # Tool zum Pausieren der Wiedergabe
        tool_start_playback,  # Tool zum Fortsetzen/Starten der Wiedergabe
        tool_get_song_by_nickname,  # Tool für Song-Spitznamen
        tool_turn_lights_on,  # Philips Hue Lichter einschalten (aktuelle Zone)
        tool_turn_lights_off,  # Philips Hue Lichter ausschalten (alle)
        tool_dim_lights,  # Philips Hue Lichter dimmen (aktuelle Zone)
        tool_turn_all_lights_on,  # Alle Zonen einschalten (auf Wunsch)
        tool_dim_all_lights,  # Alle Zonen dimmen (auf Wunsch)
        tool_trigger_ifttt_google_maps, # IFTTT Webhook auslösen
        tool_trigger_ifttt_youtube_search, # YouTube Suche über IFTTT
        # Homework-Tools entfernt - verwende Reminders stattdessen
        tool_open_settings,  # Einstellungen öffnen
        tool_open_reminders, # Erinnerungen-Widget öffnen
        tool_open_timers     # Timer-Widget öffnen
    ]

    # Füge zusätzliche Tools hinzu, wenn verfügbar
    if additional_tools and isinstance(additional_tools, list):
        tools.extend(additional_tools)
        print(f"Zusätzliche Tools hinzugefügt: {len(additional_tools)}")

    # -------------------------------
    # Anfrage an Groq mit Browser Search senden
    # -------------------------------
    response_obj = None
    max_iterations = 3
    iteration = 0
    used_tools = False
    assistant_message = ""

    # Groq Client erstellen - verwende ersten Key aus der Liste
    key_index = CONFIG.get('CURRENT_GROQ_KEY_INDEX', 0)
    groq_client = Groq(api_key=CONFIG['GROQ_API_KEYS'][key_index])

    # Füge Browser Search zu den Tools hinzu
    tools.insert(0, {"type": "browser_search"})  # Als erstes Tool für Internet-Zugriff

    try:
        print("🔍 Using Groq openai/gpt-oss-20b with Browser Search + Function Calling")
        response_obj = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: groq_client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=messages,
                tools=tools,
                tool_choice="auto",
                temperature=0.7,
                max_completion_tokens=800,
                reasoning_effort="low"
            )
        )
        success = True
    except Exception as e:
        error_msg = f"Groq API error: {str(e)}"
        print(error_msg)
        raise Exception(error_msg)

    # Verarbeite die Antwort
    while iteration < max_iterations:
        # Groq verwendet dasselbe API-Format wie OpenAI
        if hasattr(response_obj.choices[0].message, "tool_calls") and response_obj.choices[0].message.tool_calls:
            used_tools = True
            if not (len(messages) > 0 and messages[-1].get("role") == "assistant"):
                # Konvertiere das Groq-Message-Objekt in ein Dictionary
                assistant_msg = {
                    "role": "assistant",
                    "content": response_obj.choices[0].message.content,
                    "tool_calls": response_obj.choices[0].message.tool_calls
                }
                messages.append(assistant_msg)
            tool_calls_obj = response_obj.choices[0].message.tool_calls
            if not isinstance(tool_calls_obj, list):
                tool_calls_obj = [tool_calls_obj]
            # Verarbeite jeden Tool-Call
            for tool_call in tool_calls_obj:
                result = None  # Robustheit: result immer initialisieren
                func_name = getattr(tool_call.function, "name", None)
                print(f"Calling function '{func_name}' with arguments: {tool_call.function.arguments}")
                try:
                    function_args = json.loads(tool_call.function.arguments) if isinstance(tool_call.function.arguments, str) else tool_call.function.arguments
                except Exception as ex:
                    print(f"Error parsing arguments: {ex}")
                    function_args = {}
                    result = {"error": f"Fehler beim Parsen der Argumente: {ex}"}

                # Tool-Call processing mit try-except umhüllen
                try:
                    if func_name == "searchSong":
                        # Führe Song-Suche aus
                        result = await search_song(function_args.get("song"), function_args.get("artist", ""))

                        # OPTIMIERUNG: Spiele direkt den ersten Song ab, ohne auf LLM zu warten
                        if result and isinstance(result, list) and len(result) > 0:
                            first_song = result[0]
                            song_name = first_song.get('name')
                            artist_name = first_song.get('artist')
                            print(f"⚡ Schnellstart: Spiele direkt '{song_name}' von '{artist_name}'")

                            # Spiele den Song sofort ab
                            play_result = await play_song_handler(
                                song_name,
                                artist_name,
                                "telegram" if via_telegram else None
                            )

                            # Setze assistant_message für sofortige Rückmeldung
                            if via_telegram and play_result and play_result.get("success"):
                                assistant_message = play_result.get("message", f"Ich spiele jetzt '{song_name}' von {artist_name} für dich ab.")

                            # Breche die Iteration ab, da wir fertig sind
                            iteration = max_iterations
                    elif func_name == "getWeather":
                        result = await get_weather(
                            function_args.get("city"),
                            function_args.get("forecast_days", 0)
                        )
                    elif func_name == "addToQueue":
                        result = await add_to_queue(function_args.get("song_name"), function_args.get("artist_name"))
                    elif func_name == "chooseSong":
                        result = await choose_song(function_args.get("song"), function_args.get("artist"), function_args.get("candidates"))
                    elif func_name == "playSong":
                        # Hier rufen wir die separate Abspiel-Funktion (play_song_handler) auf
                        result = await play_song_handler(
                                    function_args.get("song"),
                                    function_args.get("artist"),
                                    "telegram" if via_telegram else None
                                )
                        # Wenn wir über Telegram kommunizieren, speichern wir die Antwort für spätere Verwendung
                        if via_telegram and result and result.get("success"):
                            assistant_message = result.get("message", f"Ich spiele jetzt '{function_args.get('song')}' von {function_args.get('artist')} für dich ab.")
                    elif func_name == "trigger_ifttt_webhook_google_maps":
                        result = await trigger_ifttt_webhook_google_maps(
                            value1=function_args.get("value1"),
                            value2=function_args.get("value2"),
                            value3=function_args.get("value3")
                        )
                    elif func_name == "trigger_ifttt_webhook_youtube_search":
                        result = await trigger_ifttt_webhook_youtube_search(
                            search_query=function_args.get("search_query"),
                            value2=function_args.get("value2"),
                            value3=function_args.get("value3")
                        )
                    elif func_name == "playSongSimple":
                        # Ebenfalls: separate Funktion für den einfachen Abspiel-Versuch
                        result = await play_song_simple_handler(
                                    function_args.get("song"),
                                    "telegram" if via_telegram else None,
                                    function_args.get("artist")
                                )
                        # Auch hier speichern wir die Antwort für Telegram
                        if via_telegram and result and result.get("success"):
                            assistant_message = result.get("message", f"Ich spiele jetzt '{function_args.get('song')}' für dich ab.")
                    elif func_name == "fastPlay":
                        # FastPlay Handler - direkte Wiedergabe ohne Playlist
                        result = await fast_play(
                            function_args.get("song_name"),
                            function_args.get("artist_name"),
                            via_telegram
                        )
                        # Für Telegram-Kommunikation
                        if via_telegram and result:
                            assistant_message = result
                    elif func_name == "getSongByNickname":
                        # Handler für das Abrufen von Song-Informationen per Spitzname
                        nickname = function_args.get("nickname")
                        if nickname:
                            song_info = get_song_by_nickname(nickname)
                            if song_info:
                                result = {
                                    "success": True,
                                    "message": f"Song mit Spitznamen '{nickname}' gefunden",
                                    "song": song_info
                                }
                                print(f"Song mit Spitznamen '{nickname}' gefunden: {song_info}")
                            else:
                                result = {
                                    "success": False,
                                    "message": f"Kein Song mit dem Spitznamen '{nickname}' gefunden."
                                }
                                print(f"Kein Song mit Spitznamen '{nickname}' gefunden")
                        else:
                            # Wenn kein Spitzname angegeben ist, gib alle Spitznamen zurück
                            all_nicknames = get_song_by_nickname()
                            result = {
                                "success": True,
                                "message": f"{len(all_nicknames)} Spitznamen gefunden",
                                "nicknames": all_nicknames
                            }
                            print(f"Alle Spitznamen abgerufen: {len(all_nicknames)} gefunden")
                    elif func_name == "setAlarm":
                        try:
                            date_str = function_args.get("date")
                            time_str = function_args.get("time")
                            wecker_datetime = dt.datetime.strptime(f"{date_str} {time_str}", "%d.%m.%Y %H:%M")
                            # Speichere den Wecker in der Timer-Datei
                            timers = []
                            if os.path.exists(TIMER_FILE_PATH):
                                with open(TIMER_FILE_PATH, "r", encoding="utf-8") as f:
                                    content = f.read().strip()
                                    if content:
                                        timers = json.loads(content)
                                        if isinstance(timers, dict):
                                            timers = timers.get("timers", [])
                            timers.append({
                                "timer_datetime": wecker_datetime.isoformat()
                            })
                            timers.sort(key=lambda x: dt.datetime.fromisoformat(x["timer_datetime"]))
                            with open(TIMER_FILE_PATH, "w", encoding="utf-8") as f:
                                json.dump(timers, f, indent=4)
                            print(f"Wecker gespeichert für: {wecker_datetime}")
                            now = dt.datetime.now()
                            diff_seconds = (wecker_datetime - now).total_seconds()
                            if diff_seconds > 0:
                                wecker_task = asyncio.create_task(countdown_wecker(diff_seconds))
                                # Annahme: wecker_tasks ist global verfügbar
                                wecker_tasks.append(wecker_task)
                                wecker_task.add_done_callback(lambda t: wecker_tasks.remove(t) if t in wecker_tasks else None)
                            result = {"success": True, "message": f"Wecker gestellt für {date_str} {time_str}"}
                        except Exception as e:
                            print(f"Fehler beim Setzen des Weckers: {e}")
                            result = {"success": False, "error": str(e)}
                    elif func_name == "getAlarms":
                        try:
                            active_alarms = []
                            if os.path.exists(TIMER_FILE_PATH):
                                with open(TIMER_FILE_PATH, "r", encoding="utf-8") as f:
                                    timers = json.load(f)
                                    if isinstance(timers, dict):
                                        timers = timers.get("timers", [])
                                    for timer in timers:
                                        alarm_time = dt.datetime.fromisoformat(timer["timer_datetime"])
                                        active_alarms.append({
                                            "date": alarm_time.strftime("%d.%m.%Y"),
                                            "time": alarm_time.strftime("%H:%M")
                                        })
                            result = {"alarms": active_alarms}
                        except Exception as e:
                            result = {"error": str(e)}
                    elif func_name == "saveMemory":
                        try:
                            result = await save_memory_item(function_args.get("memory_text"))
                        except Exception as e:
                            result = {"error": str(e)}
                    elif func_name == "createReminder":
                        try:
                            result = await create_reminder_item(
                                        function_args.get("date"),
                                        function_args.get("time"),
                                        function_args.get("text")
                                    )
                        except Exception as e:
                            result = {"error": str(e)}
                    elif func_name == "nextTrack":
                        result = await next_track()
                    elif func_name == "previousTrack":
                        result = await previous_track()
                    elif func_name == "increaseVolume":
                        result = await increase_volume()
                    elif func_name == "decreaseVolume":
                        result = await decrease_volume()
                    elif func_name == "playPlaylist":
                        result = await play_playlist(function_args.get("playlist_name"))
                    elif func_name == "searchPlaylist":
                        result = await search_playlist(function_args.get("query"))
                    elif func_name == "calculator":
                        result = await calculate(function_args.get("expression"))
                    elif func_name == "getCurrentTrack":
                        # Hole die aktuellen Song-Informationen direkt von Spotify
                        result = await get_current_spotify_playback()
                    elif func_name == "saveSongToMemorys":
                        # Speichert den aktuell spielenden Song in der luna memorys Playlist
                        result = await save_current_song_to_luna_memorys()
                    elif func_name == "getLatestArtistTrack":
                        # Holt den neuesten Song eines Künstlers
                        result = await get_latest_artist_track(function_args.get("artist_name"))
                    elif func_name == "pausePlayback":
                        # Pausiert die aktuelle Spotify-Wiedergabe
                        await spotify_pause()
                        result = {"success": True, "message": "Wiedergabe pausiert"}
                    elif func_name == "startPlayback":
                        # Setzt die Spotify-Wiedergabe fort
                        await spotify_play()
                        result = {"success": True, "message": "Wiedergabe fortgesetzt"}
                    elif func_name == "turnLightsOn":
                        try:
                            result = await turn_lights_on()
                            if result is None:
                                result = {"error": "Lichtfunktion gab kein Ergebnis zurück"}
                        except Exception as e:
                            print(f"Fehler beim Einschalten der Lichter: {e}")
                            result = {"error": f"Fehler beim Einschalten der Lichter: {str(e)}"}
                    elif func_name == "turnLightsOff":
                        try:
                            result = await turn_lights_off()
                            if result is None:
                                result = {"error": "Lichtfunktion gab kein Ergebnis zurück"}
                        except Exception as e:
                            print(f"Fehler beim Ausschalten der Lichter: {e}")
                            result = {"error": f"Fehler beim Ausschalten der Lichter: {str(e)}"}
                    elif func_name == "dimLights":
                        brightness = function_args.get("brightness", 50)
                        try:
                            result = await dim_lights(brightness)
                            if result is None:
                                result = {"error": "Dimm-Funktion gab kein Ergebnis zurück"}
                        except Exception as e:
                            print(f"Fehler beim Dimmen der Lichter: {e}")
                            result = {"error": f"Fehler beim Dimmen der Lichter: {str(e)}"}
                    elif func_name == "turnAllLightsOn":
                        try:
                            result = await turn_all_lights_on()
                            if result is None:
                                result = {"error": "Alle-Lichter-an-Funktion gab kein Ergebnis zurück"}
                        except Exception as e:
                            print(f"Fehler beim Einschalten aller Lichter: {e}")
                            result = {"error": f"Fehler beim Einschalten aller Lichter: {str(e)}"}
                    elif func_name == "dimAllLights":
                        brightness = function_args.get("brightness", 50)
                        try:
                            result = await dim_all_lights(brightness)
                            if result is None:
                                result = {"error": "Alle-Lichter-dimmen-Funktion gab kein Ergebnis zurück"}
                        except Exception as e:
                            print(f"Fehler beim Dimmen aller Lichter: {e}")
                            result = {"error": f"Fehler beim Dimmen aller Lichter: {str(e)}"}
                    # Homework-Tools entfernt - verwende Reminders stattdessen
                    elif func_name == "openSettings":
                        result = await open_settings_widget()
                    elif func_name == "openReminders":
                        result = await open_reminders_widget()
                    elif func_name == "openTimers":
                        result = await open_timers_widget()
                    else:
                        result = {"error": f"Unbekannte Funktion: {func_name}"}
                        print(f"⚠️ Unbekannte Tool-Funktion: {func_name}")
                except Exception as e:
                    print(f"Tool-Fehler bei {func_name}: {e}")
                    result = {"error": f"Tool-Fehler {func_name}: {str(e)}"}
                print(f"Tool function '{func_name}' called, result: {result}")
                messages.append({
                    "tool_call_id": getattr(tool_call, "id", None),
                    "role": "tool",
                    "name": func_name,
                    "content": json.dumps(result)
                })
            # Nach der Verarbeitung aller Tool-Calls, inkrementiere den Zähler und setze die Schleife fort
            iteration += 1

            # Prüfe ob wir die maximale Anzahl an Iterationen erreicht haben
            if iteration >= max_iterations:
                print(f"✅ Maximale Iterationen erreicht ({iteration}/{max_iterations}) - Verarbeitung abgeschlossen")
                break

            # Hole eine neue Antwort mit den aktualisierten Nachrichten
            print(f"🔄 Starte nächste LLM-Abfrage (Iteration {iteration}/{max_iterations})...")
            try:
                response_obj = await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: groq_client.chat.completions.create(
                        model="openai/gpt-oss-120b",
                        messages=messages,
                        tools=tools,
                        tool_choice="auto",
                        temperature=0.7,
                        max_completion_tokens=800,
                        reasoning_effort="low"
                    )
                )
                print(f"✅ LLM-Abfrage abgeschlossen")
                continue  # Sende den Request erneut mit aktualisiertem Verlauf
            except Exception as e:
                print(f"Error in follow-up request: {str(e)}")
                break
        else:
            assistant_response = response_obj.choices[0].message.content
            assistant_message = assistant_response.strip() if assistant_response is not None else ""
            break

    # Aktualisiere den Chatverlauf
    final_message = assistant_message if not isinstance(assistant_message, tuple) else assistant_message[0]
    chat_history.append({"role": "user", "content": user_prompt})
    chat_history.append({"role": "assistant", "content": final_message})
    if len(chat_history) > 10:
        chat_history = chat_history[-10:]

    # Befehls-Handling (optional, je nach Quelle)
    if via_telegram:
        # Hier prüfen wir, ob Tool-Calls für Musikwiedergabe verwendet wurden
        # und generieren eine passende Antwort
        if used_tools and not final_message.strip():
            # Suche nach einem kürzlich ausgeführten playSong-Tool-Call
            for message in messages:
                if message.get("role") == "tool" and message.get("name") == "playSong":
                    try:
                        result = json.loads(message.get("content", "{}"))
                        if result.get("success") and result.get("track"):
                            track = result.get("track")
                            final_message = f"Ich spiele jetzt '{track['name']}' von {track['artist']} für dich ab. Viel Spaß beim Hören!"
                            break
                    except Exception as e:
                        print(f"Fehler beim Parsen des playSong-Ergebnisses: {e}")

        if final_message.strip():
            action_executed = await process_commands(final_message, update=update, disable_audio=True)
            if not action_executed:
                await process_commands_telegram(final_message, update=update)
        return final_message if final_message.strip() else "Entschuldigung, ich konnte keine passende Antwort generieren."
    else:
        # Bei Mikrofon-Anfragen
        action_executed = await process_commands(final_message)

        # Prüfe, ob ein Link im Text enthalten ist
        contains_link = re.search(r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+', final_message) is not None

        # Text-to-Speech vorbereiten, wenn aktiviert und entweder:
        # - keine Aktion ausgeführt wurde (wie bisher) ODER
        # - Tools wurden benutzt, aber kein Link ist im Text enthalten
        if text_to_speech_enabled and (not action_executed or (used_tools and not contains_link)):
            # Bei Tools mit Link nur den Command-Sound vorbereiten, ansonsten TTS
            if used_tools and contains_link:
                # Command-Sound vorbereiten
                return {
                    "message": final_message,
                    "tts_required": True,
                    "tts_data": {"type": "play_command_sound"}
                }
            else:
                # TTS vorbereiten
                return {
                    "message": final_message,
                    "tts_required": True,
                    "tts_data": {"type": "convert_text_to_speech", "text": final_message}
                }

        if pending_reminders:
            print("\nProcessing pending reminders after LLM response...")
            await process_reminders()

        # NEU: Prüfe, ob die Playlist wiederhergestellt werden muss
        asyncio.create_task(check_playlist_restoration())

        # Wenn keine TTS erforderlich ist, einfach die Nachricht zurückgeben
        return final_message
async def play_song_simple_handler(song_name, via_telegram=False, artist_name=None):
    """
    Handler für die vereinfachte Musikwiedergabe.
    
    Args:
        song_name (str): Name des Songs
        via_telegram (bool): True wenn Befehl via Telegram kam, False wenn via Mikrofon
        artist_name (str, optional): Name des Künstlers falls bekannt
    
    Returns:
        dict: Ergebnis der Operation mit Status und ggf. Fehlermeldung
    """
    try:
        # Prüfe ob ein aktives Gerät verfügbar ist
        if via_telegram:
            # Bei Telegram: Kein Fallback auf Standardgerät erlauben
            device_id, _ = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: get_active_device_id(allow_default=False)
            )
            if not device_id:
                return {
                    "success": False,
                    "error": "Sorry, wenn du mich über Telegram bittest, Musik abzuspielen, brauchst du ein aktives Spotify Wiedergabegerät"
                }
        else:
            text_to_speech_enabled = False
            play_command_sound()
            # Bei lokalem Mikrofon: Fallback auf Standardgerät erlauben
            device_id, _ = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: get_active_device_id(allow_default=True)
            )

        # Verbesserte Suche mit verschiedenen Schreibweisen
        queries = [
            song_name,  # Original
            song_name.replace(" ", ""),  # Ohne Leerzeichen
            song_name.replace("s ", " "),  # Plural-Varianten
            song_name.replace(" s", "s")
        ]
        
        track = None
        for query in queries:
            search_query = query
            if artist_name:
                search_query += f" artist:{artist_name}"
                
            results = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: sp.search(q=search_query, limit=1, type='track')
            )

            if results['tracks']['items']:
                track = results['tracks']['items'][0]
                break

        if not track:
            return {"success": False, "error": "Lied nicht gefunden"}

        track_uri = track['uri']
        found_artist_name = track['artists'][0]['name']

        # Playlist erstellen/aktualisieren - OPTIMIERT
        playlist_id = await create_emmas_playlist()
        await clear_and_add_to_playlist(playlist_id, [track_uri])
        await asyncio.sleep(1)

        # Wake-device ping vor Retry-Schleife (mit Optimierung)
        if device_id:
            # Prüfe erst, ob das Gerät bereits aktiv ist
            current_playback = await asyncio.get_event_loop().run_in_executor(
                None, lambda: sp.current_playback()
            )
            
            current_active_device_id = None
            if current_playback and current_playback.get('device'):
                current_active_device_id = current_playback['device']['id']
            
            if current_active_device_id != device_id:
                print(f"[Wake] (play_song_simple_handler) Aktiviere Gerät {device_id}")
                await wake_device(device_id)
            else:
                print(f"[Wake] (play_song_simple_handler) Skipped wake, device already active")

        # Wiedergabe starten mit Retry-Logik
        MAX_RETRIES = 3
        for attempt in range(MAX_RETRIES):
            try:
                await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: sp.start_playback(
                        device_id=device_id, 
                        context_uri=f"spotify:playlist:{playlist_id}"
                    )
                )
                if attempt == 0:
                    print("Playback erfolgreich beim ersten Versuch!")
                else:
                    print(f"Playback erfolgreich beim {attempt+1}. Versuch!")
                break
            except Exception as e:
                print(f"[{attempt+1}] Playback-Fehler: {e}")
                if attempt == MAX_RETRIES - 1:
                    raise

        # Aktualisiere current_track_info nach erfolgreicher Wiedergabe
        global current_track_info
        current_track_info = {"track_name": track['name'], "artist_name": found_artist_name}
        print(f"Current track info updated: {current_track_info}")
            
        # Erfolgreiche Antwort zusammenbauen
        if track['name'].lower() != song_name.lower():
            message = f"Ich habe '{song_name}' als '{track['name']}' von {found_artist_name} gefunden und spiele es jetzt."
        else:
            message = f"Ich spiele jetzt {track['name']} von {found_artist_name}."
            
        # Spotify-Link hinzufügen
        message += f"\nHier ist der Link zum Song auf Spotify: https://open.spotify.com/track/{track['id']}"
        
        return {
            "success": True,
            "message": message,
            "track": {
                "name": track['name'],
                "artist": found_artist_name,
                "id": track['id']
            }
        }

    except Exception as e:
        print(f"Fehler in play_song_simple_handler: {e}")
        return {
            "success": False,
            "error": f"Fehler beim Abspielen: {str(e)}"
        }

# ----------------------------------------
# toggle internet mode
# ----------------------------------------
async def toggle_ai_model():
    """
    Funktion zum Umschalten zwischen command-r-plus und gpt-4o-mini.
    Deaktiviert auch den Fastmode, wenn er aktiv ist.
    """
    global current_model, fast_mode

    try:
        # Deaktiviere Fastmode falls aktiv
        if fast_mode:
            fast_mode = False
            print("Schnellmodus wurde deaktiviert")
            await play_fast_mode_sound()

        # Toggle zwischen den Modellen
        if current_model == "gpt":
            current_model = "cohere"
            message = "Zu Command R Plus gewechselt"
        else:
            current_model = "gpt"
            message = "Zu GPT-4o-mini gewechselt"

        # Audiobestätigung
        if text_to_speech_enabled:
            # Audio-Ausgabe warten - verhindert Unterbrechung durch andere Sounds
            await convert_text_to_speech(message)
        

        print(f"Model Toggle: {message}")
        return message

    except Exception as e:
        error_message = f"Fehler beim Modellwechsel: {e}"
        print(error_message)
        await play_error_sound()
        return error_message
# ----------------------------------------
# process_commands
# ----------------------------------------
async def delete_all_timers():
    """Löscht alle aktiven Timer und die timer.json Datei"""
    global wecker_tasks, stop_alarm_event
    try:
        # Alle aktiven Timer stoppen
        for task in wecker_tasks:
            if not task.done():
                task.cancel()
        wecker_tasks.clear()

        # Alarm stoppen falls aktiv
        stop_alarm_event.set()
        
        # timer.json mit leerer Timer-Liste überschreiben
        with open(TIMER_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump([], f, indent=4)  # Speichere eine leere Liste
            
        print("Alle Timer wurden gelöscht")
        return True
    except Exception as e:
        print(f"Fehler beim Löschen der Timer: {e}")
        return False

async def process_commands(text, update=None, disable_audio=False):
    """Verarbeitet Befehle aus dem Text"""
    try:
        text_lower = text.lower()
        
        # Hausaufgaben-Befehle
        if "erstelle hausaufgabe" in text_lower:
            # Beispiel: "Erstelle Hausaufgabe Mathe Übungen für Mathematik bis 15.12.2024"
            import re
            pattern = r"erstelle hausaufgabe (.+?) für (.+?) bis (.+)"
            match = re.search(pattern, text_lower)
            if match:
                name = match.group(1).strip()
                subject = match.group(2).strip()
                due_date = match.group(3).strip()
                
                try:
                    homework_id = create_homework(name, subject, due_date)
                    if homework_id:
                        response = f"Hausaufgabe '{name}' für {subject} wurde erstellt (ID: {homework_id}). Fällig am {due_date}."
                        if update and hasattr(update, 'message'):
                            await update.message.reply_text(response)
                        else:
                            print(response)
                        return True
                except Exception as e:
                    error_msg = f"Fehler beim Erstellen der Hausaufgabe: {e}"
                    if update and hasattr(update, 'message'):
                        await update.message.reply_text(error_msg)
                    else:
                        print(error_msg)
                    return True
        
        elif "bearbeite hausaufgabe" in text_lower:
            # Beispiel: "Bearbeite Hausaufgabe h1 due_date 20.12.2024"
            import re
            pattern = r"bearbeite hausaufgabe (h\d+) (\w+) (.+)"
            match = re.search(pattern, text_lower)
            if match:
                homework_id = match.group(1)
                field = match.group(2)
                new_value = match.group(3).strip()
                
                try:
                    success = edit_homework(homework_id, field, new_value)
                    if success:
                        response = f"Hausaufgabe {homework_id} wurde aktualisiert: {field} = {new_value}"
                        if update and hasattr(update, 'message'):
                            await update.message.reply_text(response)
                        else:
                            print(response)
                        return True
                except Exception as e:
                    error_msg = f"Fehler beim Bearbeiten der Hausaufgabe: {e}"
                    if update and hasattr(update, 'message'):
                        await update.message.reply_text(error_msg)
                    else:
                        print(error_msg)
                    return True
        
        elif "lösche hausaufgabe" in text_lower:
            # Beispiel: "Lösche Hausaufgabe h2"
            import re
            pattern = r"lösche hausaufgabe (h\d+)"
            match = re.search(pattern, text_lower)
            if match:
                homework_id = match.group(1)
                
                try:
                    success = delete_homework(homework_id)
                    if success:
                        response = f"Hausaufgabe {homework_id} wurde gelöscht."
                        if update and hasattr(update, 'message'):
                            await update.message.reply_text(response)
                        else:
                            print(response)
                        return True
                except Exception as e:
                    error_msg = f"Fehler beim Löschen der Hausaufgabe: {e}"
                    if update and hasattr(update, 'message'):
                        await update.message.reply_text(error_msg)
                    else:
                        print(error_msg)
                    return True
        
        elif "zeige hausaufgaben" in text_lower:
            try:
                if "überfällige" in text_lower:
                    homework_data = get_overdue_homework()
                    response = "Überfällige Hausaufgaben:\n"
                elif "kommende" in text_lower:
                    homework_data = get_upcoming_homework(7)
                    response = "Kommende Hausaufgaben (nächste 7 Tage):\n"
                else:
                    homework_data = get_homework_list()
                    response = "Alle Hausaufgaben:\n"
                
                if homework_data:
                    for hw in homework_data:
                        response += f"- {hw['id']}: {hw['name']} ({hw['subject']}) - Fällig: {hw['due_date']}\n"
                else:
                    response += "Keine Hausaufgaben gefunden."
                
                if update and hasattr(update, 'message'):
                    await update.message.reply_text(response)
                else:
                    print(response)
                return True
            except Exception as e:
                error_msg = f"Fehler beim Anzeigen der Hausaufgaben: {e}"
                if update and hasattr(update, 'message'):
                    await update.message.reply_text(error_msg)
                else:
                    print(error_msg)
                return True
        
        # Telegram-Benachrichtigung Command (für Context-Menu)
        elif text.startswith("send_telegram_notification:"):
            try:
                # Extrahiere die Nachricht nach dem Doppelpunkt
                message = text[len("send_telegram_notification:"):].strip()
                if message:
                    await send_telegram_notification(message)
                    response = "Nachricht wurde an Telegram gesendet."
                    if update and hasattr(update, 'message'):
                        await update.message.reply_text(response)
                    else:
                        print(response)
                    return response  # Gib die Antwort zurück für die App
                else:
                    error_msg = "Keine Nachricht für Telegram gefunden."
                    if update and hasattr(update, 'message'):
                        await update.message.reply_text(error_msg)
                    else:
                        print(error_msg)
                    return error_msg
            except Exception as e:
                error_msg = f"Fehler beim Senden der Telegram-Benachrichtigung: {e}"
                if update and hasattr(update, 'message'):
                    await update.message.reply_text(error_msg)
                else:
                    print(error_msg)
                return error_msg
        
        return False
        
    except Exception as e:
        print(f"Fehler in process_commands: {e}")
        return False





async def process_commands_telegram(text, update=None):
    """Spezielle Version von process_commands für Telegram - ohne Audio-Ausgaben."""
    try:
        # Füge Telegram-Marker hinzu
        text = add_telegram_marker(text, is_telegram=True)
        print(f"Verarbeite Telegram-Text: {text}")
        
        # Wenn es um Musikwiedergabe geht, direkt hier verarbeiten
        if "Ich werde jetzt ein Lied abspielen" in text:
            lines = text.split('\n')
            song_name = None
            artist_name = None
            
            for i, line in enumerate(lines):
                if "Ich werde jetzt ein Lied abspielen" in line:
                    for next_line in lines[i+1:i+3]:
                        if "Songname:" in next_line:
                            song_name = next_line.replace("Songname:", "").strip()
                        elif "Künstler:" in next_line:
                            artist_name = next_line.replace("Künstler:", "").strip()
            
            if song_name and artist_name:
                print(f"Starte Standortabfrage für Musikwiedergabe - Song: {song_name}, Künstler: {artist_name}")
                await check_user_location(update, song_name, artist_name)
                return True

        # Für alle anderen Befehle process_commands aufrufen
        return await process_commands(text, update=update, disable_audio=True)
        
    except Exception as e:
        print(f"Fehler in process_commands_telegram: {e}")
        import traceback
        traceback.print_exc()
        return False

# ----------------------------------------
# Spracherkennung
# ----------------------------------------


def analyze_mood(audio_data):
    """
    DEAKTIVIERT - Mood-Analyse entfernt für bessere Performance
    """
    return None  # Mood-Analyse deaktiviert


def open_file_safely(file_path: str):
    if not file_path or file_path == "None":
        raise ValueError("Unerwarteter Fehler: Ungültiger Dateipfad. Bitte Pfad übergeben.")
    with open(file_path, 'r') as f:
        return f.read()

# ----------------------------------------
# Spotify-Funktionen, TTS, usw.
# ----------------------------------------
async def play_command_sound():
    """Spielt den Befehlston ab"""
    try:
        pygame.mixer.music.load("befehl.mp3")
        await asyncio.get_event_loop().run_in_executor(None, 
            pygame.mixer.music.play)
        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)
    except Exception as e:
        print(f"Fehler beim Abspielen des Befehlstons: {e}")
        await play_error_sound()


async def convert_text_to_speech(text):
    """Konvertiert Text in Sprache mit ElevenLabs"""
    if not text or not text_to_speech_enabled:
        return
    try:
        # Bestimme Voice ID basierend auf Uhrzeit und Lautstärke
        current_hour = datetime.now().hour
        is_night_time = current_hour >= NIGHT_START_HOUR or current_hour < NIGHT_END_HOUR
        
        # Prüfe die durchschnittliche Lautstärke der letzten Audioeingabe
        audio_array = np.array(list(audio_buffer))
        if len(audio_array) > 0:
            avg_volume = np.abs(audio_array).mean()
            is_quiet = avg_volume < VOLUME_THRESHOLD
        else:
            is_quiet = False
            
        # Wähle Voice ID
        voice_id = NIGHT_VOICE_ID if (is_night_time or is_quiet) else DAY_VOICE_ID
        
        audio = None
        last_error = None
        for api_key in CONFIG['ELEVENLABS_API_KEYS']:
            try:
                client = ElevenLabs(api_key=api_key, base_url="https://api.us.elevenlabs.io")
                audio = await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: client.text_to_speech.convert(
                        voice_id=voice_id,  # Verwende die dynamische Voice ID
                        model_id=CONFIG['ELEVENLABS_MODEL_ID'],
                        text=text,
                        language_code="de",
                    )
                )
                if audio and any(chunk for chunk in audio):
                    break
            except Exception as e:
                last_error = e
                continue

        if audio is None:
            print(f"Keine gültigen API-Schlüssel verfügbar. Letzter Fehler: {last_error}")
            return

        output_file = 'speech.mp3'
        if os.path.exists(output_file):
            os.remove(output_file)

        with open(output_file, 'wb') as f:
            for chunk in audio:
                f.write(chunk)

        pygame.mixer.music.load(output_file)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)
        
        # Sicherstellen, dass die Wiedergabe gestoppt ist
        pygame.mixer.music.stop()
        
        # Längere Wartezeit für saubere Datei-Freigabe
        await asyncio.sleep(0.5)

        # Mehrfache Versuche zum Löschen der Datei
        max_delete_attempts = 5
        for attempt in range(max_delete_attempts):
            try:
                if os.path.exists(output_file):
                    os.remove(output_file)
                    print("Temporäre Audiodatei erfolgreich gelöscht")
                break
            except PermissionError:
                if attempt < max_delete_attempts - 1:
                    print(f"Löschversuch {attempt + 1} fehlgeschlagen, warte...")
                    await asyncio.sleep(0.3)
                else:
                    print("Konnte temporäre Audiodatei nicht löschen - wird beim nächsten Start überschrieben")
            except Exception as e:
                print(f"Fehler beim Löschen der Audiodatei: {e}")
                break

    except Exception as e:
        print(f"Fehler bei der Sprachausgabe: {e}")


async def spotify_pause():
    # Setze das Flag, dass ein Musik-Tool verwendet wurde
    global music_tool_used_flag
    music_tool_used_flag = True
    try:
        await asyncio.get_event_loop().run_in_executor(None,
            lambda: sp.pause_playback())
        print("Wiedergabe pausiert")
    except Exception as e:
        print(f"Fehler beim Pausieren: {e}")

async def create_emmas_playlist():
    """Erstellt eine neue 'Lunas Songs' Playlist oder gibt die existierende zurück"""
    try:
        # Hole Benutzer-ID
        user_id = sp.current_user()['id']
        
        # Suche nach existierender Playlist
        playlists = sp.current_user_playlists()
        for playlist in playlists['items']:
            if playlist['name'] == "Lunas Songs" and playlist['owner']['id'] == user_id:
                return playlist['id']
        
        # Erstelle neue Playlist wenn keine existiert
        playlist = sp.user_playlist_create(user_id, "Lunas Songs", public=False, 
                                       description="Das ist Lunas Playlist für die Musikwiedergabe.")
        return playlist['id']
    except Exception as e:
        print(f"Fehler beim Erstellen/Finden der Playlist: {e}")
        return None

async def clear_emmas_playlist(playlist_id):
    """Leert die 'Lunas Songs' Playlist mit verbesserter Fehlerbehandlung"""
    global playlist_session_context
    
    # Prüfe, ob die Playlist bereits geleert wurde (entweder im Mikrofon-Kontext oder allgemein)
    if playlist_session_context.get("playlist_already_cleared", False):
        print("[Playlist-Leerung] übersprungen – bereits erledigt")
        return
    
    try:
        if playlist_id:
            print("[Playlist] Starte API-Call zum Leeren der Playlist")
            # Füge Wartezeit zwischen API-Aufrufen ein
            await asyncio.sleep(1)
            
            # Hole aktuelle Tracks
            current_tracks = sp.playlist_tracks(playlist_id)
            if current_tracks and current_tracks['items']:
                track_uris = [item['track']['uri'] for item in current_tracks['items'] if item['track']]
                
                # Lösche in kleineren Batches (50 statt 100)
                batch_size = 50
                for i in range(0, len(track_uris), batch_size):
                    try:
                        batch = track_uris[i:i+batch_size]
                        sp.playlist_remove_all_occurrences_of_items(playlist_id, batch)
                        # Wichtig: Warte zwischen den Batches
                        await asyncio.sleep(2)
                    except Exception as batch_error:
                        print(f"Fehler beim Löschen von Batch {i//batch_size + 1}: {batch_error}")
                        # Längere Wartezeit bei Fehler
                        await asyncio.sleep(1)
                        continue
                        
                print("[Playlist] API-Call zum Leeren abgeschlossen")
            else:
                print("[Playlist] Playlist bereits leer")
    except Exception as e:
        print(f"Fehler beim Leeren der Playlist: {e}")

async def add_tracks_to_playlist(playlist_id, track_uris):
    """Fügt Tracks zur Playlist hinzu"""
    try:
        if playlist_id and track_uris:
            sp.playlist_add_items(playlist_id, track_uris)
    except Exception as e:
        print(f"Fehler beim Hinzufügen der Tracks zur Playlist: {e}")

async def clear_and_add_to_playlist(playlist_id, track_uris):
    """
    OPTIMIERT: Leert und befüllt Playlist in EINEM API-Call.
    Verwendet playlist_replace_items statt clear + add.
    """
    try:
        if playlist_id and track_uris:
            print(f"⚡ Playlist wird in einem Schritt ersetzt (clear + add kombiniert)")
            await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: sp.playlist_replace_items(playlist_id, track_uris)
            )
            print(f"✅ Playlist erfolgreich ersetzt mit {len(track_uris)} Track(s)")
            return True
        return False
    except Exception as e:
        print(f"❌ Fehler beim Ersetzen der Playlist: {e}")
        return False

async def save_current_song_to_luna_memorys():
    """
    Speichert den aktuell laufenden Song in die Playlist 'luna memorys'.
    Legt die Playlist an, falls sie nicht existiert. Leert sie NICHT vor dem Hinzufügen.
    Gibt eine Rückmeldung über Erfolg oder Fehler.
    """
    # Setze das Flag, dass ein Musik-Tool verwendet wurde
    global music_tool_used_flag
    music_tool_used_flag = True
    
    try:
        # 1. Aktuellen Song ermitteln
        playback = await asyncio.get_event_loop().run_in_executor(None, lambda: sp.current_playback())
        if not playback or not playback.get('item'):
            return {"success": False, "message": "Kein Song läuft aktuell auf Spotify."}
        track = playback['item']
        track_uri = track['uri']
        track_name = track['name']
        track_artist = ", ".join([artist['name'] for artist in track['artists']])

        # 2. Prüfe, ob Playlist 'luna memorys' existiert
        user_id = sp.current_user()['id']
        playlists = await asyncio.get_event_loop().run_in_executor(
            None, lambda: sp.current_user_playlists(limit=50)
        )
        luna_playlist = None
        for pl in playlists['items']:
            if pl['name'].lower() == "luna memorys" and pl['owner']['id'] == user_id:
                luna_playlist = pl
                break
        # 3. Falls nicht vorhanden, erstelle sie
        if not luna_playlist:
            luna_playlist = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: sp.user_playlist_create(
                    user_id,
                    "Luna Memorys",
                    public=False,
                    description="Playlist für gespeicherte Luna-Songs."
                )
            )
        playlist_id = luna_playlist['id']

        # 4. Füge Song zur Playlist hinzu
        await asyncio.get_event_loop().run_in_executor(
            None, lambda: sp.playlist_add_items(playlist_id, [track_uri])
        )
        return {"success": True, "message": f"'{track_name}' von {track_artist} wurde zu 'luna memorys' hinzugefügt."}
    except Exception as e:
        return {"success": False, "message": f"Fehler beim Speichern des Songs: {e}"}
def load_song_nicknames():
    """
    Lädt die gespeicherten Song-Spitznamen aus der JSON-Datei.
    
    Returns:
        dict: Dictionary mit Spitznamen als Schlüssel und Song-Informationen als Werte
    """
    try:
        if os.path.exists(SONG_NICKNAMES_FILE):
            with open(SONG_NICKNAMES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    except Exception as e:
        print(f"Fehler beim Laden der Song-Spitznamen: {e}")
        return {}


def save_song_nickname_to_json(nickname, song_id, song_name, artist_name):
    """
    Speichert einen Song-Spitznamen in der JSON-Datei.
    
    Args:
        nickname (str): Der Spitzname für den Song
        song_id (str): Die Spotify-ID des Songs
        song_name (str): Der Name des Songs
        artist_name (str): Der Name des Künstlers
        
    Returns:
        dict: Ergebnis der Operation
    """
    try:
        # Lade vorhandene Spitznamen
        nicknames = load_song_nicknames()
        
        # Füge neuen Spitznamen hinzu oder überschreibe vorhandenen
        nicknames[nickname] = {
            "id": song_id,
            "name": song_name,
            "artist": artist_name
        }
        
        # Speichere zurück in die Datei
        with open(SONG_NICKNAMES_FILE, 'w', encoding='utf-8') as f:
            json.dump(nicknames, f, ensure_ascii=False, indent=2)
        
        return {"success": True, "message": f"Spitzname '{nickname}' erfolgreich gespeichert"}
    
    except Exception as e:
        print(f"Fehler beim Speichern des Song-Spitznamens: {e}")
        return {"success": False, "error": str(e)}


def get_song_by_nickname(nickname):
    """
    Sucht einen Song anhand seines Spitznamens.
    
    Args:
        nickname (str): Der Spitzname des gesuchten Songs
        
    Returns:
        dict: Song-Informationen oder None, wenn nicht gefunden
    """
    try:
        nicknames = load_song_nicknames()
        nickname_lower = nickname.lower()
        
        # Direkte Suche nach dem exakten Spitznamen
        if nickname in nicknames:
            return nicknames[nickname]
            
        # Suche nach ähnlichen Spitznamen (case-insensitive)
        for nick, song_info in nicknames.items():
            if nick.lower() == nickname_lower:
                return song_info
                
        # Teilweise Übereinstimmungen prüfen
        matching_nicknames = []
        for nick, song_info in nicknames.items():
            if nickname_lower in nick.lower():
                matching_nicknames.append((nick, song_info))
                
        # Wenn es genau eine teilweise Übereinstimmung gibt, verwende diese
        if len(matching_nicknames) == 1:
            return matching_nicknames[0][1]
            
        # Wenn es mehrere gibt, gib None zurück
        return None
    
    except Exception as e:
        print(f"Fehler beim Suchen des Songs nach Spitzname: {e}")
        return None


async def play_song_by_nickname(nickname, via_telegram=False):
    """
    Spielt einen Song anhand seines Spitznamens ab.
    
    Args:
        nickname (str): Der Spitzname des abzuspielenden Songs
        via_telegram (bool): True wenn der Befehl über Telegram kam
        
    Returns:
        dict: Ergebnis der Operation
    """
    try:
        # Suche nach dem Song anhand des Spitznamens
        song_info = get_song_by_nickname(nickname)
        
        if not song_info:
            return {
                "success": False,
                "message": f"Ich konnte keinen Song mit dem Spitznamen '{nickname}' finden."
            }
        
        # Extrahiere Song- und Künstlerinformationen
        song_name = song_info.get('name')
        artist_name = song_info.get('artist')
        
        if not song_name or not artist_name:
            return {
                "success": False,
                "message": f"Die gespeicherten Informationen für '{nickname}' sind unvollständig."
            }
        
        # Spiele den Song ab
        if via_telegram:
            result = await play_song_via_telegram(song_name, artist_name)
        else:
            result = await play_song_via_microphone(song_name, artist_name)
        
        if result and isinstance(result, dict) and result.get('success') == False:
            return result
        
        return {
            "success": True,
            "message": f"Ich spiele jetzt '{song_name}' von {artist_name} für dich.",
            "song_name": song_name,
            "artist_name": artist_name
        }
    
    except Exception as e:
        print(f"Fehler beim Abspielen des Songs mit Spitznamen: {e}")
        return {
            "success": False,
            "message": f"Beim Abspielen des Songs ist ein Fehler aufgetreten: {str(e)}"
        }



async def get_latest_artist_track(artist_name):
    """
    Holt den neuesten Song eines Künstlers von Spotify.
    
    Args:
        artist_name (str): Name des Künstlers
        
    Returns:
        dict: Informationen zum neuesten Track oder Fehler
    """
    try:
        # Stelle sicher, dass ein Spotify-Client existiert
        if not sp:
            reload_spotify_client()
        
        # Suche nach dem Künstler
        search_results = sp.search(q=f'artist:{artist_name}', type='artist', limit=1)
        
        if not search_results['artists']['items']:
            return {"error": f"Künstler '{artist_name}' nicht gefunden"}
        
        artist_id = search_results['artists']['items'][0]['id']
        artist_name = search_results['artists']['items'][0]['name']  # Korrekter Name vom Spotify
        
        # Hole die neuesten Alben des Künstlers
        albums = sp.artist_albums(artist_id, album_type='album,single', limit=5)
        
        if not albums['items']:
            return {"error": f"Keine Alben für '{artist_name}' gefunden"}
        
        # Sortiere Alben nach Veröffentlichungsdatum (neueste zuerst)
        sorted_albums = sorted(albums['items'], key=lambda x: x.get('release_date', ''), reverse=True)
        
        # Hole Tracks vom neuesten Album
        if sorted_albums:
            newest_album = sorted_albums[0]
            album_tracks = sp.album_tracks(newest_album['id'])
            
            if album_tracks['items']:
                newest_track = album_tracks['items'][0]
                return {
                    "success": True,
                    "track": {
                        "name": newest_track['name'],
                        "artist": artist_name,
                        "album": newest_album['name'],
                        "release_date": newest_album['release_date'],
                        "uri": newest_track['uri'],
                        "preview_url": newest_track.get('preview_url'),
                        "explicit": newest_track.get('explicit', False)
                    }
                }
        
        # Alternative: Direkte Suche nach Tracks des Künstlers
        tracks = sp.search(q=f'artist:{artist_name}', type='track', limit=50)
        
        if not tracks['tracks']['items']:
            return {"error": f"Keine Tracks für '{artist_name}' gefunden"}
        
        # Sortiere nach Datum (falls vorhanden) oder nach Popularität
        sorted_tracks = sorted(tracks['tracks']['items'], 
                              key=lambda x: (x.get('album', {}).get('release_date', '0'), x.get('popularity', 0)), 
                              reverse=True)
        
        newest_track = sorted_tracks[0]
        return {
            "success": True,
            "track": {
                "name": newest_track['name'],
                "artist": newest_track['artists'][0]['name'],
                "album": newest_track['album']['name'],
                "release_date": newest_track['album'].get('release_date', 'Unbekannt'),
                "uri": newest_track['uri'],
                "preview_url": newest_track.get('preview_url'),
                "explicit": newest_track.get('explicit', False)
            }
        }
        
    except Exception as e:
        print(f"Fehler beim Abrufen des neuesten Songs: {e}")
        return {"error": f"Fehler beim Abrufen des neuesten Songs: {str(e)}"}

async def play_song_handler(song_name, artist_name, update=None):
    """Handler für den Befehl zum Abspielen eines Songs"""
    try:
        # Prüfe ob die Anfrage von Telegram kommt
        via_telegram = update is not None
        
        result = await play_spotify_track(song_name, artist_name, via_telegram=via_telegram)
        
        if isinstance(result, str) and "Sorry" in result:
            return {
                "success": False,
                "error": result
            }
            
        if result:
            # Aktualisiere current_track_info nach erfolgreicher Wiedergabe
            global current_track_info
            current_track_info = {"track_name": song_name, "artist_name": artist_name}
            print(f"Current track info updated: {current_track_info}")
            
            # Ausführlichere Nachricht für Telegram-Anfragen
            if via_telegram:
                message = f"Ich spiele jetzt '{song_name}' von {artist_name} für dich ab. Viel Spaß beim Hören!"
            else:
                message = f"Ich spiele jetzt {song_name} von {artist_name}."
                
            return {
                "success": True,
                "message": message,
                "track": {
                    "name": song_name,
                    "artist": artist_name,
                    "id": None  # Optional: Track-ID hinzufügen wenn verfügbar
                }
            }
        else:
            return {
                "success": False,
                "error": "Lied konnte nicht gefunden oder abgespielt werden"
            }
            
    except Exception as e:
        print(f"Fehler in play_song_handler: {e}")
        return {
            "success": False,
            "error": str(e)
        }

async def get_track_recommendations(track_id, limit=5):
    """Holt Empfehlungen basierend auf einem Track"""
    try:
        # Hole Top-Artists und Top-Tracks des Users als zusätzliche Seeds
        top_artists = sp.current_user_top_artists(limit=2)
        artist_seeds = [artist['id'] for artist in top_artists['items']]
        
        top_tracks = sp.current_user_top_tracks(limit=2)
        track_seeds = [track['id'] for track in top_tracks['items']]
        
        # Füge den aktuellen Track als Seed hinzu
        if track_id not in track_seeds:
            track_seeds.append(track_id)
        
        # Hole Empfehlungen
        recommendations = sp.recommendations(
            seed_tracks=track_seeds[:3],
            seed_artists=artist_seeds[:2],
            limit=limit
        )
        
        # Filtere Hörspiele und Hörbücher
        filtered_tracks = []
        for track in recommendations['tracks']:
            artist_id = track['artists'][0]['id']
            artist = sp.artist(artist_id)
            artist_genres = [genre.lower() for genre in artist['genres']]
            track_name = track['name'].lower()
            album_name = track['album']['name'].lower()
            
            if not any(keyword in track_name or keyword in album_name or 
                      keyword in artist_genres for keyword in 
                      ['hörspiel', 'audiobook', 'hörbuch', 'spoken word']):
                filtered_tracks.append(track)
            
            if len(filtered_tracks) >= limit:
                break
                
        return filtered_tracks[:limit]
    except Exception as e:
        print(f"Fehler beim Holen der Empfehlungen: {e}")
        return []

async def play_spotify_track_with_recommendations(song_name, artist_name, device_id=None):
    try:
        # Erstelle eine eigene Playlist statt eine vordefinierte zu verwenden
        playlist_id = await create_emmas_playlist()
        print(f"Verwende Playlist-ID: {playlist_id}")
        
        # Überprüfe Playlist-Zugriff und andere vorhandene Logik...
        
        # Suche nach dem Song
        query = f"track:{song_name} artist:{artist_name}"
        results = await asyncio.get_event_loop().run_in_executor(None,
            lambda: sp.search(q=query, limit=1, type='track'))
            
        if not results['tracks']['items']:
            return None, None

        track = results['tracks']['items'][0]
        
        # Füge neuen Track hinzu mit Fehlerprüfung
        try:
            await asyncio.get_event_loop().run_in_executor(None,
                lambda: sp.playlist_add_items(playlist_id, [track['uri']]))
            print(f"Neuer Track hinzugefügt: {track['name']}")
        except Exception as e:
            print(f"Fehler beim Hinzufügen des neuen Tracks: {e}")
            return None, None

        # Hole Geräte-ID nur, wenn keine übergeben wurde
        if device_id is None:
            device_id, _ = await asyncio.get_event_loop().run_in_executor(None,
                lambda: get_active_device_id(allow_default=True))
        
        if device_id:
            # Wake-device ping vor Retry-Schleife (mit Optimierung)
            # Prüfe erst, ob das Gerät bereits aktiv ist
            current_playback = await asyncio.get_event_loop().run_in_executor(
                None, lambda: sp.current_playback()
            )
            
            current_active_device_id = None
            if current_playback and current_playback.get('device'):
                current_active_device_id = current_playback['device']['id']
            
            if current_active_device_id != device_id:
                print(f"[Wake] (play_spotify_track_with_recommendations) Aktiviere Gerät {device_id}")
                await wake_device(device_id)
            else:
                print(f"[Wake] (play_spotify_track_with_recommendations) Skipped wake, device already active")
            
            MAX_RETRIES = 3
            for attempt in range(MAX_RETRIES):
                try:
                    await asyncio.get_event_loop().run_in_executor(None,
                        lambda: sp.start_playback(device_id=device_id, context_uri=f"spotify:playlist:{playlist_id}"))
                    if attempt == 0:
                        print("Wiedergabe erfolgreich beim ersten Versuch!")
                    else:
                        print(f"Wiedergabe erfolgreich beim {attempt+1}. Versuch!")
                    break
                except Exception as e:
                    print(f"[{attempt+1}] Playback-Fehler: {e}")
                    if attempt == MAX_RETRIES - 1:
                        print(f"Fehler beim Starten der Wiedergabe nach {MAX_RETRIES} Versuchen: {e}")
                        return None, None

        return track, None
        
    except Exception as e:
        print(f"Allgemeiner Fehler: {e}")
        return None, None


def get_current_volume():
    """
    Ruft die aktuelle Lautstärke des aktiven Spotify-Geräts ab.
    Gibt 0 zurück, wenn kein Gerät gefunden wird.
    """
    try:
        playback = sp.current_playback()
        if playback and playback.get("device"):
            return playback["device"].get("volume_percent", 0)
        return 0
    except Exception as e:
        print(f"Fehler beim Abrufen der Lautstärke: {e}")
        return 0

async def set_spotify_volume(volume_percent):
    """
    Setzt die Spotify-Lautstärke auf den angegebenen Prozentwert.
    Wird ein HTTP-Fehler mit "VOLUME_CONTROL_DISALLOW" festgestellt,
    gibt die Funktion direkt eine Fehlermeldung zurück.
    """
    try:
        # Sicherstellen, dass wir einen Event-Loop haben
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            # Wenn kein Event-Loop im aktuellen Thread existiert, erstelle einen neuen
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
        device_id, _ = await loop.run_in_executor(None, get_active_device_id)
        if device_id:
            # Versuche, die Lautstärke zu setzen
            await loop.run_in_executor(
                None,
                lambda: sp.volume(volume_percent, device_id=device_id)
            )
            print(f"Lautstärke auf {volume_percent}% gesetzt.")
            return f"Ich habe die Lautstärke auf {volume_percent}% gesetzt."
        else:
            error_message = "Sorry, dein Gerät erlaubt es mir nicht die Lautstärke einzustellen."
            print(error_message)
            return error_message
    except Exception as e:
        error_str = str(e)
        print(f"Fehler beim Setzen der Lautstärke: {error_str}")
        if "VOLUME_CONTROL_DISALLOW" in error_str:
            return "Sorry, dein Gerät erlaubt es mir nicht die Lautstärke einzustellen."
        else:
            return "Fehler beim Setzen der Lautstärke."



async def spotify_play():
    MAX_RETRIES = 3
    for attempt in range(MAX_RETRIES):
        try:
            await asyncio.get_event_loop().run_in_executor(None,
                lambda: sp.start_playback())
            if attempt == 0:
                print("Wiedergabe fortgesetzt beim ersten Versuch!")
            else:
                print(f"Wiedergabe fortgesetzt beim {attempt+1}. Versuch!")
            break
        except Exception as e:
            print(f"[{attempt+1}] Playback-Fehler: {e}")
            if attempt == MAX_RETRIES - 1:
                print(f"Fehler beim Fortsetzen nach {MAX_RETRIES} Versuchen: {e}")


async def open_website(website_name):
    """Öffnet eine Website im Standardbrowser"""
    try:
        url = f"https://{website_name}"
        await asyncio.get_event_loop().run_in_executor(None,
            lambda: webbrowser.open(url))
        print(f"Website geöffnet: {url}")
    except Exception as e:
        print(f"Fehler beim Öffnen der Website: {e}")


def create_reminder(title, message, datetime_str):
    """Erstellt eine neue Erinnerung"""
    try:
        reminder = {
            "title": title,
            "message": message,
            "datetime": datetime_str
        }
        reminders = []
        if os.path.exists('reminders.json'):
            with open('reminders.json', 'r') as f:
                reminders = json.load(f)
        reminders.append(reminder)
        with open('reminders.json', 'w') as f:
            json.dump(reminders, f, indent=4)
        return f"Erinnerung erstellt: {title} für {datetime_str}"
    except Exception as e:
        return f"Fehler beim Erstellen der Erinnerung: {e}"


def list_reminders():
    """Listet alle gespeicherten Erinnerungen auf"""
    try:
        if os.path.exists('reminders.json'):
            with open('reminders.json', 'r') as f:
                reminders = json.load(f)
            if not reminders:
                return "Keine Erinnerungen vorhanden."
            reminder_list = []
            for reminder in reminders:
                reminder_list.append(
                    f"Titel: {reminder['title']}\n"
                    f"Zeitpunkt: {reminder['datetime']}\n"
                    f"Nachricht: {reminder['message']}\n"
                )
            return "\n".join(reminder_list)
        else:
            return "Keine Erinnerungen vorhanden."
    except Exception as e:
        return f"Fehler beim Abrufen der Erinnerungen: {e}"


def get_active_device_id(allow_default=True):
    try:
        devices = sp.devices()
        device_list = devices.get('devices', [])
        if not device_list:
            raise Exception("Kein Spotify-Gerät gefunden")

        # Suche nach einem aktiven Gerät
        active_devices = [d for d in device_list if d.get('is_active')]
        if active_devices:
            return active_devices[0]['id'], active_devices[0]['name']

        # Wenn kein aktives Gerät gefunden wurde und Default erlaubt ist:
        if allow_default:
            default_device_name = CONFIG.get('DEFAULT_DEVICE_NAME')
            if default_device_name:
                for d in device_list:
                    if d['name'].lower() == default_device_name.lower():
                        return d['id'], d['name']
            # Falls auch kein Standardgerät vorhanden ist:
            return device_list[0]['id'], device_list[0]['name']

        # Bei allow_default=False kein Gerät zurückgeben
        return None, None
    except Exception as e:
        print(f"Fehler beim Abrufen des aktiven Geräts: {e}")
        return None, None


async def wake_device(device_id: str, delay: float = 2.0) -> None:
    """
    Sendet einen sanften Aufweck-Ping an ein Spotify-Gerät,
    ohne Musik zu starten. Nutzt transfer_playback(force_play=False)
    und wartet `delay` Sekunden, bis das Gerät aktiv ist.
    """
    try:
        await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: sp.transfer_playback(device_id, force_play=False)
        )
        await asyncio.sleep(delay)
        print(f"Wake-Ping an {device_id} gesendet")
    except Exception as e:
        print(f"Wake_device Fehler: {e}")


def wake_device_sync(device_id: str, delay: float = 2.0) -> None:
    """
    Synchrone Version: Sendet einen sanften Aufweck-Ping an ein Spotify-Gerät,
    ohne Musik zu starten. Nutzt transfer_playback(force_play=False)
    und wartet `delay` Sekunden, bis das Gerät aktiv ist.
    """
    try:
        sp.transfer_playback(device_id, force_play=False)
        time.sleep(delay)
        print(f"Wake-Ping an {device_id} gesendet (sync)")
    except Exception as e:
        print(f"Wake_device_sync Fehler: {e}")


async def add_song_to_spotify_queue(song_name, artist_name):
    """Fügt einen Song zur Spotify-Warteschlange hinzu"""
    # Setze das Flag, dass ein Musik-Tool verwendet wurde
    global music_tool_used_flag
    music_tool_used_flag = True
    
    try:
        device_id, _ = await asyncio.get_event_loop().run_in_executor(None, get_active_device_id)
        query = f"track:{song_name} artist:{artist_name}"
        print(f"Spotify-Suchanfrage: {query}")
        results = await asyncio.get_event_loop().run_in_executor(None,
            lambda: sp.search(q=query, limit=1, type='track'))
        if results['tracks']['items']:
            song = results['tracks']['items'][0]
            await asyncio.get_event_loop().run_in_executor(None,
                lambda: sp.add_to_queue(uri=song['uri'], device_id=device_id))
            print(f"Song '{song_name}' von '{artist_name}' zur Warteschlange hinzugefügt")
        else:
            print("Lied nicht gefunden.")
    except Exception as e:
        print(f"Fehler beim Hinzufügen des Liedes zur Warteschlange: {e}")


async def get_device_by_name(device_name):
    """Ermittelt die Spotify-Geräte-ID anhand des Gerätenamens"""
    try:
        devices = await asyncio.get_event_loop().run_in_executor(None,
            lambda: sp.devices())
        
        # Erste Priorität: Aktives Gerät
        active_devices = [d for d in devices['devices'] if d['is_active']]
        if active_devices:
            print("Verwende aktives Gerät:", active_devices[0]['name'])
            return active_devices[0]['id']
        
        # Zweite Priorität: Konfiguriertes Standardgerät
        if device_name:
            # Exakte Übereinstimmung
            for device in devices['devices']:
                if device['name'].lower() == device_name.lower():
                    print("Verwende konfiguriertes Standardgerät:", device['name'])
                    return device['id']
            
            # Teilweise Übereinstimmung
            for device in devices['devices']:
                if device_name.lower() in device['name'].lower():
                    print("Verwende ähnliches Standardgerät:", device['name'])
                    return device['id']
        
        # Dritte Priorität: Erstes verfügbares Gerät
        if devices['devices']:
            print("Verwende erstes verfügbares Gerät:", devices['devices'][0]['name'])
            return devices['devices'][0]['id']
                
        return None
    except Exception as e:
        print(f"Fehler beim Abrufen der Geräte-ID: {e}")
        return None


async def play_spotify_track(song_name, artist_name, via_telegram=False):
    # Setze das Flag, dass ein Musik-Tool verwendet wurde
    global music_tool_used_flag
    music_tool_used_flag = True
    
    try:
        # Geräteprüfung
        if via_telegram:
            # Nur ein aktives Gerät akzeptieren – Fallback nicht verwenden:
            device_id, _ = await asyncio.get_event_loop().run_in_executor(None,
                lambda: get_active_device_id(allow_default=False))
            if not device_id:
                return "Sorry, wenn du mich über Telegram bittest, Musik abzuspielen, brauchst du ein aktives Spotify Wiedergabegerät"
        else:
            # Lokale Befehle: Standardgerät ist erlaubt (Fallback)
            device_id, _ = await asyncio.get_event_loop().run_in_executor(None,
                lambda: get_active_device_id(allow_default=True))
            
        # Song suchen
        query = f"track:{song_name} artist:{artist_name}"
        results = await asyncio.get_event_loop().run_in_executor(None,
            lambda: sp.search(q=query, limit=1, type='track'))
            
        if not results['tracks']['items']:
            return "Lied nicht gefunden"
            
        track = results['tracks']['items'][0]
        track_uri = track['uri']
        
        # Playlist-Management-Funktion nutzen
        playlist_id, success = await manage_luna_playlist(track_uri)
        
        if not success or not playlist_id:
            return "Fehler beim Vorbereiten der Playlist"
            
        # Wiedergabe starten
        await asyncio.sleep(1)  # Kurz warten
        device_id, _ = await asyncio.get_event_loop().run_in_executor(None,
            lambda: get_active_device_id(allow_default=not via_telegram))
            
        if device_id:
            # Wake-device ping vor Retry-Schleife (mit Optimierung)
            # Prüfe erst, ob das Gerät bereits aktiv ist
            current_playback = await asyncio.get_event_loop().run_in_executor(
                None, lambda: sp.current_playback()
            )
            
            current_active_device_id = None
            if current_playback and current_playback.get('device'):
                current_active_device_id = current_playback['device']['id']
            
            if current_active_device_id != device_id:
                print(f"[Wake] (play_spotify_track) Aktiviere Gerät {device_id}")
                await wake_device(device_id)
            else:
                print(f"[Wake] (play_spotify_track) Skipped wake, device already active")
            
            MAX_RETRIES = 3
            for attempt in range(MAX_RETRIES):
                try:
                    await asyncio.get_event_loop().run_in_executor(None,
                        lambda: sp.start_playback(device_id=device_id, context_uri=f"spotify:playlist:{playlist_id}"))
                    if attempt == 0:
                        print("Playback erfolgreich beim ersten Versuch!")
                    else:
                        print(f"Playback erfolgreich beim {attempt+1}. Versuch!")
                    break
                except Exception as e:
                    print(f"[{attempt+1}] Playback-Fehler: {e}")
                    if attempt == MAX_RETRIES - 1:
                        print(f"Fehler beim Starten der Wiedergabe nach {MAX_RETRIES} Versuchen: {e}")
                        return "Fehler beim Starten der Wiedergabe"
                
            return f"Ich spiele jetzt {track['name']} von {track['artists'][0]['name']}."
        else:
            return "Kein aktives Spotify-Gerät gefunden"
            
    except Exception as e:
        print(f"Fehler beim Abspielen: {e}")
        return f"Fehler beim Abspielen: {e}"

async def manage_luna_playlist(song_uri=None):
    """
    Zentrale Funktion zum Management der Lunas Songs Playlist.
    Sucht ALLE Playlists mit dem Namen "Lunas Songs", säubert sie und 
    bereitet eine für die Wiedergabe vor.
    
    Args:
        song_uri: URI des abzuspielenden Songs, oder None zum Leeren
    
    Returns:
        Tuple (playlist_id, erfolgreich)
    """
    try:
        # 1. Hole Benutzer-ID
        user_id = sp.current_user()['id']
        
        # 2. Finde ALLE "Lunas Songs" Playlists
        playlists = await asyncio.get_event_loop().run_in_executor(
            None, lambda: sp.current_user_playlists(limit=50)
        )
        
        luna_playlists = []
        for playlist in playlists['items']:
            if playlist['name'] == "Lunas Songs" and playlist['owner']['id'] == user_id:
                luna_playlists.append(playlist['id'])
        
        # 3. Wenn keine existiert, erstelle eine neue
        if not luna_playlists:
            new_playlist = await asyncio.get_event_loop().run_in_executor(
                None, 
                lambda: sp.user_playlist_create(
                    user_id, 
                    "Lunas Songs", 
                    public=False, 
                    description="Das ist Lunas Playlist für die Musikwiedergabe."
                )
            )
            playlist_id = new_playlist['id']
            luna_playlists = [playlist_id]
        else:
            # Verwende die erste gefundene Playlist als Haupt-Playlist
            playlist_id = luna_playlists[0]
            
            # Lösche überzählige Playlists (außer der ersten)
            for extra_id in luna_playlists[1:]:
                try:
                    await asyncio.get_event_loop().run_in_executor(
                        None, lambda: sp.current_user_unfollow_playlist(extra_id)
                    )
                    print(f"Überflüssige Luna Playlist gelöscht: {extra_id}")
                except Exception as e:
                    print(f"Fehler beim Löschen der überflüssigen Playlist {extra_id}: {e}")
        
        # 4. Leere die Haupt-Playlist mit robuster Methode
        cleared = await clear_playlist_robust(playlist_id)
        if not cleared:
            print("Konnte Playlist nicht leeren, versuche es mit einer neuen Playlist")
            # Wenn Leeren fehlschlägt, erstelle eine komplett neue Playlist
            new_playlist = await asyncio.get_event_loop().run_in_executor(
                None, 
                lambda: sp.user_playlist_create(
                    user_id, 
                    "Lunas Songs", 
                    public=False, 
                    description="Das ist Lunas Playlist für die Musikwiedergabe (neu erstellt)."
                )
            )
            playlist_id = new_playlist['id']
        
        # 5. Song hinzufügen, falls übergeben
        if song_uri and cleared:
            max_attempts = 3
            for attempt in range(max_attempts):
                try:
                    await asyncio.get_event_loop().run_in_executor(
                        None, lambda: sp.playlist_add_items(playlist_id, [song_uri])
                    )
                    
                    # Prüfe, ob der Song wirklich hinzugefügt wurde
                    tracks = await asyncio.get_event_loop().run_in_executor(
                        None, lambda: sp.playlist_items(playlist_id, limit=5)
                    )
                    
                    if tracks and 'items' in tracks and tracks['items']:
                        print("Song erfolgreich zur Playlist hinzugefügt!")
                        return playlist_id, True
                    else:
                        print(f"Song wurde nicht hinzugefügt, Versuch {attempt+1}/{max_attempts}")
                        if attempt < max_attempts - 1:
                            await asyncio.sleep(2)  # Warte zwischen Versuchen
                except Exception as e:
                    print(f"Fehler beim Hinzufügen des Songs (Versuch {attempt+1}): {e}")
                    if attempt < max_attempts - 1:
                        await asyncio.sleep(2)
        
        return playlist_id, cleared
    
    except Exception as e:
        print(f"Fehler im Playlist-Management: {e}")
        return None, False

async def clear_playlist_robust(playlist_id):
    """
    Leert eine Playlist mit robuster Fehlerbehandlung und Verifikation.
    
    Args:
        playlist_id: ID der zu leerenden Playlist
        
    Returns:
        Boolean: True wenn Playlist erfolgreich geleert wurde
    """
    max_attempts = 3
    for attempt in range(max_attempts):
        try:
            # 1. Hole alle Tracks mit Pagination
            all_tracks = []
            results = await asyncio.get_event_loop().run_in_executor(
                None, lambda: sp.playlist_items(
                    playlist_id,
                    fields='items.track.uri,next',
                    limit=100
                )
            )
            
            while results:
                tracks = [item['track']['uri'] for item in results['items'] if item['track']]
                all_tracks.extend(tracks)
                
                if results['next']:
                    results = await asyncio.get_event_loop().run_in_executor(
                        None, lambda: sp.next(results)
                    )
                else:
                    results = None
            
            if not all_tracks:
                print("Playlist ist bereits leer")
                return True
            
            # 2. Lösche in kleineren Batches mit Verifikation
            batch_size = 50  # Spotify API Limit
            for i in range(0, len(all_tracks), batch_size):
                batch = all_tracks[i:i+batch_size]
                
                # Lösche Batch
                await asyncio.get_event_loop().run_in_executor(
                    None, 
                    lambda: sp.playlist_remove_all_occurrences_of_items(playlist_id, batch)
                )
                
                # Wichtig: Warte zwischen den Batches
                await asyncio.sleep(1)
            
            # 3. Prüfe, ob die Playlist wirklich leer ist
            verification = await asyncio.get_event_loop().run_in_executor(
                None, lambda: sp.playlist_items(playlist_id, limit=1)
            )
            
            if not verification['items']:
                print("Playlist erfolgreich geleert!")
                return True
            else:
                print(f"Playlist konnte nicht vollständig geleert werden, Versuch {attempt+1}/{max_attempts}")
                if attempt < max_attempts - 1:
                    await asyncio.sleep(3)  # Längere Wartezeit vor dem nächsten Versuch
        
        except Exception as e:
            print(f"Fehler beim Leeren der Playlist (Versuch {attempt+1}): {e}")
            if attempt < max_attempts - 1:
                await asyncio.sleep(3)
    
    return False




# ----------------------------------------
# FAST-MODE
# ----------------------------------------
async def process_fast_mode(user_prompt):
    """Wenn 'Schnellmodus' aktiv ist."""
    try:
        global fast_mode
        if "schnell aus" in user_prompt.lower():
            fast_mode = False
            await play_fast_mode_sound()
            return "Schnellmodus deaktiviert"

        if "schnellmodus" in user_prompt.lower():
            fast_mode = False
            await play_fast_mode_sound()
            return "Schnellmodus deaktiviert"

        if "schnell Modus" in user_prompt.lower():
            fast_mode = False
            await play_fast_mode_sound()
            return "Schnellmodus deaktiviert"  

        if "spiele" in user_prompt.lower():
            text = user_prompt.lower()
            song_start = text.find("spiele") + 7
            if "von" in text:
                song_end = text.find("von") - 1
                artist_start = text.find("von") + 4
                song_name = text[song_start:song_end].strip()
                artist_name = text[artist_start:].strip()
            else:
                song_name = text[song_start:].strip()
                artist_name = ""

            await play_spotify_track(song_name, artist_name)
            return ""
        else:
            await play_error_sound()
            return ""
    except Exception as e:
        print(f"Fehler im Schnellmodus: {e}")
        return ""

async def play_fast_mode_sound():
    try:
        pygame.mixer.music.load("schnellein.mp3")
        await asyncio.get_event_loop().run_in_executor(None,
            pygame.mixer.music.play)
        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)
    except Exception as e:
        print(f"Fehler beim Abspielen des Schnellmodus-Sounds: {e}")

async def play_error_sound():
    try:
        pygame.mixer.music.load("fehler.mp3")
        await asyncio.get_event_loop().run_in_executor(None,
            pygame.mixer.music.play)
        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)
    except Exception as e:
        print(f"Fehler beim Abspielen des Fehlersounds: {e}")

def load_nightly_settings():
    if os.path.exists(NIGHTLY_CONFIG_FILE):
        try:
            with open(NIGHTLY_CONFIG_FILE, "r", encoding="utf-8") as f:
                nightly_settings.update(json.load(f))
        except Exception as e:
            print(f"Fehler beim Laden von {NIGHTLY_CONFIG_FILE}: {e}")

def save_nightly_settings():
    try:
        with open(NIGHTLY_CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(nightly_settings, f, indent=4)
    except Exception as e:
        print(f"Fehler beim Speichern der Nightly Einstellungen: {e}")

def create_nightly_setup_window():
    """
    Shows a simple GUI to collect WebUntis credentials and wake time.
    Saves them to nightly_settings once the user confirms.
    """
    setup_window = tk.Toplevel()
    setup_window.title("Nightly Setup")

    tk.Label(setup_window, text="WebUntis-Benutzername:").pack()
    user_var = tk.StringVar(value=nightly_settings["webuntis_username"])
    user_entry = tk.Entry(setup_window, textvariable=user_var)
    user_entry.pack()

    tk.Label(setup_window, text="WebUntis-Passwort:").pack()
    pass_var = tk.StringVar(value=nightly_settings["webuntis_password"])
    pass_entry = tk.Entry(setup_window, textvariable=pass_var, show="*")
    pass_entry.pack()

    tk.Label(setup_window, text="Weckzeit Stunden:").pack()
    wake_hours_var = tk.StringVar(value=nightly_settings["wake_before_hours"])
    wake_hours_entry = tk.Entry(setup_window, textvariable=wake_hours_var)
    wake_hours_entry.pack()

    tk.Label(setup_window, text="Weckzeit Minuten:").pack()
    wake_minutes_var = tk.StringVar(value=nightly_settings["wake_before_minutes"])
    wake_minutes_entry = tk.Entry(setup_window, textvariable=wake_minutes_var)
    wake_minutes_entry.pack()

    tk.Label(setup_window, text="Nightly Work Stunde (0-23):").pack()
    work_hour_var = tk.StringVar(value=nightly_settings["nightly_work_hour"])
    work_hour_entry = tk.Entry(setup_window, textvariable=work_hour_var)
    work_hour_entry.pack()

    tk.Label(setup_window, text="Nightly Work Minute (0-59):").pack()
    work_minute_var = tk.StringVar(value=nightly_settings["nightly_work_minute"])
    work_minute_entry = tk.Entry(setup_window, textvariable=work_minute_var)
    work_minute_entry.pack()

    def save_setup():
        nightly_settings["webuntis_username"] = user_var.get()
        nightly_settings["webuntis_password"] = pass_var.get()
        nightly_settings["wake_before_hours"] = int(wake_hours_var.get())
        nightly_settings["wake_before_minutes"] = int(wake_minutes_var.get())
        nightly_settings["nightly_work_hour"] = int(work_hour_var.get())
        nightly_settings["nightly_work_minute"] = int(work_minute_var.get())
        save_nightly_settings()
        setup_window.destroy()
        print("Nightly Einstellungen gespeichert.")

    tk.Button(setup_window, text="Speichern", command=save_setup).pack(pady=10)


def first_time_setup_nightly():
    """
    Opens a GUI for WebUntis credentials if they are not yet set.
    """
    if not nightly_settings["webuntis_username"] or not nightly_settings["webuntis_password"] or not nightly_settings["wake_before_minutes"]:
        create_nightly_setup_window()

async def calculate(expression):
    """
    Berechnet das Ergebnis eines mathematischen Ausdrucks.
    Wird vom calculator-Tool verwendet.
    """
    try:
        # Sicherheitsüberprüfung - nur erlaubte mathematische Operationen
        allowed_chars = set("0123456789+-*/().% ")
        if not all(c in allowed_chars for c in expression):
            return {"error": "Unerlaubte Zeichen im Ausdruck"}
        
        # Sichere Evaluierung des Ausdrucks
        result = eval(expression, {"__builtins__": {}}, {"abs": abs, "round": round})
        
        return {
            "expression": expression,
            "result": result
        }
    except Exception as e:
        return {"error": str(e)}

async def nightly_work(text_to_speech_enabled = False):
    print("==================================================")
    print("Starte Nightly Work um 20:38")
    print("==================================================")
    print("Sende Anfrage ans LLM...")
    try:
        # Zugriff auf globale Variablen
        global chat_history
        
        # Speichere das aktuelle Modell
        original_model = GPT_CONFIG['model']
        text_to_speech_enabled = False
        # Setze das Modell temporär auf "gpt-4o" für den Nightly Mode
        GPT_CONFIG['model'] = "gpt-4o"
        print(f"Modell für Nightly Work auf {GPT_CONFIG['model']} geändert")
        
        # Definiere ein Calculator-Tool nur für Nightly Work
        calculator_tool = {
            "type": "function",
            "function": {
                "name": "calculator",
                "description": "Berechnet mathematische Ausdrücke für die Weckzeitbestimmung. Kann Additionen, Subtraktionen, Multiplikationen, Divisionen und Prozentrechnungen durchführen.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "expression": {"type": "string", "description": "Der zu berechnende mathematische Ausdruck (z.B. '7*60+30' für 7 Stunden und 30 Minuten in Minuten)"}
                    },
                    "required": ["expression"]
                }
            }
        }
        
        # Füge das Save-Memory-Tool für die Selbstreflexion hinzu
        save_memory_tool = {
            "type": "function",
            "function": {
                "name": "saveMemoryItem",
                "description": "Speichert einen wichtigen Gedanken oder eine Erinnerung, die du für später behalten möchtest.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "memory_text": {"type": "string", "description": "Der Text, der als wichtige Erinnerung gespeichert werden soll."}
                    },
                    "required": ["memory_text"]
                }
            }
        }
        
        # Lade den Stundenplan für morgen (nutze Cache wenn möglich)
        global tomorrow_timetable_cache
        tomorrow_plan = tomorrow_timetable_cache if tomorrow_timetable_cache else get_tomorrow_timetable_as_string()
        
        # Vereinfachter Prompt für die Nachtarbeit
        nightly_prompt = (
            f"Ich möchte morgen {nightly_settings['wake_before_minutes']} Minuten vor Schulbeginn geweckt werden. "
            f"Schau bitte auf meinen Stundenplan ({tomorrow_plan}) wann ich Schulbeginn habe. "
            "Wenn ich Entfall habe, weck mich dementsprechend später. "
            "Nutze das Format: 'Ich werde jetzt einen Wecker am DD.MM.YYYY um HH:MM Uhr stellen.'"
        )
        
        # Sende die Anfrage an das LLM mit zusätzlichen Tools
        response, used_tools = await get_chatGPT_answer(nightly_prompt, additional_tools=[calculator_tool, save_memory_tool])
        
        # Stelle das ursprüngliche Modell wieder her
        GPT_CONFIG['model'] = original_model
        print(f"Modell zurückgesetzt auf {GPT_CONFIG['model']}")
        
        # Nightly Mode sendet keine Erinnerungen mehr an Telegram
        # (Das war nervig und wurde entfernt)
        
        if used_tools:
            # Wenn das LLM sein Tool-Call verwendet hat, prüfen wir die tool_calls
            alarm_set = False
            
            # Prüfe, ob response ein String oder ein Objekt mit tool_calls ist
            if hasattr(response, 'tool_calls'):
                tool_calls = response.tool_calls
                if not isinstance(tool_calls, list):
                    tool_calls = [tool_calls]
                     
                for tool_call in tool_calls:
                    if getattr(tool_call.function, "name", "") == "setAlarm":
                        try:
                            # Versuche, die Argumente zu parsen
                            args = json.loads(tool_call.function.arguments) if isinstance(tool_call.function.arguments, str) else tool_call.function.arguments
                        except Exception as ex:
                            print("Fehler beim Parsen der Tool-Argumente:", ex)
                            continue
                        date_str = args.get("date")
                        time_str = args.get("time")
                        try:
                            wecker_datetime = dt.datetime.strptime(f"{date_str} {time_str}", "%d.%m.%Y %H:%M")
                        except Exception as e:
                            print(f"Fehler beim Parsen des Datums/Zeitformats: {e}")
                            continue
                        # Speichere den Wecker in der timer.json
                        save_timer_scheduled(wecker_datetime)
                        diff = (wecker_datetime - dt.datetime.now()).total_seconds()
                        if diff > 0:
                            new_task = asyncio.create_task(countdown_wecker(diff))
                            wecker_tasks.append(new_task)
                            new_task.add_done_callback(lambda t: wecker_tasks.remove(t) if t in wecker_tasks else None)
                            print(f"Wecker wird in {round(diff)} Sekunden ablaufen (Ziel: {wecker_datetime}).")
                            alarm_set = True
                        else:
                            print("Die Weckerzeit liegt in der Vergangenheit, kein Timer gestellt.")
            else:
                # Wenn response ein einfacher String ist
                print("Warning: Die Antwort enthält keine Tool-Calls oder hat ein unerwartetes Format.")
                print("Antwort:", response)
                
            if not alarm_set:
                print("Tool-Call 'setAlarm' wurde nicht erfolgreich ausgeführt.")
        else:
            # Fallback: Wenn kein Tool-Call genutzt wurde, gib die reine Textantwort aus
            response_text = response.content if hasattr(response, "content") else response
            print("Keine Tool-Calls gefunden. Antwort:", response_text)
            
        # Reset the chat history after nightly work
        clear_chat_history = True
        if clear_chat_history:
            chat_history = []
            print("Chat-History wurde nach der nächtlichen Selbstreflexion zurückgesetzt")
            
    except Exception as e:
        print("Fehler bei der Nachtarbeit:", e)
        print("Nightly fehler, bitte manuell wecker stellen")
        import traceback
        traceback.print_exc()
    finally:
        # Stelle sicher, dass das Modell immer zurückgesetzt wird, auch bei Fehlern
        GPT_CONFIG['model'] = original_model
        print(f"Modell nach Nightly Work zurückgesetzt auf {GPT_CONFIG['model']}")

def load_memory():
    try:
        with open('memory.json', 'r') as file:
            memory = json.load(file)
    except FileNotFoundError:
        memory = []
        with open('memory.json', 'w') as file:
            json.dump(memory, file)
    return memory

def save_memory(memory):
    with open('memory.json', 'w') as file:
        json.dump(memory, file)

async def run_nightly_loop():
    """Führt die Nachtarbeit zur konfigurierten Zeit aus"""
    print("Nightly Loop gestartet")
    while True:
        try:
            now = datetime.now()
            target_time = now.replace(
                hour=nightly_settings["nightly_work_hour"],
                minute=nightly_settings["nightly_work_minute"],
                second=0,
                microsecond=0
            )
            
            print(f"Nächste geplante Ausführung: {target_time}")
            
            # Wenn die Zielzeit heute bereits vorbei ist, auf morgen setzen
            if now > target_time:
                target_time = target_time + timedelta(days=1)
                print(f"Zeit heute verpasst, nächste Ausführung morgen: {target_time}")
            
            # Warte bis zur konfigurierten Zeit
            wait_seconds = (target_time - now).total_seconds()
            print(f"Warte {wait_seconds/3600:.2f} Stunden bis zur nächsten Ausführung")
            await asyncio.sleep(wait_seconds)
            
            # Führe Nachtarbeit aus
            print("Starte geplante Nachtarbeit...")
            await nightly_work()
            
            # Warte 5 Minuten bevor der nächste Zyklus beginnt
            await asyncio.sleep(300)
            
        except Exception as e:
            print(f"Fehler im Nightly Loop: {e}")
            import traceback
            traceback.print_exc()
            await asyncio.sleep(300)  # Warte 5 Minuten bei Fehler

async def display_reminders():
    """Zeigt alle Erinnerungen an"""
    reminders_list = await asyncio.get_event_loop().run_in_executor(None, list_reminders)
    print(reminders_list)

async def display_current_device():
    """Zeigt das aktuelle Wiedergabegerät an"""
    try:
        device_id, device_name = await asyncio.get_event_loop().run_in_executor(None, get_active_device_id)
        print(f"Aktuelles Gerät: {device_name}")
    except Exception as e:
        print(f"Fehler beim Abrufen des aktuellen Geräts: {e}")

# Define toggle_nightly_mode at the top level
def toggle_nightly_mode(nightly_mode_var):
    """Toggles the Nightly Mode setting."""
    global nightly_settings
    nightly_settings["nightly_mode"] = nightly_mode_var.get()
    save_nightly_settings()
    if nightly_settings["nightly_mode"]:
        print("Nightly Mode aktiviert.")
    else:
        print("Nightly Mode deaktiviert.")

# ----------------------------------------
# TKINTER-EINSTELLUNGEN
# ----------------------------------------
def create_settings_menu():
    root = tk.Tk()
    root.title("Emma AI Assistant")
    root.geometry("600x800")

    COLORS = {
        'bg_dark': '#1a1a1a',
        'bg_light': '#ffffff',
        'accent1': '#7F3DFF',
        'accent2': '#81C784',
        'text_dark': '#2D2D2D',
        'text_light': '#FFFFFF',
        'error': '#FF4B4B',
        'warning': '#FFB74D',
        'success': '#66BB6A'
    }

    root.configure(bg=COLORS['bg_light'])

    style = ttk.Style()
    style.configure('Header.TLabel', 
                   font=('Segoe UI', 24, 'bold'),
                   background=COLORS['bg_light'],
                   foreground=COLORS['accent1'])

    style.configure('SubHeader.TLabel',
                   font=('Segoe UI', 12),
                   background=COLORS['bg_light'],
                   foreground=COLORS['text_dark'])

    style.configure('Card.TFrame',
                   background=COLORS['bg_light'],
                   relief='solid',
                   borderwidth=1)

    style.configure('Modern.TButton',
                   font=('Segoe UI', 10),
                   padding=10)

    header_frame = ttk.Frame(root, style='Card.TFrame')
    header_frame.pack(fill='x', padx=20, pady=(20,10))

    logo_label = ttk.Label(header_frame, 
                          text="Luna, deine persönliche Assistentin",
                          style='Header.TLabel')
    logo_label.pack(pady=20)

    status_label = ttk.Label(header_frame,
                            text="Intelligenter Sprachassistent",
                            style='SubHeader.TLabel')
    status_label.pack(pady=(0,20))

    # Modus-Auswahl
    mode_card = ttk.LabelFrame(root, text="Betriebsmodus", padding=20)
    mode_card.pack(fill='x', padx=20, pady=10)

    mode_var = tk.IntVar(value=0)
    mode_label = ttk.Label(mode_card, 
                          text="Aktueller Modus: Standard",
                          font=('Segoe UI', 10, 'bold'))
    mode_label.pack()

    def update_mode(value):
        global current_model, fast_mode
        value = int(float(value))
        modes = {
            0: ("Standard", "gpt", False),
            1: ("Internet (Command-A-03-2025)", "cohere", False),
            2: ("Schnell", "gpt", True)
        }
        mode_name, model, is_fast = modes[value]
        mode_label.config(text=f"Aktueller Modus: {mode_name}")
        current_model = model
        fast_mode = is_fast

    mode_slider = ttk.Scale(mode_card, 
                           from_=0, to=2,
                           orient="horizontal",
                           command=update_mode,
                           length=400)
    mode_slider.pack(fill='x', pady=10)

    # Spotify-Karte
    spotify_card = ttk.LabelFrame(root, text="Spotify Integration", padding=20)
    spotify_card.pack(fill='x', padx=20, pady=10)

    device_frame = ttk.Frame(spotify_card)
    device_frame.pack(fill='x', pady=10)

    ttk.Label(device_frame,
             text="Wiedergabegerät:",
             font=('Segoe UI', 10, 'bold')).pack(anchor='w')

    device_var = tk.StringVar()
    device_dropdown = ttk.Combobox(device_frame,
                                 textvariable=device_var,
                                 state="readonly",
                                 width=50)
    device_dropdown.pack(fill='x', pady=(5,0))

    button_frame = ttk.Frame(spotify_card)
    button_frame.pack(fill='x', pady=10)

    def refresh_devices():
        try:
            devices = sp.devices()
            device_list = [f"{d['name']} ({d['type']})" for d in devices['devices']]
            device_dropdown['values'] = device_list
            if CONFIG.get('DEFAULT_DEVICE_NAME'):
                for d in devices['devices']:
                    if d['name'] == CONFIG['DEFAULT_DEVICE_NAME']:
                        device_var.set(f"{d['name']} ({d['type']})")
        except Exception as e:
            messagebox.showerror("Fehler", f"Geräte-Aktualisierung fehlgeschlagen: {e}")

    refresh_btn = ttk.Button(button_frame,
                            text="🔄 Geräte aktualisieren",
                            command=refresh_devices,
                            style='Modern.TButton')
    refresh_btn.pack(side='left', padx=5)
    
    # Add Nightly Mode Switch next to 'Geräte aktualisieren'
    nightly_mode_var = tk.BooleanVar(value=nightly_settings["nightly_mode"])
    
    nightly_check = ttk.Checkbutton(
        button_frame,
        text="Nightly Mode",
        variable=nightly_mode_var,
        command=lambda: toggle_nightly_mode(nightly_mode_var),
        style='Modern.TButton'
    )
    nightly_check.pack(side='left', padx=10)


    login_frame = ttk.Frame(spotify_card)
    login_frame.pack(fill='x', pady=10)

    login_status = tk.StringVar(value="◉ Nicht verbunden")
    status_label = ttk.Label(login_frame,
                            textvariable=login_status,
                            font=('Segoe UI', 10))
    status_label.pack(side='left')

    def toggle_login():
        if "Nicht verbunden" in login_status.get():
            try:
                auth_manager = SpotifyOAuth(
                    client_id=CONFIG['SPOTIFY_CLIENT_ID'],
                    client_secret=CONFIG['SPOTIFY_CLIENT_SECRET'],
                    redirect_uri=CONFIG['SPOTIFY_REDIRECT_URI'],
                    scope='user-read-playback-state user-modify-playback-state'
                )
                auth_manager.get_access_token(as_dict=False)
                login_status.set("✓ Verbunden")
                refresh_devices()
            except Exception as e:
                messagebox.showerror("Login Fehler", str(e))
        else:
            try:
                if os.path.exists(".cache"):
                    os.remove(".cache")
                login_status.set("◉ Nicht verbunden")
                device_dropdown['values'] = []
                device_var.set('')
            except Exception as e:
                messagebox.showerror("Logout Fehler", str(e))

    login_btn = ttk.Button(login_frame,
                          text="Verbinden/Trennen",
                          command=toggle_login,
                          style='Modern.TButton')
    login_btn.pack(side='right')

    def save_settings():
        selected_device = device_var.get()
        if selected_device:
            try:
                # Extrahiere nur den Gerätenamen ohne den Typ in Klammern
                device_name = selected_device.split(" (")[0]
                CONFIG['DEFAULT_DEVICE_NAME'] = device_name
                with open('spotify_config.json', 'w') as f:
                    json.dump({'default_device_name': device_name}, f)
                messagebox.showinfo("Erfolg", "✓ Einstellungen gespeichert")
            except Exception as e:
                messagebox.showerror("Fehler", f"Einstellungen konnten nicht gespeichert werden: {e}")

    save_btn = ttk.Button(root,
                         text="Einstellungen speichern",
                         command=save_settings,
                         style='Modern.TButton')
    save_btn.pack(pady=(0, 20))

    status_bar = ttk.Label(root,
                          text="Luna ist bereit und wartet auf dich",
                          relief=tk.SUNKEN,
                          anchor=tk.W,
                          padding=10)
    status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    refresh_devices()

    # NEU: Ruft first_time_setup_nightly() im Tkinter-Mainloop-Thread auf
    root.after(500, first_time_setup_nightly)

    return root
    

    def toggle_nightly_mode():
        """Toggles the Nightly Mode setting."""
        global nightly_settings
        nightly_settings["nightly_mode"] = nightly_mode_var.get()
        save_nightly_settings()
        if nightly_settings["nightly_mode"]:
            print("Nightly Mode aktiviert.")
            # Add any additional actions when Nightly Mode is activated
        else:
            print("Nightly Mode deaktiviert.")
            # Add any additional actions when Nightly Mode is deactivated

async def process_local_audio_speech_recognition():
    """
    Verarbeitet lokale Audioeingabe mit Google Speech Recognition.
    """
    try:
        # Audioaufnahme via PyAudio
        p = pyaudio.PyAudio()
        stream = p.open(
            format=pyaudio.paFloat32,
            channels=1,
            rate=44100,
            input=True,
            frames_per_buffer=1024
        )

        print("Höre zu (lokales Mikro, Speech Recognition)...")
        frames = []
        
        # ~5 Sekunden Audio aufnehmen
        for _ in range(0, int(44100 / 1024 * 5)):
            data = stream.read(1024)
            frames.append(data)

        stream.stop_stream()
        stream.close()
        p.terminate()

        # Audio in temp WAV speichern
        temp_wav = "temp_recording_local.wav"
        with wave.open(temp_wav, 'wb') as wf:
            wf.writeframes(b''.join(frames))

        # Speech Recognition verwenden
        recognizer = sr.Recognizer()
        transcribed_text = ""

        with sr.AudioFile(temp_wav) as source:
            audio_content = recognizer.record(source)
            try:
                transcribed_text = recognizer.recognize_google(audio_content, language='de-DE')
            except sr.UnknownValueError:
                print("Keine Sprache erkannt")
                await play_error_sound()
                return
            except sr.RequestError as e:
                print(f"Fehler bei der Google Speech Recognition API: {e}")
                await play_error_sound()
                return

        # Temporäre Datei löschen
        if os.path.exists(temp_wav):
            os.remove(temp_wav)

        if not transcribed_text.strip():
            print("Keine Sprache erkannt")
            await play_error_sound()
            return

        print(f"Erkannter Text: {transcribed_text}")

        # Fast Actions oder Weiterverarbeitung
        lower_text = transcribed_text.lower()
        if "pause" in lower_text:
            await spotify_pause()
            await play_command_sound()
            print("Fast Action: Wiedergabe pausiert")
            await process_reminders()
            return

        elif "play" in lower_text or "wiedergabe" in lower_text:
            await spotify_play()
            await play_command_sound()
            print("Fast Action: Wiedergabe fortgesetzt")
            await process_reminders()
            return

        elif "timer löschen" in lower_text:
            success = await delete_all_timers()
            if success:
                await play_command_sound()
                print("Fast Action: Alle Timer gelöscht")
            else:
                await play_error_sound()
                print("Fast Action: Fehler beim Löschen der Timer")
            await process_reminders()
            return
        
        # Normale Verarbeitung mit LLM
        # Deaktiviere temporär TTS, da es in get_chatGPT_answer bereits ausgeführt wird
        global text_to_speech_enabled
        old_tts_state = text_to_speech_enabled
        text_to_speech_enabled = False
        
        try:
            response, used_tools = await get_chatGPT_answer(transcribed_text)
            print("Assistent:", response)

            # Hier ohne Update aufrufen, da lokale Spracheingabe
            # Übergebe nur die Nachricht (response), nicht das ganze Tupel
            action_executed = await process_commands(response[0] if isinstance(response, tuple) else response)
            
            # Nur wenn keine Aktion ausgeführt wurde UND keine Tools verwendet wurden,
            # führe TTS aus (seriell warten)
            if not action_executed and not used_tools:
                # Audio-Ausgabe warten - verhindert Unterbrechung durch andere Sounds
                await convert_text_to_speech(response[0] if isinstance(response, tuple) else response)
        finally:
            # TTS-Status wiederherstellen
            text_to_speech_enabled = old_tts_state

        # Erinnerung prüfen
        if pending_reminders:
            print("Verarbeite fällige Erinnerungen...")
            await process_reminders()

    except Exception as e:
        print(f"Fehler bei der lokalen Spracherkennung: {e}")
        await play_error_sound()
    finally:
        print("\nBereit für neue Eingabe...")

# ----------------------------------------
# Main: Einstiegspunkt
# ----------------------------------------
class NightlyThread(threading.Thread):
    def __init__(self):
        super().__init__()
        self.daemon = True
        self.running = True
        self._stop_event = threading.Event()
        
    def stop(self):
        self.running = False
        self._stop_event.set()
        
    def reload_settings(self):
        """Lädt die Einstellungen neu"""
        load_nightly_settings()
        print("Nightly neu geladen")

        
    def run(self):
        print("Nightly Thread gestartet")
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        async def check_nightly_schedule():
            while self.running:
                try:
                    # Lade aktuelle Einstellungen
                    self.reload_settings()
                    
                    now = datetime.now()
                    target_time = now.replace(
                        hour=nightly_settings["nightly_work_hour"],
                        minute=nightly_settings["nightly_work_minute"],
                        second=0,
                        microsecond=0
                    )
                    
                    # Debug-Ausgabe der Zeit-Einstellungen

                    
                    # Wenn die Zeit heute bereits vorbei ist, auf morgen setzen
                    if now > target_time:
                        target_time = target_time + timedelta(days=1)
                    
                    wait_seconds = (target_time - now).total_seconds()
                    next_run = target_time.strftime("%d.%m.%Y %H:%M")
                    print(f"Nightly: Nächste Ausführung um {next_run} (in {wait_seconds/3600:.1f}h)")
                    
                    # Wenn es Zeit für die Ausführung ist (mit Toleranz zwischen -1 und +2 Minuten)
                    if -60 <= wait_seconds <= 120:  # Zwischen 1 Min vorher und 2 Min nachher
                        if nightly_settings["nightly_mode"]:
                            print("Nightly: Starte Nachtarbeit jetzt...")
                            await nightly_work()
                            # Nach der Ausführung 5 Minuten warten
                            await asyncio.sleep(300)
                            continue
                            
                    # Warte nur 60 Sekunden bis zur nächsten Prüfung
                    await asyncio.sleep(60)  # Prüfe jede Minute
                    
                except Exception as e:
                    print(f"Fehler im Nightly Thread: {e}")
                    import traceback
                    traceback.print_exc()
                    await asyncio.sleep(60)
                    
        loop.run_until_complete(check_nightly_schedule())
        loop.close()

def create_nightly_setup_window():
    setup_window = tk.Toplevel()
    setup_window.title("Nightly Setup")
    setup_window.geometry("400x500")  # Größeres Fenster

    # Erstelle Container für besseres Layout
    main_frame = ttk.Frame(setup_window, padding="10")
    main_frame.pack(fill=tk.BOTH, expand=True)

    # WebUntis Einstellungen
    ttk.Label(main_frame, text="WebUntis Einstellungen", font=('Segoe UI', 12, 'bold')).pack(pady=5)
    
    ttk.Label(main_frame, text="Benutzername:").pack()
    user_var = tk.StringVar(value=nightly_settings["webuntis_username"])
    ttk.Entry(main_frame, textvariable=user_var).pack(fill=tk.X, padx=20, pady=5)

    ttk.Label(main_frame, text="Passwort:").pack()
    pass_var = tk.StringVar(value=nightly_settings["webuntis_password"])
    ttk.Entry(main_frame, textvariable=pass_var, show="*").pack(fill=tk.X, padx=20, pady=5)

    # Weckzeit Einstellungen
    ttk.Label(main_frame, text="Weckzeit-Vorlauf", font=('Segoe UI', 12, 'bold')).pack(pady=5)
    
    wake_frame = ttk.Frame(main_frame)
    wake_frame.pack(fill=tk.X, padx=20, pady=5)
    
    ttk.Label(wake_frame, text="Stunden:").pack(side=tk.LEFT)
    wake_hours_var = tk.StringVar(value=nightly_settings["wake_before_hours"])
    ttk.Entry(wake_frame, textvariable=wake_hours_var, width=5).pack(side=tk.LEFT, padx=5)
    
    ttk.Label(wake_frame, text="Minuten:").pack(side=tk.LEFT)
    wake_minutes_var = tk.StringVar(value=nightly_settings["wake_before_minutes"])
    ttk.Entry(wake_frame, textvariable=wake_minutes_var, width=5).pack(side=tk.LEFT, padx=5)

    # Nightly Work Zeiteinstellung
    ttk.Label(main_frame, text="Nightly Work Ausführungszeit", font=('Segoe UI', 12, 'bold')).pack(pady=5)
    
    time_frame = ttk.Frame(main_frame)
    time_frame.pack(fill=tk.X, padx=20, pady=5)
    
    ttk.Label(time_frame, text="Stunde (0-23):").pack(side=tk.LEFT)
    work_hour_var = tk.StringVar(value=nightly_settings["nightly_work_hour"])
    ttk.Spinbox(time_frame, from_=0, to=23, textvariable=work_hour_var, width=5).pack(side=tk.LEFT, padx=5)
    
    ttk.Label(time_frame, text="Minute (0-59):").pack(side=tk.LEFT)
    work_minute_var = tk.StringVar(value=nightly_settings["nightly_work_minute"])
    ttk.Spinbox(time_frame, from_=0, to=59, textvariable=work_minute_var, width=5).pack(side=tk.LEFT, padx=5)

    # Reflexionszeit Einstellungen
    ttk.Label(main_frame, text="Reflexionszeit", font=('Segoe UI', 12, 'bold')).pack(pady=5)
    
    reflection_frame = ttk.Frame(main_frame)
    reflection_frame.pack(fill=tk.X, padx=20, pady=5)
    
    ttk.Label(reflection_frame, text="Stunde (0-23):").pack(side=tk.LEFT)
    reflection_hour_var = tk.StringVar(value=nightly_settings["reflection_hour"])
    ttk.Spinbox(reflection_frame, from_=0, to=23, textvariable=reflection_hour_var, width=5).pack(side=tk.LEFT, padx=5)
    
    ttk.Label(reflection_frame, text="Minute (0-59):").pack(side=tk.LEFT)
    reflection_minute_var = tk.StringVar(value=nightly_settings["reflection_minute"])
    ttk.Spinbox(reflection_frame, from_=0, to=59, textvariable=reflection_minute_var, width=5).pack(side=tk.LEFT, padx=5)

    def save_setup():
        try:
            # Speichere die Einstellungen
            nightly_settings.update({
                "webuntis_username": user_var.get(),
                "webuntis_password": pass_var.get(),
                "wake_before_hours": int(wake_hours_var.get()),
                "wake_before_minutes": int(wake_minutes_var.get()),
                "nightly_work_hour": int(work_hour_var.get()),
                "nightly_work_minute": int(work_minute_var.get()),
                "reflection_hour": int(reflection_hour_var.get()),
                "reflection_minute": int(reflection_minute_var.get())
            })
            save_nightly_settings()
            setup_window.destroy()
            print("Nightly Einstellungen gespeichert:")
            print(f"Ausführungszeit: {nightly_settings['nightly_work_hour']:02d}:{nightly_settings['nightly_work_minute']:02d}")
            
            messagebox.showinfo("Erfolg", 
                              f"Einstellungen gespeichert!\n"
                              f"Nightly Work wird um {nightly_settings['nightly_work_hour']:02d}:{nightly_settings['nightly_work_minute']:02d} ausgeführt")
            
        except ValueError as e:
            messagebox.showerror("Fehler", "Bitte geben Sie gültige Zahlen ein!")
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Speichern: {str(e)}")

    ttk.Button(main_frame, text="Speichern", command=save_setup).pack(pady=20)

# Modifiziere die main Funktion
async def main():
    """Hauptfunktion zum Starten aller Komponenten"""
    print("Starte Emma...")
    
    # Initialisiere luna_search Modul
    initialize_luna_search()
    
    # Initialisiere Tasks und Threads
    tasks = []
    threads = []
    application = None
    
    try:
        # Stundenplan wird später im Cache-Initialisierungs-Block geladen (Zeile ~8518)

        # Flask-Server in eigenem Thread starten
        def run_flask():
            app.run(port=8888)
        
        flask_thread = threading.Thread(target=run_flask)
        flask_thread.daemon = True
        flask_thread.start()
        threads.append(flask_thread)
        print("Flask-Server für Spotify OAuth gestartet")

        # Initialisiere Spotify
        await load_spotify_config()

        # Initialisiere Timer-System
        print("Initialisiere Timer-System...")
        remove_expired_timer()  # Entferne abgelaufene Timer zuerst
        await resume_timer_if_exists()  # Stelle gespeicherte Timer wieder her
        timer_check_task = asyncio.create_task(check_and_load_timers_periodically())
        tasks.append(timer_check_task)
        print("Timer-System initialisiert")

        # Telegram Bot initialisieren
        global telegram_app
        telegram_app = Application.builder().token(CONFIG['TELEGRAM_TOKEN']).build()
        
        # WebUntis-Status aus Datei laden
        untis_enabled = load_untis_config()
        telegram_app.bot_data["enabled_untis"] = untis_enabled
        print(f"WebUntis-Status beim Start: {'aktiviert' if untis_enabled else 'deaktiviert'}")
        
        # Command Handler zuerst registrieren
        telegram_app.add_handler(CommandHandler("start", handle_default_chat))
        telegram_app.add_handler(CommandHandler("command1", handle_untis_toggle))
        telegram_app.add_handler(CommandHandler("command2", handle_untis_setup))
        telegram_app.add_handler(CommandHandler("command3", handle_nightly_toggle))
        telegram_app.add_handler(CommandHandler("command4", start_spotify_setup))
        telegram_app.add_handler(CommandHandler("command5", handle_reminder_management))
        telegram_app.add_handler(CommandHandler("command6", handle_timer_management))
        telegram_app.add_handler(CommandHandler("command7", handle_thoughts_management))
        telegram_app.add_handler(CommandHandler("command8", handle_device_selection))
        telegram_app.add_handler(CommandHandler("command9", handle_emma_help))
        telegram_app.add_handler(CommandHandler("command10", handle_default_chat))
        
        # Button Handler
        telegram_app.add_handler(CallbackQueryHandler(button_callback))
        
        # MessageHandler für alle anderen Nachrichten zuletzt
        telegram_app.add_handler(MessageHandler(filters.TEXT | filters.VOICE, handle_telegram_message))

        # Telegram Bot starten
        await telegram_app.initialize()
        await telegram_app.start()

        # Starte Polling in separatem Task
        telegram_polling_task = asyncio.create_task(
            telegram_app.updater.start_polling(drop_pending_updates=True)
        )
        tasks.append(telegram_polling_task)
        print("Telegram Bot gestartet")

        print("Hallo Bei Emma!")
        
        # Lade bestehende Erinnerungen direkt beim Start
        load_reminders()
        print("Erinnerungen geladen")
        
        # Starte periodische Überprüfung der Erinnerungen
        reminder_check_task = asyncio.create_task(check_reminders_periodically())
        tasks.append(reminder_check_task)
        print("Periodische Erinnerungsüberprüfung gestartet")
        
        # Homework-System entfernt - verwende Reminders stattdessen
        print("Homework-System deaktiviert - verwende Reminders")
        
        # Starte Nightly Thread
        nightly_thread = NightlyThread()
        nightly_thread.start()
        threads.append(nightly_thread)
        print("Nightly Thread wurde gestartet")

        # Starte Reminder Thread
        reminder_thread = ReminderThread()
        reminder_thread.set_telegram_app(telegram_app)
        reminder_thread.start()
        threads.append(reminder_thread)
        print("Reminder Thread wurde gestartet")

        # Timer-System ist bereits initialisiert, keine doppelte Ladung nötig
        print("Timer-System bereits geladen")

        # Spotify-Konfiguration laden
        try:
            with open('spotify_config.json', 'r') as f:
                spotify_config = json.load(f)
                CONFIG['DEFAULT_DEVICE_NAME'] = spotify_config.get('default_device_name')
        except FileNotFoundError:
            pass
        # Stundenplan für morgen ausgeben
        tomorrow_plan = get_tomorrow_timetable_as_string()
        print("Stundenplan für morgen:")
        print(tomorrow_plan)

        # Mixer initialisieren
        pygame.mixer.init()

        # Einstellungen-Fenster in eigenem Thread starten
        settings_thread = threading.Thread(
            target=lambda: create_settings_menu().mainloop()
        )
        settings_thread.daemon = True
        settings_thread.start()
        threads.append(settings_thread)

        # EINMALIG beim Start: Alle Caches initialisieren
        print("🔄 Initialisiere alle Prompt-Caches...")

        global volume_cache, memory_cache, homework_cache, tomorrow_timetable_cache

        # Spotify Daten
        await fetch_user_top_tracks()
        await fetch_user_recently_played_tracks()

        # Stundenplan
        tomorrow_timetable_cache = get_tomorrow_timetable_as_string()

        # Lautstärke
        try:
            volume_cache = get_current_volume()
        except:
            volume_cache = 0

        # Memory
        try:
            memory_cache = load_memory()
        except:
            memory_cache = []

        # Hausaufgaben-Cache entfernt - verwende Reminders stattdessen
        try:
            print("Hausaufgaben-Cache übersprungen (verwende Reminders)")
        except Exception as e:
            print(f"Fehler beim Cache-Init: {e}")

        print("✅ Alle Prompt-Caches initialisiert!")

        # OPTIMIERT: Periodische Aufgabe zum Aktualisieren ALLER Prompt-Daten
        async def update_all_prompt_data_periodically():
            """
            Aktualisiert periodisch ALLE Daten die im System-Prompt verwendet werden.
            Verhindert blockierende Operationen während der Prompt-Erstellung.
            """
            global last_recently_played_update, tomorrow_timetable_cache
            global volume_cache, memory_cache

            while True:
                try:
                    await asyncio.sleep(300)  # Alle 5 Minuten aktualisieren

                    # 1. Spotify Daten
                    await fetch_user_recently_played_tracks()
                    print("✅ Spotify Recently Played aktualisiert")

                    # Top Tracks nur stündlich
                    if time.time() - last_recently_played_update >= 3600:
                        last_recently_played_update = time.time()
                        await fetch_user_top_tracks()
                        print("✅ Spotify Top Tracks aktualisiert")

                    # 2. Stundenplan
                    tomorrow_timetable_cache = get_tomorrow_timetable_as_string()
                    print("✅ Stundenplan aktualisiert")

                    # 3. Lautstärke
                    try:
                        volume_cache = get_current_volume()
                    except:
                        volume_cache = 0

                    # 4. Memory/Notizen
                    try:
                        memory_cache = load_memory()
                    except:
                        memory_cache = []

                    # 5. Hausaufgaben-Updates entfernt - verwende Reminders stattdessen

                    print("✅ Alle Prompt-Daten aktualisiert")

                except Exception as e:
                    print(f"❌ Fehler beim Update der Prompt-Daten: {e}")
                    await asyncio.sleep(60)  # Bei Fehler 1 Minute warten

        # Tasks erstellen
        tasks.extend([
            asyncio.create_task(update_all_prompt_data_periodically()),
            asyncio.create_task(check_and_load_timers_periodically()),
            asyncio.create_task(continuous_recording()),
            asyncio.create_task(monitor_restart())
        ])
        
        # Warte auf Beendigung oder Fehler
        await asyncio.gather(*tasks)

    except asyncio.CancelledError:
        print("Programm wird beendet...")
    except Exception as e:
        print(f"Fehler im Hauptprogramm: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\nBeende Programm...")
        
        # Zuerst Telegram Bot stoppen
        if telegram_app:
            try:
                print("Stoppe Telegram Bot...")
                # Stoppe zuerst das Polling
                if hasattr(telegram_app.updater, '_running'):
                    telegram_app.updater._running = False
                
                # Warte kurz
                await asyncio.sleep(1)
                
                # Beende dann den Bot
                await telegram_app.stop()
                await telegram_app.shutdown()
                print("Telegram Bot erfolgreich beendet")
            except Exception as e:
                print(f"Fehler beim Beenden des Telegram Bots: {e}")
        
        # Dann Tasks beenden
        print("Beende Tasks...")
        for task in tasks:
            if not task.done():
                task.cancel()
                try:
                    await asyncio.wait_for(task, timeout=2.0)
                except (asyncio.CancelledError, asyncio.TimeoutError):
                    pass
        
        # Threads beenden
        print("Beende Threads...")
        for thread in threads:
            if hasattr(thread, 'stop'):
                thread.stop()
            if hasattr(thread, '_stop_event'):
                thread._stop_event.set()
            
            if thread.is_alive():
                try:
                    thread.join(timeout=2.0)
                except Exception as e:
                    print(f"Fehler beim Beenden eines Threads: {e}")
        
        # Pygame Mixer beenden
        try:
            pygame.mixer.quit()
        except Exception as e:
            print(f"Fehler beim Beenden des Pygame Mixers: {e}")
        
        print("Programm erfolgreich beendet")

async def refresh_spotify_connection():
    """Erneuert das Spotify Access Token wenn nötig"""
    global sp
    try:
        # Versuche das Token zu erneuern
        sp_oauth = SpotifyOAuth(
            client_id=CONFIG['SPOTIFY_CLIENT_ID'],
            client_secret=CONFIG['SPOTIFY_CLIENT_SECRET'],
            redirect_uri=CONFIG['SPOTIFY_REDIRECT_URI'],
            scope='user-library-read user-top-read user-modify-playback-state user-read-playback-state user-read-recently-played playlist-modify-public playlist-modify-private'
        )
        token_info = sp_oauth.get_cached_token()
        
        if not token_info or sp_oauth.is_token_expired(token_info):
            if token_info and token_info['refresh_token']:
                print("Erneuere abgelaufenes Spotify Token...")
                token_info = sp_oauth.refresh_access_token(token_info['refresh_token'])
            else:
                print("Hole neues Spotify Token...")
                token_info = sp_oauth.get_access_token(as_dict=True)
                
            sp = spotipy.Spotify(auth=token_info['access_token'])
            print("Spotify Token erfolgreich erneuert")
            
    except Exception as e:
        print(f"Fehler bei der Spotify Token-Erneuerung: {e}")

async def update_default_device_id():
    """Aktualisiert die ID des Standard-Wiedergabegeräts"""
    try:
        if CONFIG.get('DEFAULT_DEVICE_NAME'):
            device_id = await get_device_by_name(CONFIG['DEFAULT_DEVICE_NAME'])
            if device_id:
                print(f"Standard-Gerät ID aktualisiert für: {CONFIG['DEFAULT_DEVICE_NAME']}")
    except Exception as e:
        print(f"Fehler bei der Aktualisierung der Standard-Geräte-ID: {e}")



# DOPPELTE ReminderThread KLASSE ENTFERNT - Siehe Zeile ~9831 für die aktive Version
# Diese Duplikation verursachte Thread-Konflikte und blockierte Antworten

# Nach den anderen globalen Variablen am Anfang der Datei
# ...
user_at_home_status = {}  # Speichert den Status und Timestamp für jeden User
# ...

# Füge diese neue Funktion nach der process_commands_telegram Funktion hinzu
async def check_user_location(update, song_name, artist_name):
    """Überprüft den Standort des Benutzers und spielt Musik ab"""
    try:
        result = await play_spotify_track(song_name, artist_name, via_telegram=True)
        if result:  # Wenn es eine Rückmeldung gibt (z.B. Fehlermeldung oder Erfolgsmeldung)
            await update.message.reply_text(result)
    except Exception as e:
        error_message = f"Fehler bei der Musikwiedergabe: {e}"
        print(error_message)
        await update.message.reply_text(error_message)

async def handle_music_playback(spotify_active, song_name, artist_name):
    """
    Handhabt die Musikwiedergabe basierend auf dem Spotify-Status
    """
    try:
        if spotify_active:
            await play_spotify_track(song_name, artist_name)
        else:
            print("Keine aktive Spotify-Verbindung verfügbar")
    except Exception as e:
        print(f"Fehler bei der Musikwiedergabe: {e}")

# Füge diese neue Callback-Handler-Funktion hinzu
async def button_callback(update: Update, context: CallbackContext):
    """
    Handhabt die Callbacks der Standort-Buttons und Geräteauswahl.
    """
    query = update.callback_query
    chat_id = query.message.chat_id
    
    try:
        # Prüfe ob es sich um eine Geräteauswahl handelt
        if query.data.startswith("device_"):
            await handle_device_selection(update, context)
            return
            
        # Ansonsten ist es ein Standort-Button
        # Hole temporär gespeicherte Liedinfos
        song_name, artist_name = user_at_home_status.get(f"{chat_id}_song", (None, None))
        if not song_name or not artist_name:
            await query.edit_message_text("Entschuldigung, aber die Anfrage ist nicht mehr gültig.")
            return
        
        # Setze Status und Timestamp
        at_home = query.data == "home_yes"
        user_at_home_status[chat_id] = (at_home, time.time())
        
        # Entferne die Buttons
        await query.edit_message_text(f"Alles klar, {'du bist zuhause' if at_home else 'du bist unterwegs'}.")
        
        try:
            # Versuche die Musik abzuspielen
            await handle_music_playback(at_home, song_name, artist_name)
            await query.message.reply_text(f"Spiele jetzt '{song_name}' von {artist_name}")
        except Exception as e:
            error_msg = str(e)
            if "Kein aktives Wiedergabegerät gefunden" in error_msg:
                await query.message.reply_text("Tut mir leid, ich konnte kein aktives Wiedergabegerät finden.")
            else:
                await query.message.reply_text(f"Entschuldigung, es gab einen Fehler: {error_msg}")
                
        # Lösche die temporären Liedinfos
        user_at_home_status.pop(f"{chat_id}_song", None)
        
    except Exception as e:
        await query.message.reply_text(f"Es ist ein Fehler aufgetreten: {e}")

# Neue Keys für den Setup-Status

async def handle_untis_toggle(update: Update, context: CallbackContext):
    """Handler für das Ein-/Ausschalten von WebUntis"""
    try:
        current_status = context.bot_data.get("enabled_untis", False)
        new_status = not current_status
        context.bot_data["enabled_untis"] = new_status
        
        # Status in Datei speichern
        with open('untis_config.json', 'w') as f:
            json.dump({"enabled": new_status}, f)
        
        status_text = "eingeschaltet" if new_status else "ausgeschaltet"
        await update.message.reply_text(f"WebUntis wurde {status_text}.")
        
        # Wenn WebUntis ausgeschaltet wird, auch Nightly Mode deaktivieren
        if not new_status and nightly_settings.get("nightly_mode", False):
            nightly_settings["nightly_mode"] = False
            save_nightly_settings()
            await update.message.reply_text("Nightly Mode wurde automatisch deaktiviert.")
            
    except Exception as e:
        await update.message.reply_text(f"Fehler beim Umschalten von WebUntis: {str(e)}")

async def handle_untis_setup(update: Update, context: CallbackContext):
    """Handler für die WebUntis-Einrichtung"""
    try:
        await update.message.reply_text(
            "Bitte sende mir deine WebUntis-Zugangsdaten im Format:\n"
            "username:dein_username\n"
            "password:dein_passwort"
        )
        context.user_data['expecting_untis_credentials'] = True
    except Exception as e:
        await update.message.reply_text(f"Fehler bei der WebUntis-Einrichtung: {str(e)}")

async def handle_nightly_toggle(update: Update, context: CallbackContext):
    """Handler für das Ein-/Ausschalten des Nightly Mode"""
    try:
        current_status = nightly_settings.get("nightly_mode", False)
        nightly_settings["nightly_mode"] = not current_status
        save_nightly_settings()
        
        status_text = "aktiviert" if nightly_settings["nightly_mode"] else "deaktiviert"
        await update.message.reply_text(f"Nightly Mode wurde {status_text}.")
        
        # Wenn Nightly Mode aktiviert wird, prüfe WebUntis-Status
        if nightly_settings["nightly_mode"] and not context.bot_data.get("enabled_untis", False):
            await update.message.reply_text("Hinweis: WebUntis ist deaktiviert. Aktiviere es mit /command1 für volle Funktionalität.")
            
    except Exception as e:
        await update.message.reply_text(f"Fehler beim Umschalten des Nightly Mode: {str(e)}")

async def start_spotify_setup(update, context):
    """
    Startet das mehrstufige Spotify-Setup.
    """
    # State setzen
    context.user_data["setup"] = SETUP_SPOTIFY
    context.user_data["spotify_step"] = SPOTIFY_STEP_ASK_CLIENT_ID

    instructions = (
        "🎵 Spotify-Verknüpfung (Developer Account erforderlich):\n\n"
        "1️⃣ Gehe auf https://developer.spotify.com/dashboard\n"
        "2️⃣ Melde dich an oder erstelle einen Account\n"
        "3️⃣ Klicke auf 'Create App'\n"
        "4️⃣ Gib einen Namen für deine App ein (z.B. 'Luna Assistant')\n"
        "5️⃣ Füge als Redirect URI ein: http://localhost:8888/callback/\n"
        "6️⃣ Akzeptiere die Nutzungsbedingungen\n"
        "7️⃣ Klicke auf 'Create'\n"
        "8️⃣ In deiner neuen App findest du die 'Client ID'\n\n"
        "Bitte gib mir jetzt deine Client ID ein:"
    )
    print("\nSpotify Setup gestartet.")  # Terminal-Ausgabe
    await update.message.reply_text(instructions)

async def check_spotify_login(update):
    """Überprüft aktiv, ob die Spotify-Anmeldung erfolgreich war"""
    global sp, sp_oauth
    
    for _ in range(12):  # 12 Versuche = 1 Minute Wartezeit
        try:
            # Versuche die Credentials zu laden
            with open("spotify_user_credentials.json", "r") as f:
                spotify_config = json.load(f)
            
            # OAuth-Manager erstellen
            sp_oauth = SpotifyOAuth(
                client_id=spotify_config["client_id"],
                client_secret=spotify_config["client_secret"],
                redirect_uri=spotify_config["redirect_uri"],
                scope="user-read-playback-state user-modify-playback-state user-library-read user-top-read user-read-recently-played",
                open_browser=False
            )
            
            # Prüfe ob ein Token existiert
            token_info = sp_oauth.get_cached_token()
            if token_info:
                # Token gefunden - initialisiere Client
                sp = spotipy.Spotify(auth_manager=sp_oauth)
                
                # Teste die Verbindung
                sp.current_user()
                
                # Hole aktives Gerät
                device_id, device_name = get_active_device_id()
                if device_id:
                    await update.message.reply_text(
                        f"✅ Spotify-Anmeldung erfolgreich!\n"
                        f"Aktives Gerät: {device_name}"
                    )
                else:
                    await update.message.reply_text(
                        "✅ Spotify-Anmeldung erfolgreich!\n"
                        "❗ Kein aktives Gerät gefunden. Bitte öffne Spotify auf einem Gerät."
                    )
                return True
                
        except Exception:
            pass  # Ignoriere Fehler und versuche es weiter
            
        await asyncio.sleep(5)  # Warte 5 Sekunden bis zum nächsten Versuch
    
    # Nach 1 Minute noch kein Erfolg
    await update.message.reply_text(
        "❌ Zeitüberschreitung bei der Spotify-Anmeldung.\n"
        "Bitte stelle sicher, dass du dich bei Spotify angemeldet und die Zugriffe erlaubt hast.\n"
        "Du kannst den Prozess mit command4 neu starten."
    )
    return False

async def process_spotify_setup(update, context):
    """
    Verarbeitet die Eingaben während des Spotify-Setups.
    """
    global sp  # Wichtig: Globale Variable sp
    step = context.user_data.get("spotify_step", SPOTIFY_STEP_NONE)
    user_text = update.message.text.strip()

    # 1) Warten auf Client ID
    if step == SPOTIFY_STEP_ASK_CLIENT_ID:
        # Speichere ClientID
        context.user_data["spotify_client_id"] = user_text
        # Frage nach Client Secret
        context.user_data["spotify_step"] = SPOTIFY_STEP_ASK_CLIENT_SECRET
        await update.message.reply_text(
            "Super! Jetzt noch das Client Secret:\n"
            "1️⃣ Klicke in deiner App auf 'Settings'\n"
            "2️⃣ Scrolle runter zu 'Client Secret'\n"
            "3️⃣ Klicke auf 'View Client Secret'\n"
            "4️⃣ Kopiere das Secret und sende es mir"
        )
        return

    # 2) Warten auf Client Secret
    elif step == SPOTIFY_STEP_ASK_CLIENT_SECRET:
        context.user_data["spotify_client_secret"] = user_text
        
        # Setup fertig => Login-Link generieren
        context.user_data["spotify_step"] = SPOTIFY_STEP_DONE
        
        # Speichere in JSON
        spotify_config = {
            "client_id": context.user_data["spotify_client_id"],
            "client_secret": context.user_data["spotify_client_secret"],
            "redirect_uri": CONFIG['SPOTIFY_REDIRECT_URI']
        }
        with open("spotify_user_credentials.json", "w", encoding="utf-8") as f:
            json.dump(spotify_config, f, indent=4)

        # OAuth-Login-Link erstellen
        login_url = (
            "https://accounts.spotify.com/authorize"
            f"?client_id={spotify_config['client_id']}"
            "&response_type=code"
            f"&redirect_uri={spotify_config['redirect_uri']}"
            "&scope=user-read-playback-state%20user-modify-playback-state%20user-library-read%20user-top-read%20user-read-recently-played%20playlist-modify-public%20playlist-modify-private"
        )

        msg = (
            "🎉 Danke! Deine Zugangsdaten wurden gespeichert.\n\n"
            "Letzter Schritt - Spotify-Anmeldung:\n"
            f"1️⃣ Klicke auf diesen Link: {login_url}\n"
            "2️⃣ Melde dich bei Spotify an und erlaube den Zugriff\n"
            "3️⃣ Warte einen Moment, ich prüfe dann automatisch ob die Anmeldung erfolgreich war\n\n"
            "Sobald die Anmeldung erfolgreich ist, werde ich automatisch das beste verfügbare Gerät für die Wiedergabe nutzen! 🎵"
        )
        await update.message.reply_text(msg)
        
        # Starte die Überprüfung in einem separaten Task
        asyncio.create_task(check_spotify_login(update))
        
        # Reset State
        context.user_data["setup"] = SETUP_NONE
        context.user_data["spotify_step"] = SPOTIFY_STEP_NONE
        return

    else:
        # Fehlerfall
        await update.message.reply_text(
            "❌ Ups, da ist etwas schiefgelaufen.\n"
            "Bitte starte den Prozess mit command4 neu."
        )
        context.user_data["setup"] = SETUP_NONE
        context.user_data["spotify_step"] = SPOTIFY_STEP_NONE



# Funktion zum Laden der WebUntis-Konfiguration beim Start
def load_untis_config() -> bool:
    """
    Lädt den WebUntis-Status aus der Konfigurationsdatei.
    Gibt False zurück, wenn die Datei nicht existiert oder fehlerhaft ist.
    """
    try:
        with open('untis_config.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get("enabled", False)
    except (FileNotFoundError, json.JSONDecodeError):
        return False
    except Exception as e:
        print(f"[load_untis_config] Fehler: {e}")
        return False

def get_tomorrow_timetable_as_string():
    """Gibt den Stundenplan für morgen als String zurück."""
    # Prüfe ob WebUntis aktiviert ist
    if not load_untis_config():
        return "WebUntis ist derzeit deaktiviert. Bitte aktiviere es mit command1."
        
    for attempt in range(3):  # 3 Versuche
        try:
            with Session(
                server='minos.webuntis.com',
                username=nightly_settings["webuntis_username"],
                password=nightly_settings["webuntis_password"],
                school='Otto-Brenner',
                useragent='Emma AI Assistant'
            ).login() as s:
                tomorrow = datetime.now().date() + timedelta(days=1)
                timetable = sorted(
                    s.my_timetable(start=tomorrow, end=tomorrow),
                    key=attrgetter('start')
                )
                
                if not timetable:
                    return "Keine Kurse für morgen gefunden!"
                
                result_lines = [f"Stundenplan für {tomorrow.strftime('%d.%m.%Y')}:"]
                for period in timetable:
                    start_time = period.start.strftime('%H:%M')
                    end_time = period.end.strftime('%H:%M')
                    subject = period.subjects[0].name if period.subjects else 'Kein Fach'
                    room = period.rooms[0].name if period.rooms else 'Kein Raum'
                    status = period.code if hasattr(period, 'code') else 'Normal'

                    line = f"{start_time} - {end_time}: {subject} in {room}"
                    if status != 'Normal':
                        line += f" ({status})"
                    result_lines.append(line)

                return "\n".join(result_lines)
                
        except Exception as e:
            if attempt < 2:  # Bei den ersten 2 Versuchen
                print(f"Verbindungsfehler bei WebUntis, Versuch {attempt+1}/3: {e}")
                time.sleep(2)  # 2 Sekunden warten vor erneutem Versuch
            else:
                print(f"Fehler beim Abrufen des Stundenplans: {e}")
                return "Fehler beim Abrufen des Stundenplans. Bitte versuche es später erneut."

    return "Fehler beim Abrufen des Stundenplans nach 3 Versuchen."

# Flask-App für Spotify OAuth
app = Flask(__name__, template_folder='.')
app.secret_key = os.urandom(24)  # Sicherer Secret Key für die Session

def reload_spotify_client():
    """Lädt den Spotify-Client mit den gespeicherten Credentials neu"""
    global sp, sp_oauth
    try:
        with open("spotify_user_credentials.json", "r") as f:
            spotify_config = json.load(f)
            
        sp_oauth = SpotifyOAuth(
            client_id=spotify_config["client_id"],
            client_secret=spotify_config["client_secret"],
            redirect_uri=CONFIG['SPOTIFY_REDIRECT_URI'],
            scope="user-read-playback-state user-modify-playback-state user-library-read user-top-read user-read-recently-played playlist-modify-public playlist-modify-private",
            open_browser=False
        )
        
        token_info = sp_oauth.get_cached_token()
        if token_info:
            sp = spotipy.Spotify(auth_manager=sp_oauth)
            print("Spotify-Client erfolgreich neu geladen")
            return True
    except Exception as e:
        print(f"Fehler beim Neuladen des Spotify-Clients: {e}")
    return False

# Login-Check-Decorator für geschützte Routen
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session or not session['logged_in']:
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    return redirect('/login')

# Spotify API-Endpunkte für die Steuerelemente
@app.route('/spotify/status', methods=['GET'])
@login_required
def spotify_status():
    try:
        # Aktuellen Spotify-Status abrufen
        playback_result = get_current_spotify_playback()
        current_playback = asyncio.run(playback_result) if inspect.iscoroutine(playback_result) else playback_result
        
        if current_playback and 'item' in current_playback:
            track_info = {
                'name': current_playback['item']['name'],
                'artist': ', '.join([artist['name'] for artist in current_playback['item']['artists']])
            }
            return jsonify({
                'success': True,
                'is_playing': current_playback['is_playing'],
                'track_info': track_info
            })
        else:
            return jsonify({
                'success': True,
                'is_playing': False,
                'track_info': None
            })
    except Exception as e:
        print(f"Fehler beim Abrufen des Spotify-Status: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/spotify/play', methods=['POST'])
@login_required
def spotify_play_endpoint():
    # Spotify-Client neu laden, um sicherzustellen, dass er aktuell ist
    if not reload_spotify_client():
        return jsonify({
            'success': False,
            'error': "Spotify-Client konnte nicht geladen werden"
        })
    
    # Spotify-Wiedergabe fortsetzen mit optimierter Retry-Mechanismus
    MAX_RETRIES = 3
    for attempt in range(MAX_RETRIES):
        try:
            sp.start_playback()
            if attempt == 0:
                print("Spotify-Wiedergabe fortgesetzt beim ersten Versuch!")
            else:
                print(f"Spotify-Wiedergabe fortgesetzt beim {attempt+1}. Versuch!")
            break
        except Exception as e:
            print(f"[{attempt+1}] Playback-Fehler: {e}")
            if attempt == MAX_RETRIES - 1:
                return jsonify({
                    'success': False,
                    'error': f"Fehler beim Starten der Wiedergabe nach {MAX_RETRIES} Versuchen: {e}"
                })
    
    # ...existing code...
    try:
        # Spotify-Client neu laden, um sicherzustellen, dass er aktuell ist
        if not reload_spotify_client():
            return jsonify({
                'success': False,
                'error': "Spotify-Client konnte nicht geladen werden"
            })
        
        # Spotify-Wiedergabe fortsetzen
        sp.start_playback()
        
        # Aktuellen Track abrufen
        playback_result = get_current_spotify_playback()
        current_playback = asyncio.run(playback_result) if inspect.iscoroutine(playback_result) else playback_result
        
        if current_playback and 'item' in current_playback:
            track_info = {
                'name': current_playback['item']['name'],
                'artist': ', '.join([artist['name'] for artist in current_playback['item']['artists']])
            }
            return jsonify({
                'success': True,
                'track_info': track_info
            })
        else:
            return jsonify({
                'success': True,
                'track_info': None
            })
    except Exception as e:
        print(f"Fehler beim Starten der Wiedergabe: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/spotify/pause', methods=['POST'])
@login_required
def spotify_pause_endpoint():
    try:
        # Spotify-Client neu laden, um sicherzustellen, dass er aktuell ist
        if not reload_spotify_client():
            return jsonify({
                'success': False,
                'error': "Spotify-Client konnte nicht geladen werden"
            })
            
        # Spotify-Wiedergabe pausieren
        sp.pause_playback()
        return jsonify({
            'success': True
        })
    except Exception as e:
        print(f"Fehler beim Pausieren der Wiedergabe: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/spotify/next', methods=['POST'])
@login_required
def spotify_next_endpoint():
    try:
        # Spotify-Client neu laden, um sicherzustellen, dass er aktuell ist
        if not reload_spotify_client():
            return jsonify({
                'success': False,
                'error': "Spotify-Client konnte nicht geladen werden"
            })
            
        # Zum nächsten Track springen
        sp.next_track()
        
        # Kurze Pause, um sicherzustellen, dass der nächste Track geladen ist
        time.sleep(0.5)
        
        # Aktuellen Track abrufen
        playback_result = get_current_spotify_playback()
        current_playback = asyncio.run(playback_result) if inspect.iscoroutine(playback_result) else playback_result
        
        if current_playback and 'item' in current_playback:
            track_info = {
                'name': current_playback['item']['name'],
                'artist': ', '.join([artist['name'] for artist in current_playback['item']['artists']])
            }
            return jsonify({
                'success': True,
                'track_info': track_info
            })
        else:
            return jsonify({
                'success': True,
                'track_info': None
            })
    except Exception as e:
        print(f"Fehler beim Wechseln zum nächsten Track: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/spotify/previous', methods=['POST'])
@login_required
def spotify_previous_endpoint():
    try:
        # Spotify-Client neu laden, um sicherzustellen, dass er aktuell ist
        if not reload_spotify_client():
            return jsonify({
                'success': False,
                'error': "Spotify-Client konnte nicht geladen werden"
            })
            
        # Zum vorherigen Track springen
        sp.previous_track()
        
        # Kurze Pause, um sicherzustellen, dass der vorherige Track geladen ist
        time.sleep(0.5)
        
        # Aktuellen Track abrufen
        playback_result = get_current_spotify_playback()
        current_playback = asyncio.run(playback_result) if inspect.iscoroutine(playback_result) else playback_result
        
        if current_playback and 'item' in current_playback:
            track_info = {
                'name': current_playback['item']['name'],
                'artist': ', '.join([artist['name'] for artist in current_playback['item']['artists']])
            }
            return jsonify({
                'success': True,
                'track_info': track_info
            })
        else:
            return jsonify({
                'success': True,
                'track_info': None
            })
    except Exception as e:
        print(f"Fehler beim Wechseln zum vorherigen Track: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route("/callback/")
def spotify_callback():
    """
    Callback-Handler für Spotify OAuth.
    Wird aufgerufen, wenn der User sich bei Spotify eingeloggt hat.
    """
    global sp, sp_oauth
    code = request.args.get("code")
    if not code:
        return "Fehler: Kein Code-Parameter gefunden"

    try:
        # Lade die gespeicherten Credentials
        with open("spotify_user_credentials.json", "r") as f:
            spotify_config = json.load(f)

        # OAuth-Manager mit den Credentials
        sp_oauth = SpotifyOAuth(
            client_id=spotify_config["client_id"],
            client_secret=spotify_config["client_secret"],
            redirect_uri=spotify_config["redirect_uri"],
            scope="user-read-playback-state user-modify-playback-state user-library-read user-top-read user-read-recently-played playlist-modify-public playlist-modify-private",
            open_browser=False
        )

        # Token abrufen und speichern
        token_info = sp_oauth.get_access_token(code, as_dict=True)
        if not token_info:
            return "Fehler: Konnte kein Token abrufen"

        # Spotify-Client initialisieren
        sp = spotipy.Spotify(auth_manager=sp_oauth)
        
        # Token-Info in Konfiguration speichern
        spotify_config.update({
            "access_token": token_info["access_token"],
            "refresh_token": token_info["refresh_token"],
            "expires_at": token_info["expires_at"]
        })
        
        with open("spotify_user_credentials.json", "w") as f:
            json.dump(spotify_config, f, indent=4)

        return """
        <html>
        <body style="text-align: center; font-family: Arial, sans-serif; margin-top: 50px;">
            <h2>🎉 Spotify-Anmeldung erfolgreich!</h2>
            <p>Du kannst dieses Fenster jetzt schließen und zur Telegram-Konversation zurückkehren.</p>
            <script>
                setTimeout(function() {
                    window.close();
                }, 3000);
            </script>
        </body>
        </html>
        """

    except Exception as e:
        error_message = str(e)
        print(f"Fehler im Callback: {error_message}")
        return f"""
        <html>
        <body style="text-align: center; font-family: Arial, sans-serif; margin-top: 50px;">
            <h2>❌ Fehler bei der Spotify-Anmeldung</h2>
            <p>{error_message}</p>
            <p>Bitte versuche es erneut oder starte den Prozess neu.</p>
        </body>
        </html>
        """

@app.route('/calender')
@app.route('/calendar')  # Alternative Schreibweise mit "a"
def calender_public():
    """Rendert die Kalender-Seite ohne Anmeldung."""
    return render_template('luna_calendar.html')

@app.route('/api/album-cover/<track_id>')
def get_album_cover_public(track_id):
    """Holt das Album-Cover für einen Spotify Track."""
    global sp
    try:
        if not sp:
            return jsonify({'error': 'Spotify client not available'}), 500
        
        track = sp.track(track_id)
        if track and 'album' in track and 'images' in track['album'] and len(track['album']['images']) > 0:
            cover_url = track['album']['images'][0]['url']
            return jsonify({'cover_url': cover_url})
        else:
            return jsonify({'error': 'No album cover found'}), 404
    except Exception as e:
        print(f"Error fetching album cover: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/kalender/<filename>')
def serve_calendar_image(filename):
    """Serviert Kalender-Bilder aus dem Kalender Ordner."""
    try:
        import os
        calendar_dir = os.path.join(os.path.dirname(__file__), 'Kalender')
        if os.path.exists(os.path.join(calendar_dir, filename)):
            return send_from_directory(calendar_dir, filename)
        else:
            # Fallback auf Luna-Bild wenn Kalender-Bild nicht existiert
            static_dir = os.path.join(os.path.dirname(__file__), 'static')
            return send_from_directory(static_dir, 'lunabild.jpg')
    except Exception as e:
        print(f"Fehler beim Laden des Kalender-Bildes {filename}: {e}")
        # Fallback auf Luna-Bild
        static_dir = os.path.join(os.path.dirname(__file__), 'static')
        return send_from_directory(static_dir, 'lunabild.jpg')

async def handle_device_selection(update: Update, context: CallbackContext):
    """Handler für command8 - Wiedergabegerät auswählen"""
    await send_device_selection(update)

async def send_device_selection(update):
    """Zeigt die Geräteauswahl-Buttons an"""
    try:
        # Spotify-Client neu laden um aktuelle Geräte zu bekommen
        reload_spotify_client()
        
        # Hole verfügbare Geräte von Spotify
        devices = sp.devices()
        
        if not devices or 'devices' not in devices or not devices['devices']:
            await update.message.reply_text("❌ Keine Wiedergabegeräte gefunden. Stelle sicher, dass Spotify auf mindestens einem Gerät geöffnet ist.")
            return

        keyboard = []
        for device in devices['devices']:
            device_name = device['name']
            device_type = device['type']
            is_active = "✅ " if device['is_active'] else ""
            button_text = f"{is_active}{device_name} ({device_type})"
            keyboard.append([InlineKeyboardButton(button_text, callback_data=f"select_device_{device['id']}")])

        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text("🔊 Wähle dein Wiedergabegerät:", reply_markup=reply_markup)
        
    except Exception as e:
        print(f"Fehler beim Abrufen der Geräte: {e}")
        await update.message.reply_text("❌ Fehler beim Abrufen der Wiedergabegeräte. Bitte versuche es später erneut.")

async def handle_reminder_management(update: Update, context: CallbackContext):
    """Verwaltet die Erinnerungen"""
    try:
        reminders = []
        if os.path.exists(REMINDER_FILE):
            with open(REMINDER_FILE, "r", encoding="utf-8") as f:
                reminders = json.load(f)

        # Lösche abgelaufene Erinnerungen
        current_time = dt.datetime.now()
        active_reminders = []
        
        for reminder in reminders:
            reminder_time = dt.datetime.fromisoformat(reminder["datetime"])
            if reminder_time > current_time:
                active_reminders.append(reminder)
        
        # Speichere aktualisierte Erinnerungen
        with open(REMINDER_FILE, "w", encoding="utf-8") as f:
            json.dump(active_reminders, f, indent=4)
            
        if not active_reminders:
            await update.message.reply_text("Du hast keine aktiven Erinnerungen.")
            return

        # Zeige aktive Erinnerungen
        message = "Deine aktiven Erinnerungen:\n\n"
        for reminder in active_reminders:
            reminder_time = dt.datetime.fromisoformat(reminder["datetime"])
            formatted_time = reminder_time.strftime("%d.%m.%Y %H:%M")
            message += f"📅 {formatted_time}: {reminder['text']}\n"
            
        await update.message.reply_text(message)
        
    except Exception as e:
        logging.error(f"Fehler bei Reminder: {str(e)}")
        await update.message.reply_text("Es gab einen Fehler beim Verarbeiten der Erinnerungen.")

async def handle_timer_management(update: Update, context: CallbackContext):
    """Handler für command6"""
    if not os.path.exists(TIMER_FILE_PATH):
        await update.message.reply_text("Keine aktiven Timer vorhanden.\nNeue Timer kannst du über normale Nachrichten erstellen.")
        return

    with open(TIMER_FILE_PATH, "r", encoding="utf-8") as f:
        timers = json.load(f)
        
    if isinstance(timers, dict):
        timers = timers.get("timers", [])

    if not timers:
        await update.message.reply_text("Keine aktiven Timer vorhanden.\nNeue Timer kannst du über normale Nachrichten erstellen.")
        return

    keyboard = []
    for i, timer in enumerate(timers):
        timer_time = dt.datetime.fromisoformat(timer["timer_datetime"])
        button_text = f"❌ Lösche Timer für {timer_time.strftime('%d.%m.%Y %H:%M')}"
        keyboard.append([InlineKeyboardButton(button_text, callback_data=f"confirm_delete_timer_{i}")])

    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("⏰ Aktive Timer (klicke auf einen Timer zum Löschen):\nNeue Timer kannst du über normale Nachrichten erstellen.", reply_markup=reply_markup)

async def handle_thoughts_management(update: Update, context: CallbackContext):
    """Handler für command7"""
    memory = load_memory()
    
    if not memory:
        await update.message.reply_text("Keine gespeicherten Gedanken vorhanden.\nNeue Gedanken merke ich mir, wenn du sagst 'Merke dir...'")
        return

    keyboard = []
    for i, thought in enumerate(memory):
        button_text = f"❌ Lösche Gedanken: {thought}"
        keyboard.append([InlineKeyboardButton(button_text, callback_data=f"confirm_delete_thought_{i}")])

    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("💭 Gespeicherte Gedanken (klicke auf einen Gedanken zum Löschen):", reply_markup=reply_markup)

async def button_callback(update: Update, context: CallbackContext):
    """Callback Handler für Inline Buttons (Geräteauswahl, Reminder, Timer und Gedanken)"""
    query = update.callback_query
    # Antwort an Telegram, damit "Loading..." beendet wird.
    await query.answer()
    
    try:
        # Geräteauswahl (z. B. via command8)
        if query.data.startswith("select_device_"):
            device_id = query.data.replace("select_device_", "")
            try:
                devices = sp.devices()
                device_name = "Unbekanntes Gerät"
                device_type = "Unbekannt"
                for device in devices.get('devices', []):
                    if device.get('id') == device_id:
                        device_name = device.get('name', device_name)
                        device_type = device.get('type', device_type)
                        break
                try:
                    with open('spotify_config.json', 'r') as f:
                        spotify_config = json.load(f)
                except FileNotFoundError:
                    spotify_config = {}
                spotify_config['default_device_name'] = device_name
                spotify_config['default_device_type'] = device_type
                CONFIG['DEFAULT_DEVICE_NAME'] = device_name
                with open('spotify_config.json', 'w') as f:
                    json.dump(spotify_config, f, indent=4)
                msg = (f"✅ Standard-Wiedergabegerät gesetzt auf: {device_name} ({device_type})\n"
                       "Dieses Gerät wird verwendet, wenn über das Mikrofon Musik abgespielt werden soll und kein aktives Gerät verfügbar ist.")
                await query.edit_message_text(msg)
                print(f"Aktion ausgeführt: {msg}")
            except Exception as e:
                error_msg = "❌ Fehler beim Speichern des Wiedergabegeräts. Bitte versuche es später erneut."
                print(f"Fehler beim Speichern des Wiedergabegeräts: {e}")
                await query.edit_message_text(error_msg)
        
        # Reminder löschen
        elif query.data.startswith("confirm_delete_reminder_"):
            index = int(query.data.split("_")[3])
            reminders = []
            if os.path.exists(REMINDER_FILE):
                with open(REMINDER_FILE, "r", encoding="utf-8") as f:
                    reminders = json.load(f)
            if 0 <= index < len(reminders):
                reminder = reminders[index]
                reminder_time = dt.datetime.fromisoformat(reminder["datetime"])
                keyboard = [[
                    InlineKeyboardButton("✅ Ja, löschen", callback_data=f"delete_reminder_{index}"),
                    InlineKeyboardButton("❌ Nein, behalten", callback_data="cancel_delete")
                ]]
                reply_markup = InlineKeyboardMarkup(keyboard)
                msg = (f"Möchtest du diesen Reminder wirklich löschen?\n\n"
                       f"📝 {reminder['text']}\n"
                       f"🕒 {reminder_time.strftime('%d.%m.%Y %H:%M')}")
                await query.edit_message_text(msg, reply_markup=reply_markup)
                print(f"Bestätigung für Löschen von Reminder angefordert: {msg}")
        
        elif query.data.startswith("delete_reminder_"):
            try:
                index = int(query.data.split("_")[2])
                reminders = []
                if os.path.exists(REMINDER_FILE):
                    with open(REMINDER_FILE, "r", encoding="utf-8") as f:
                        reminders = json.load(f)
                if 0 <= index < len(reminders):
                    deleted_reminder = reminders.pop(index)
                    with open(REMINDER_FILE, "w", encoding="utf-8") as f:
                        json.dump(reminders, f, indent=4)
                    msg = f"✅ Reminder wurde gelöscht:\n{deleted_reminder['text']}"
                    await query.edit_message_text(msg)
                    print(f"Aktion ausgeführt: {msg}")
                else:
                    await query.edit_message_text("❌ Reminder konnte nicht gefunden werden.")
            except Exception as e:
                err = f"❌ Fehler beim Löschen des Reminders: {e}"
                await query.edit_message_text(err)
                print(err)
        
        # Timer löschen
        elif query.data.startswith("confirm_delete_timer_"):
            index = int(query.data.split("_")[3])
            with open(TIMER_FILE_PATH, "r", encoding="utf-8") as f:
                timers = json.load(f)
            if isinstance(timers, dict):
                timers = timers.get("timers", [])
            if 0 <= index < len(timers):
                timer = timers[index]
                timer_time = dt.datetime.fromisoformat(timer["timer_datetime"])
                keyboard = [[
                    InlineKeyboardButton("✅ Ja, löschen", callback_data=f"delete_timer_{index}"),
                    InlineKeyboardButton("❌ Nein, behalten", callback_data="cancel_delete")
                ]]
                reply_markup = InlineKeyboardMarkup(keyboard)
                msg = (f"Möchtest du diesen Timer wirklich löschen?\n\n"
                       f"🕒 Timer für {timer_time.strftime('%d.%m.%Y %H:%M')}")
                await query.edit_message_text(msg, reply_markup=reply_markup)
                print(f"Bestätigung für Löschen von Timer angefordert: {msg}")
        
        elif query.data.startswith("delete_timer_"):
            try:
                index = int(query.data.split("_")[2])
                with open(TIMER_FILE_PATH, "r", encoding="utf-8") as f:
                    timers = json.load(f)
                if isinstance(timers, dict):
                    timers = timers.get("timers", [])
                if 0 <= index < len(timers):
                    deleted_timer = timers.pop(index)
                    with open(TIMER_FILE_PATH, "w", encoding="utf-8") as f:
                        json.dump(timers, f, indent=4)
                    
                    # Laufende Timer-Tasks abbrechen, wenn sie existieren
                    timer_time = dt.datetime.fromisoformat(deleted_timer["timer_datetime"])
                    for task in wecker_tasks.copy():
                        if not task.done():
                            task.cancel()
                            print(f"Laufenden Timer-Task für {timer_time.strftime('%d.%m.%Y %H:%M')} abgebrochen")
                    
                    msg = f"✅ Timer wurde gelöscht:\n{timer_time.strftime('%d.%m.%Y %H:%M')}"
                    await query.edit_message_text(msg)
                    print(f"Aktion ausgeführt: {msg}")
                else:
                    await query.edit_message_text("❌ Timer konnte nicht gefunden werden.")
            except Exception as e:
                err = f"❌ Fehler beim Löschen des Timers: {e}"
                await query.edit_message_text(err)
                print(err)
        
        # Gedanken löschen (z. B. über command7)
        elif query.data.startswith("confirm_delete_thought_"):
            index = int(query.data.split("_")[3])
            memory_list = load_memory()
            if 0 <= index < len(memory_list):
                thought = memory_list[index]
                keyboard = [[
                    InlineKeyboardButton("✅ Ja, löschen", callback_data=f"delete_thought_{index}"),
                    InlineKeyboardButton("❌ Nein, behalten", callback_data="cancel_delete")
                ]]
                reply_markup = InlineKeyboardMarkup(keyboard)
                msg = f"Möchtest du diesen Gedanken wirklich löschen?\n\n💭 {thought}"
                await query.edit_message_text(msg, reply_markup=reply_markup)
                print(f"Bestätigung für Löschen von Gedanken angefordert: {msg}")
        
        elif query.data.startswith("delete_thought_"):
            try:
                index = int(query.data.split("_")[2])
                memory_list = load_memory()
                if 0 <= index < len(memory_list):
                    deleted_thought = memory_list.pop(index)
                    save_memory(memory_list)
                    msg = f"✅ Gedanke wurde gelöscht:\n{deleted_thought}"
                    await query.edit_message_text(msg)
                    print(f"Aktion ausgeführt: {msg}")
                else:
                    await query.edit_message_text("❌ Gedanke konnte nicht gefunden werden.")
            except Exception as e:
                err = f"❌ Fehler beim Löschen des Gedankens: {e}"
                await query.edit_message_text(err)
                print(err)
        
        # Abbruch des Löschvorgangs
        elif query.data == "cancel_delete":
            msg = "❌ Löschen abgebrochen."
            await query.edit_message_text(msg)
            print(f"Aktion ausgeführt: {msg}")
        
        elif query.data.startswith("save_song_"):
            playlist_id = query.data.replace("save_song_", "")
            chat_id = query.message.chat.id
            current_song = pending_song_saves.get(chat_id)
            if not current_song:
                await query.edit_message_text("Keine Song-Information gefunden.")
                return
            try:
                await asyncio.get_event_loop().run_in_executor(None, lambda: sp.playlist_add_items(playlist_id, [current_song["id"]]))
                playlist_info = await asyncio.get_event_loop().run_in_executor(None, lambda: sp.playlist(playlist_id, fields="name"))
                playlist_name = playlist_info.get("name", "Unbekannt")
                confirmation = f"Der Song '{current_song['name']}' von {current_song['artist']} wurde auf die Playlist '{playlist_name}' gepackt."
                await query.edit_message_text(confirmation)
            except Exception as e:
                await query.edit_message_text(f"Fehler beim Hinzufügen des Songs: {e}")
            pending_song_saves.pop(chat_id, None)
            return
        
        # Gedanken aus nächtlicher Reflexion behalten
        elif query.data.startswith("keep_memory_"):
            index = int(query.data.split("_")[2])
            memory_list = load_memory()
            if 0 <= index < len(memory_list):
                kept_thought = memory_list[index]
                msg = f"✅ Gedanke wird behalten:\n{kept_thought}"
                await query.edit_message_text(msg)
                print(f"Aktion ausgeführt: {msg}")
            else:
                await query.edit_message_text("❌ Gedanke konnte nicht gefunden werden.")
        
        else:
            msg = "❌ Unbekannte Aktion."
            await query.edit_message_text(msg)
            print(f"Aktion ausgeführt: {msg}")
    
    except Exception as e:
        err = f"Fehler im Button-Callback: {e}"
        print(err)
        await query.edit_message_text("❌ Ein Fehler ist aufgetreten. Bitte versuche es erneut.")

# In der main Funktion die Handler-Registrierung NACH der Bot-Initialisierung verschieben
def load_devices():
    try:
        with open('authorized_devices.json', 'r') as f:
            return set(json.load(f))
    except FileNotFoundError:
        return set()

def save_devices(devices):
    with open('authorized_devices.json', 'w') as f:
        json.dump(list(devices), f)


async def refresh_spotify_connection():
    """Erneuert das Spotify Access Token wenn nötig"""
    global sp
    try:
        # Versuche das Token zu erneuern
        sp_oauth = SpotifyOAuth(
            client_id=CONFIG['SPOTIFY_CLIENT_ID'],
            client_secret=CONFIG['SPOTIFY_CLIENT_SECRET'],
            redirect_uri=CONFIG['SPOTIFY_REDIRECT_URI'],
            scope='user-library-read user-top-read user-modify-playback-state user-read-playback-state user-read-recently-played playlist-modify-public playlist-modify-private'
        )
        token_info = sp_oauth.get_cached_token()
        
        if not token_info or sp_oauth.is_token_expired(token_info):
            if token_info and token_info['refresh_token']:
                print("Erneuere abgelaufenes Spotify Token...")
                token_info = sp_oauth.refresh_access_token(token_info['refresh_token'])
            else:
                print("Hole neues Spotify Token...")
                token_info = sp_oauth.get_access_token(as_dict=True)
                
            sp = spotipy.Spotify(auth=token_info['access_token'])
            print("Spotify Token erfolgreich erneuert")
            
    except Exception as e:
        print(f"Fehler bei der Spotify Token-Erneuerung: {e}")

async def update_default_device_id():
    """Aktualisiert die ID des Standard-Wiedergabegeräts"""
    try:
        if CONFIG.get('DEFAULT_DEVICE_NAME'):
            device_id = await get_active_device_id(CONFIG['DEFAULT_DEVICE_NAME'])
            if device_id:
                print(f"Standard-Gerät ID aktualisiert für: {CONFIG['DEFAULT_DEVICE_NAME']}")
    except Exception as e:
        print(f"Fehler bei der Aktualisierung der Standard-Geräte-ID: {e}")



# Nach den anderen Thread-Definitionen
class ReminderThread(threading.Thread):
    def __init__(self):
        super().__init__()
        self.daemon = True
        self.running = True
        self._stop_event = threading.Event()
        self.telegram_app = None
        self.loop = None
        self.main_loop = None  # Speichert den Haupt-Event-Loop
        
    def set_telegram_app(self, app):
        """Setzt die Telegram Application für Benachrichtigungen"""
        self.telegram_app = app
        self.main_loop = asyncio.get_event_loop()  # Speichere den Haupt-Loop
        
    async def send_telegram_reminder(self, reminder_text, chat_id):
        """Sendet eine Erinnerung per Telegram"""
        try:
            # Sende die Nachricht im Haupt-Loop
            future = asyncio.run_coroutine_threadsafe(
                self.telegram_app.bot.send_message(
                    chat_id=chat_id,
                    text=f"🔔 Erinnerung: {reminder_text}"
                ),
                self.main_loop
            )
            # Warte auf das Ergebnis
            future.result(timeout=10)
            print(f"Erinnerung per Telegram gesendet an Chat {chat_id}")
        except Exception as e:
            print(f"Fehler beim Senden der Erinnerung: {e}")
            
    def run(self):
        print("Reminder Thread gestartet")
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        
        async def check_reminders():
            while self.running:
                try:
                    reminders = []
                    if os.path.exists(REMINDER_FILE):
                        try:
                            with open(REMINDER_FILE, "r", encoding="utf-8") as f:
                                content = f.read().strip()
                                if content:
                                    reminders = json.loads(content)
                        except Exception as e:
                            print(f"Fehler beim Lesen der Reminder-Datei: {e}")
                            reminders = []
                    
                    now = datetime.now()
                    future_reminders = []
                    
                    for reminder in reminders:
                        try:
                            reminder_time = datetime.fromisoformat(reminder["datetime"])
                            # Wenn die Erinnerung fällig ist
                            if reminder_time <= now:
                                # Sende an den ursprünglichen Chat
                                if "chat_id" in reminder:
                                    # Sende die Erinnerung synchron
                                    await self.loop.run_in_executor(
                                        None,
                                        lambda: asyncio.run_coroutine_threadsafe(
                                            self.telegram_app.bot.send_message(
                                                chat_id=reminder["chat_id"],
                                                text=f"🔔 Erinnerung: {reminder['text']}"
                                            ),
                                            self.main_loop
                                        ).result(timeout=10)
                                    )
                                    print(f"Erinnerung per Telegram gesendet an Chat {reminder['chat_id']}")
                            else:
                                future_reminders.append(reminder)
                        except Exception as e:
                            print(f"Fehler bei Reminder: {e}")
                            continue
                    
                    # Speichere nur zukünftige Erinnerungen
                    with open(REMINDER_FILE, "w", encoding="utf-8") as f:
                        json.dump(future_reminders, f, indent=4)
                        
                    await asyncio.sleep(30)  # Alle 30 Sekunden prüfen
                    
                except Exception as e:
                    print(f"Fehler im Reminder Thread: {e}")
                    await asyncio.sleep(30)
        
        try:
            self.loop.run_until_complete(check_reminders())
        except Exception as e:
            print(f"Fehler im Reminder Loop: {e}")
        finally:
            self.loop.close()

# Nach den anderen globalen Variablen am Anfang der Datei
# ...
user_at_home_status = {}  # Speichert den Status und Timestamp für jeden User
# ...

async def handle_emma_help(update: Update, context: CallbackContext):
    help_text = """🤖 *Luna Befehle Übersicht* 🤖

*Systemeinstellungen:*
/command1 - WebUntis ein-/ausschalten
/command2 - WebUntis einrichten
/command3 - Nightly-Modus ein-/ausschalten
/command4 - Spotify-Konto verknüpfen

*Funktionen:*
/command5 - Erinnerungen verwalten
/command6 - Wecker & Timer verwalten
/command7 - Gedanken & Notizen verwalten
/command8 - Standardwiedergabegerät auswählen
/command9 - Diese Hilfe anzeigen

*Weitere Funktionen:*
- Sende eine Nachricht, um mit Luna zu chatten
- Sende eine Sprachnachricht für Spracherkennung
- Musiksteuerung: "Spiele [Lied] von [Künstler]"
- Frage nach dem Stundenplan für morgen
- Stelle Timer und Erinnerungen

*Tipps:*
- Luna versteht natürliche Sprache
- Du kannst nach dem Wetter, der Zeit oder anderen Informationen fragen
- Spotify-Befehle funktionieren nur bei aktiver Verbindung"""

    await update.message.reply_text(help_text, parse_mode='Markdown')

async def handle_default_chat(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    try:
        with open('default_chat.txt', 'w') as f:
            f.write(str(chat_id))
        await update.message.reply_text("Dieser Chat wurde als Standard-Benachrichtigungschat festgelegt. 📬")
    except Exception as e:
        await update.message.reply_text("Fehler beim Speichern des Standard-Chats. Bitte versuchen Sie es erneut.")
        print(f"Fehler beim Speichern des Standard-Chats: {e}")





# Füge die neuen Funktionen für die Tools hinzu
async def save_memory_item(memory_text):
    """Speichert einen Gedanken/eine Erinnerung permanent"""
    try:
        memory_list = load_memory()
        if memory_text not in memory_list:
            memory_list.append(memory_text)
            save_memory(memory_list)
            return {"success": True, "message": f"Ich habe mir '{memory_text}' gemerkt."}
        return {"success": True, "message": "Das hatte ich mir bereits gemerkt."}
    except Exception as e:
        return {"success": False, "error": str(e)}

async def create_reminder_item(date, time, text):
    """Erstellt eine neue Erinnerung"""
    try:
        # Konvertiere das Datum in ISO-Format
        date_parts = date.split('.')
        time_parts = time.split(':')
        
        # Erstelle ein datetime-Objekt
        reminder_datetime = dt.datetime(
            year=int(date_parts[2]),
            month=int(date_parts[1]),
            day=int(date_parts[0]),
            hour=int(time_parts[0]),
            minute=int(time_parts[1])
        )
        
        # Hole die Chat-ID aus der default_chat.txt
        chat_id = None
        try:
            with open('default_chat.txt', 'r') as f:
                chat_id = int(f.read().strip())
        except:
            print("Keine Standard-Chat-ID gefunden")
        
        # Speichere im ISO-Format
        reminder = {
            "datetime": reminder_datetime.isoformat(),
            "text": text,
            "chat_id": chat_id  # Speichere die Chat-ID mit der Erinnerung
        }
        
        reminders = []
        if os.path.exists(REMINDER_FILE):
            with open(REMINDER_FILE, "r", encoding="utf-8") as f:
                reminders = json.load(f)
                
        reminders.append(reminder)
        
        # Sortiere Erinnerungen nach Datum
        reminders.sort(key=lambda x: x["datetime"])
        
        with open(REMINDER_FILE, "w", encoding="utf-8") as f:
            json.dump(reminders, f, indent=4)
            
        return {"success": True, "message": f"Erinnerung erstellt für {date} um {time}: {text}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

async def process_reminders():
    """Überprüft und verarbeitet fällige Erinnerungen."""
    global telegram_app
    try:
        # Lade die Standard-Chat-ID
        chat_id = None
        try:
            with open('default_chat.txt', 'r') as f:
                chat_id = int(f.read().strip())
        except FileNotFoundError:
            print("Keine Standard-Chat-ID gefunden (default_chat.txt fehlt)")
            return
        except Exception as e:
            print(f"Fehler beim Laden der Standard-Chat-ID: {e}")
            return

        # Lade alle Erinnerungen
        reminders = []
        if os.path.exists(REMINDER_FILE):
            try:
                with open(REMINDER_FILE, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if content:
                        reminders = json.load(f)
            except json.JSONDecodeError as e:
                print(f"Fehler beim Parsen der Erinnerungen-Datei: {e}")
                return
            except Exception as e:
                print(f"Fehler beim Laden der Erinnerungen: {e}")
                return

        if not reminders:
            return

        now = datetime.now()
        future_reminders = []
        pending_reminders_local = []

        # Überprüfe jede Erinnerung
        for reminder in reminders:
            try:
                reminder_time = datetime.fromisoformat(reminder["datetime"])
                if reminder_time <= now:
                    pending_reminders_local.append(reminder)
                    print(f"Fällige Erinnerung gefunden: {reminder['text']} (geplant für {reminder_time})")
                else:
                    future_reminders.append(reminder)
            except Exception as e:
                print(f"Fehler bei Erinnerung {reminder}: {e}")
                # Behalte fehlerhafte Erinnerungen für manuellen Check
                future_reminders.append(reminder)
                continue

        # Speichere nur zukünftige Erinnerungen zurück
        try:
            with open(REMINDER_FILE, "w", encoding="utf-8") as f:
                json.dump(future_reminders, f, indent=4)
        except Exception as e:
            print(f"Fehler beim Speichern der aktualisierten Erinnerungen: {e}")

        # Sende fällige Erinnerungen
        if pending_reminders_local:
            message = "🔔 Fällige Erinnerungen:\n\n"
            for reminder in pending_reminders_local:
                message += f"• {reminder['text']}\n"
            
            # Sende die Erinnerungen an den Standard-Chat
            if telegram_app and chat_id:
                try:
                    await telegram_app.bot.send_message(
                        chat_id=chat_id,
                        text=message
                    )
                    print(f"Erinnerungen erfolgreich an Standard-Chat {chat_id} gesendet")
                    
                    # Optional: Spiele einen sanften Benachrichtigungston ab
                    if not text_to_speech_enabled:  # Nur wenn TTS aus ist
                        try:
                            await play_command_sound()
                        except Exception as sound_error:
                            print(f"Fehler beim Abspielen des Benachrichtigungstons: {sound_error}")
                except Exception as e:
                    print(f"Fehler beim Senden der Telegram-Nachricht: {e}")
                    # Fallback: Zeige Erinnerungen in der Konsole
                    print(f"FALLBACK - Fällige Erinnerungen:\n{message}")
            else:
                print("Telegram-App nicht initialisiert oder keine Standard-Chat-ID verfügbar")
                print(f"FALLBACK - Fällige Erinnerungen:\n{message}")
                
    except Exception as e:
        print(f"Kritischer Fehler beim Verarbeiten der Erinnerungen: {e}")
        import traceback
        traceback.print_exc()

# Neue Funktion für das Löschen von Erinnerungen
async def handle_reminder_management(update: Update, context: CallbackContext):
    """Handler für die Verwaltung von Erinnerungen"""
    reminders = []
    if os.path.exists(REMINDER_FILE):
        with open(REMINDER_FILE, "r", encoding="utf-8") as f:
            reminders = json.load(f)
    
    if not reminders:
        await update.message.reply_text("Keine aktiven Erinnerungen vorhanden.")
        return

    keyboard = []
    for i, reminder in enumerate(reminders):
        reminder_time = datetime.fromisoformat(reminder["datetime"])
        reminder_text = reminder["text"]
        button_text = f"❌ Lösche: {reminder_text} ({reminder_time.strftime('%d.%m.%Y %H:%M')})"
        keyboard.append([InlineKeyboardButton(button_text, callback_data=f"delete_reminder_{i}")])

    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("🔔 Aktive Erinnerungen:", reply_markup=reply_markup)

# Neue Funktion für den Button-Callback

# Periodische Überprüfung der Erinnerungen
async def check_reminders_periodically():
    """Überprüft Erinnerungen minütlich"""
    while True:
        await process_reminders()
        await asyncio.sleep(60)  # Warte eine Minute

async def play_spotify_track_simple(song_name, via_telegram=False, artist_name=None):
    """Spielt einen Track ab. Der Künstlername ist optional."""
    try:
        # Stelle sicher, dass der Spotify-Client aktuell ist
        reload_spotify_client()
        
        if via_telegram:
            device_id, _ = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: get_active_device_id(allow_default=False)
            )
            if not device_id:
                return ("Sorry, wenn du mich über Telegram bittest, Musik abzuspielen, "
                        "brauchst du ein aktives Spotify Wiedergabegerät.")
        else:
            device_id, _ = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: get_active_device_id(allow_default=True)
            )

        # Verbesserte Suche mit verschiedenen Schreibweisen
        queries = [
            song_name,  # Original
            song_name.replace(" ", ""),  # Ohne Leerzeichen
            song_name.replace("s ", " "),  # Plural-Varianten
            song_name.replace(" s", "s")
        ]
        
        track = None
        for query in queries:
            search_query = query
            if artist_name:
                search_query += f" artist:{artist_name}"
                
            results = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: sp.search(q=search_query, limit=1, type='track')
            )

            if results['tracks']['items']:
                track = results['tracks']['items'][0]
                break

        if not track:
            return "Lied nicht gefunden"

        track_uri = track['uri']
        found_artist_name = track['artists'][0]['name']

        # Playlist erstellen/aktualisieren - OPTIMIERT
        playlist_id = await create_emmas_playlist()
        await clear_and_add_to_playlist(playlist_id, [track_uri])
        await asyncio.sleep(1)

        # Wake-device ping vor Retry-Schleife (mit Optimierung)
        if device_id:
            # Prüfe erst, ob das Gerät bereits aktiv ist
            current_playback = await asyncio.get_event_loop().run_in_executor(
                None, lambda: sp.current_playback()
            )
            
            current_active_device_id = None
            if current_playback and current_playback.get('device'):
                current_active_device_id = current_playback['device']['id']
            
            if current_active_device_id != device_id:
                print(f"[Wake] Aktiviere Gerät {device_id}")
                await wake_device(device_id)
            else:
                print(f"[Wake] Skipped wake, device already active")

        MAX_RETRIES = 3
        for attempt in range(MAX_RETRIES):
            try:
                await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: sp.start_playback(device_id=device_id, context_uri=f"spotify:playlist:{playlist_id}")
                )
                if attempt == 0:
                    print("Playback erfolgreich beim ersten Versuch!")
                else:
                    print(f"Playback erfolgreich beim {attempt+1}. Versuch!")
                break
            except Exception as e:
                print(f"[{attempt+1}] Playback-Fehler: {e}")
                if attempt == MAX_RETRIES - 1:
                    raise

        # Wenn der gefundene Titel sich vom gesuchten unterscheidet, gib das in der Antwort an
        if track['name'].lower() != song_name.lower():
            response = f"Ich habe '{song_name}' als '{track['name']}' von {found_artist_name} gefunden und spiele es jetzt."
        else:
            response = f"Ich spiele jetzt {track['name']} von {found_artist_name}."
            
        # Füge den Spotify-Link hinzu
        response += f"\nHier ist der Link zum Song auf Spotify: https://open.spotify.com/track/{track['id']}"
        return response

    except Exception as e:
        print(f"Fehler beim Abspielen: {e}")
        return f"Fehler beim Abspielen: {e}"

async def fast_play(song_name, artist_name=None, via_telegram=False):
    """
    Fast Play Funktion - spielt Songs sofort ab ohne Playlist-Technik.
    Direkte Spotify-Wiedergabe ohne Umweg über Luna's Playlist.
    """
    try:
        print(f"FastPlay: {song_name} - {artist_name or 'Unbekannter Künstler'}")
        
        # Stelle sicher, dass der Spotify-Client aktuell ist
        reload_spotify_client()
        
        # Gerät finden basierend auf via_telegram Parameter
        if via_telegram:
            device_id, _ = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: get_active_device_id(allow_default=False)
            )
            if not device_id:
                return ("Sorry, wenn du mich über Telegram bittest, Musik abzuspielen, "
                        "brauchst du ein aktives Spotify Wiedergabegerät.")
        else:
            device_id, _ = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: get_active_device_id(allow_default=True)
            )
            if not device_id:
                return "Kein aktives Spotify-Gerät gefunden."

        # Song suchen
        if artist_name:
            search_query = f"track:{song_name} artist:{artist_name}"
        else:
            search_query = song_name
            
        results = await asyncio.get_event_loop().run_in_executor(
            None, lambda: sp.search(q=search_query, limit=1, type='track')
        )
        
        if not results['tracks']['items']:
            return f"Song '{song_name}' nicht gefunden."
            
        track = results['tracks']['items'][0]
        track_uri = track['uri']
        found_artist_name = track['artists'][0]['name']
        
        print(f"[FastPlay] Gefunden: {track['name']} von {found_artist_name}")
        
        # Gerät aktivieren falls nötig
        current_playback = await asyncio.get_event_loop().run_in_executor(
            None, lambda: sp.current_playback()
        )
        
        if current_playback and current_playback.get('device'):
            current_active_device_id = current_playback['device']['id']
            if current_active_device_id != device_id:
                print(f"[FastPlay] Aktiviere Gerät {device_id}")
                await wake_device(device_id)
        else:
            print(f"[FastPlay] Aktiviere Gerät {device_id}")
            await wake_device(device_id)
        
        # Direkte Wiedergabe ohne Playlist
        await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: sp.start_playback(device_id=device_id, uris=[track_uri])
        )
        
        print(f"[FastPlay] Song direkt gestartet: {track['name']}")
        
        # Response erstellen
        if track['name'].lower() != song_name.lower():
            response = f"FastPlay: Ich habe '{song_name}' als '{track['name']}' von {found_artist_name} gefunden und spiele es direkt ab."
        else:
            response = f"FastPlay: Ich spiele jetzt {track['name']} von {found_artist_name} direkt ab."
            
        response += f"\nSpotify-Link: https://open.spotify.com/track/{track['id']}"
        return response
        
    except Exception as e:
        print(f"[FastPlay] Fehler: {e}")
        return f"FastPlay Fehler: {e}"

async def pause_spotify_playback():
    """Pausiert die aktuelle Spotify-Wiedergabe."""
    try:
        # Stelle sicher, dass der Spotify-Client aktuell ist
        reload_spotify_client()
        
        # Prüfe, ob ein aktives Gerät vorhanden ist
        device_id, _ = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: get_active_device_id(allow_default=True)
        )
        if not device_id:
            return "Kein aktives Spotify-Gerät gefunden."
        
        # Pausiere die Wiedergabe
        await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: sp.pause_playback(device_id=device_id)
        )
        
        return "Spotify-Wiedergabe pausiert."
    except Exception as e:
        print(f"Fehler beim Pausieren der Wiedergabe: {e}")
        return f"Fehler beim Pausieren der Wiedergabe: {e}"

# Verschiedene Varianten der Pause-Funktion für das LLM
async def pause_music():
    """Pausiert die aktuelle Spotify-Wiedergabe (Alias für pause_spotify_playback)."""
    return await pause_spotify_playback()

async def pause():
    """Pausiert die aktuelle Spotify-Wiedergabe (Alias für pause_spotify_playback)."""
    return await pause_spotify_playback()

async def stop_music():
    """Pausiert die aktuelle Spotify-Wiedergabe (Alias für pause_spotify_playback)."""
    return await pause_spotify_playback()

async def stop():
    """Pausiert die aktuelle Spotify-Wiedergabe (Alias für pause_spotify_playback)."""
    return await pause_spotify_playback()

async def pause_playback():
    """Pausiert die aktuelle Spotify-Wiedergabe (Alias für pause_spotify_playback)."""
    return await pause_spotify_playback()

async def pause_spotify():
    """Pausiert die aktuelle Spotify-Wiedergabe (Alias für pause_spotify_playback)."""
    return await pause_spotify_playback()

# Synchrone Version für direkte Aufrufe
def pause_spotify_playback_sync():
    """Synchrone Version der Pause-Funktion für direkte Aufrufe."""
    try:
        # Stelle sicher, dass der Spotify-Client aktuell ist
        reload_spotify_client()
        
        # Prüfe, ob ein aktives Gerät vorhanden ist
        device_id, _ = get_active_device_id(allow_default=True)
        if not device_id:
            return "Kein aktives Spotify-Gerät gefunden."
        
        # Pausiere die Wiedergabe
        sp.pause_playback(device_id=device_id)
        
        return "Spotify-Wiedergabe pausiert."
    except Exception as e:
        print(f"Fehler beim Pausieren der Wiedergabe: {e}")
        return f"Fehler beim Pausieren der Wiedergabe: {e}"

async def resume_spotify_playback():
    """Setzt die Spotify-Wiedergabe fort."""
    try:
        # Stelle sicher, dass der Spotify-Client aktuell ist
        reload_spotify_client()
        
        # Prüfe, ob ein aktives Gerät vorhanden ist
        device_id, _ = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: get_active_device_id(allow_default=True)
        )
        if not device_id:
            return "Kein aktives Spotify-Gerät gefunden."
        
        # Wake-device ping vor Retry-Schleife (mit Optimierung)
        # Prüfe erst, ob das Gerät bereits aktiv ist
        current_playback = await asyncio.get_event_loop().run_in_executor(
            None, lambda: sp.current_playback()
        )
        
        current_active_device_id = None
        if current_playback and current_playback.get('device'):
            current_active_device_id = current_playback['device']['id']
        
        if current_active_device_id != device_id:
            print(f"[Wake] (resume_spotify_playback) Aktiviere Gerät {device_id}")
            await wake_device(device_id)
        else:
            print(f"[Wake] (resume_spotify_playback) Skipped wake, device already active")
        
        # Setze die Wiedergabe fort mit optimierter Retry-Mechanismus
        MAX_RETRIES = 3
        for attempt in range(MAX_RETRIES):
            try:
                await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: sp.start_playback(device_id=device_id)
                )
                if attempt == 0:
                    print("Playback erfolgreich beim ersten Versuch!")
                else:
                    print(f"Playback erfolgreich beim {attempt+1}. Versuch!")
                break
            except Exception as e:
                print(f"[{attempt+1}] Playback-Fehler: {e}")
                if attempt == MAX_RETRIES - 1:
                    print(f"Fehler beim Starten der Wiedergabe nach {MAX_RETRIES} Versuchen: {e}")
                    return "Fehler beim Starten der Wiedergabe"
        
        # Hole Informationen zum aktuellen Track
        current_playback = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: sp.current_playback()
        )
        
        if current_playback and 'item' in current_playback and current_playback['item']:
            track_name = current_playback['item']['name']
            artist_name = current_playback['item']['artists'][0]['name']
            return f"Spotify-Wiedergabe fortgesetzt. Aktueller Track: {track_name} von {artist_name}."
        else:
            return "Spotify-Wiedergabe fortgesetzt."
    except Exception as e:
        print(f"Fehler beim Fortsetzen der Wiedergabe: {e}")
        return f"Fehler beim Fortsetzen der Wiedergabe: {e}"

# Verschiedene Varianten der Resume-Funktion für das LLM
async def play_music():
    """Setzt die Spotify-Wiedergabe fort (Alias für resume_spotify_playback)."""
    return await resume_spotify_playback()

async def play():
    """Setzt die Spotify-Wiedergabe fort (Alias für resume_spotify_playback)."""
    return await resume_spotify_playback()

async def continue_music():
    """Setzt die Spotify-Wiedergabe fort (Alias für resume_spotify_playback)."""
    return await resume_spotify_playback()

async def continue_playback():
    """Setzt die Spotify-Wiedergabe fort (Alias für resume_spotify_playback)."""
    return await resume_spotify_playback()

async def resume():
    """Setzt die Spotify-Wiedergabe fort (Alias für resume_spotify_playback)."""
    return await resume_spotify_playback()

async def resume_music():
    """Setzt die Spotify-Wiedergabe fort (Alias für resume_spotify_playback)."""
    return await resume_spotify_playback()

# Synchrone Version für direkte Aufrufe
def resume_spotify_playback_sync():
    """Synchrone Version der Resume-Funktion für direkte Aufrufe."""
    try:
        # Stelle sicher, dass der Spotify-Client aktuell ist
        reload_spotify_client()
        
        # Prüfe, ob ein aktives Gerät vorhanden ist
        device_id, _ = get_active_device_id(allow_default=True)
        if not device_id:
            return "Kein aktives Spotify-Gerät gefunden."
        
        # Wake-device ping vor Retry-Schleife (mit Optimierung)
        # Prüfe erst, ob das Gerät bereits aktiv ist
        current_playback = sp.current_playback()
        
        current_active_device_id = None
        if current_playback and current_playback.get('device'):
            current_active_device_id = current_playback['device']['id']
        
        if current_active_device_id != device_id:
            print(f"[Wake] (resume_spotify_playback_sync) Aktiviere Gerät {device_id}")
            wake_device_sync(device_id)
        else:
            print(f"[Wake] (resume_spotify_playback_sync) Skipped wake, device already active")
        
        # Setze die Wiedergabe fort mit optimierter Retry-Mechanismus
        MAX_RETRIES = 3
        for attempt in range(MAX_RETRIES):
            try:
                sp.start_playback(device_id=device_id)
                if attempt == 0:
                    print("Playback erfolgreich beim ersten Versuch!")
                else:
                    print(f"Playback erfolgreich beim {attempt+1}. Versuch!")
                break
            except Exception as e:
                print(f"[{attempt+1}] Playback-Fehler: {e}")
                if attempt == MAX_RETRIES - 1:
                    print(f"Fehler beim Starten der Wiedergabe nach {MAX_RETRIES} Versuchen: {e}")
                    return "Fehler beim Starten der Wiedergabe"
        
        # Hole Informationen zum aktuellen Track
        current_playback = sp.current_playback()
        
        if current_playback and 'item' in current_playback and current_playback['item']:
            track_name = current_playback['item']['name']
            artist_name = current_playback['item']['artists'][0]['name']
            return f"Spotify-Wiedergabe fortgesetzt. Aktueller Track: {track_name} von {artist_name}."
        else:
            return "Spotify-Wiedergabe fortgesetzt."
    except Exception as e:
        print(f"Fehler beim Fortsetzen der Wiedergabe: {e}")
        return f"Fehler beim Fortsetzen der Wiedergabe: {e}"

async def next_spotify_track():
    """Springt zum nächsten Track in der Spotify-Wiedergabe."""
    try:
        # Stelle sicher, dass der Spotify-Client aktuell ist
        reload_spotify_client()
        
        # Prüfe, ob ein aktives Gerät vorhanden ist
        device_id, _ = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: get_active_device_id(allow_default=True)
        )
        if not device_id:
            return "Kein aktives Spotify-Gerät gefunden."
        
        # Springe zum nächsten Track
        await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: sp.next_track(device_id=device_id)
        )
        
        # Warte kurz, damit der nächste Track geladen wird
        await asyncio.sleep(0.5)
        
        # Hole Informationen zum aktuellen Track
        current_playback = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: sp.current_playback()
        )
        
        if current_playback and 'item' in current_playback and current_playback['item']:
            track_name = current_playback['item']['name']
            artist_name = current_playback['item']['artists'][0]['name']
            return f"Zum nächsten Track gewechselt: {track_name} von {artist_name}."
        else:
            return "Zum nächsten Track gewechselt."
    except Exception as e:
        print(f"Fehler beim Wechseln zum nächsten Track: {e}")
        return f"Fehler beim Wechseln zum nächsten Track: {e}"

async def previous_spotify_track():
    """Springt zum vorherigen Track in der Spotify-Wiedergabe."""
    try:
        # Stelle sicher, dass der Spotify-Client aktuell ist
        reload_spotify_client()
        
        # Prüfe, ob ein aktives Gerät vorhanden ist
        device_id, _ = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: get_active_device_id(allow_default=True)
        )
        if not device_id:
            return "Kein aktives Spotify-Gerät gefunden."
        
        # Springe zum vorherigen Track
        await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: sp.previous_track(device_id=device_id)
        )
        
        # Warte kurz, damit der vorherige Track geladen wird
        await asyncio.sleep(0.5)
        
        # Hole Informationen zum aktuellen Track
        current_playback = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: sp.current_playback()
        )
        
        if current_playback and 'item' in current_playback and current_playback['item']:
            track_name = current_playback['item']['name']
            artist_name = current_playback['item']['artists'][0]['name']
            return f"Zum vorherigen Track gewechselt: {track_name} von {artist_name}."
        else:
            return "Zum vorherigen Track gewechselt."
    except Exception as e:
        print(f"Fehler beim Wechseln zum vorherigen Track: {e}")
        return f"Fehler beim Wechseln zum vorherigen Track: {e}"

async def play_playlist(playlist_name_or_id):
    """
    Spielt eine Spotify-Playlist ab.
    Args:
        playlist_name_or_id: Name oder ID der Playlist
    """
    try:
        # Stelle sicher, dass ein aktives Gerät vorhanden ist
        device_id, _ = await asyncio.get_event_loop().run_in_executor(None, get_active_device_id)
        if not device_id:
            print("Kein aktives Spotify-Gerät gefunden")
            return False

        # Suche nach der Playlist
        results = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: sp.current_user_playlists(limit=50)
        )
        
        target_playlist = None
        for playlist in results['items']:
            if playlist['name'].lower() == playlist_name_or_id.lower():
                target_playlist = playlist
                break

        if not target_playlist:
            print(f"Playlist '{playlist_name_or_id}' nicht gefunden")
            return False

        # Wake-device ping vor Retry-Schleife (mit Optimierung)
        # Prüfe erst, ob das Gerät bereits aktiv ist
        current_playback = await asyncio.get_event_loop().run_in_executor(
            None, lambda: sp.current_playback()
        )
        
        current_active_device_id = None
        if current_playback and current_playback.get('device'):
            current_active_device_id = current_playback['device']['id']
        
        if current_active_device_id != device_id:
            print(f"[Wake] (play_playlist) Aktiviere Gerät {device_id}")
            await wake_device(device_id)
        else:
            print(f"[Wake] (play_playlist) Skipped wake, device already active")

        # Starte die Wiedergabe der Playlist mit optimierter Retry-Mechanismus
        MAX_RETRIES = 3
        for attempt in range(MAX_RETRIES):
            try:
                await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: sp.start_playback(device_id=device_id, context_uri=target_playlist['uri'])
                )
                if attempt == 0:
                    print("Playback erfolgreich beim ersten Versuch!")
                else:
                    print(f"Playback erfolgreich beim {attempt+1}. Versuch!")
                break
            except Exception as e:
                print(f"[{attempt+1}] Playback-Fehler: {e}")
                if attempt == MAX_RETRIES - 1:
                    print(f"Fehler beim Starten der Wiedergabe nach {MAX_RETRIES} Versuchen: {e}")
                    return False
        print(f"Spiele Playlist '{target_playlist['name']}' ab")
        return True

    except Exception as e:
        print(f"Fehler beim Abspielen der Playlist: {e}")
        return False

async def search_playlist(query: str):
    """
    Sucht nach Playlists basierend auf einem Suchbegriff.
    Args:
        query: Der Suchbegriff für die Playlist
    Returns:
        Eine Liste von gefundenen Playlists mit Namen und IDs
    """
    try:
        # Hole die Playlists des Nutzers
        results = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: sp.current_user_playlists(limit=50)
        )
        
        matching_playlists = []
        for playlist in results['items']:
            if query.lower() in playlist['name'].lower():
                matching_playlists.append({
                    'name': playlist['name'],
                    'id': playlist['id'],
                    'owner': playlist['owner']['display_name'] if 'owner' in playlist else 'Unknown',
                    'tracks_total': playlist['tracks']['total'] if 'tracks' in playlist else 0
                })

        return {
            'playlists': matching_playlists,
            'total': len(matching_playlists)
        }

    except Exception as e:
        print(f"Fehler bei der Playlist-Suche: {e}")
        return {'error': str(e), 'playlists': [], 'total': 0}



# ----------------------------------------
# Spotify-Config laden
# ----------------------------------------


# Spotify-Config wird bei Bedarf geladen
# load_spotify_config()  # Entfernt wegen RuntimeWarning

# Neue Funktion zur Prüfung der Playlist-Wiederherstellung
async def check_playlist_restoration():
    """Prüft, ob die Playlist wiederhergestellt werden muss"""
    global last_cleared_track, playlist_cleared
    
    if not playlist_cleared or not last_cleared_track:
        return
        
    try:
        # Hole die Playlist
        playlist_id = await create_emmas_playlist()
        if not playlist_id:
            return
            
        # Prüfe, ob die Playlist leer ist
        tracks = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: sp.playlist_tracks(playlist_id)
        )
        
        if not tracks['items']:
            # Playlist ist leer, füge den letzten Track wieder hinzu
            await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: sp.playlist_add_items(playlist_id, [last_cleared_track['uri']])
            )
    except Exception as e:
        print(f"Fehler bei der Playlist-Wiederherstellung: {e}")
    finally:
        # Zurücksetzen der Flags
        playlist_cleared = False
        last_cleared_track = None

# ----------------------------------------
# Luna App Server Konfiguration
# ----------------------------------------
from flask import Flask, request, jsonify, render_template, redirect, url_for, session, send_file
from functools import wraps

app = Flask(__name__, template_folder='.')
app.secret_key = os.urandom(24)  # Für sichere Sessions

# Login-Decorator für geschützte Routen
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Festgelegte Login-Daten (in einer realen Anwendung würde man das sicherer speichern)
# Diese Daten sind nur auf dem Server und nicht im Client-Code sichtbar
LOGIN_CREDENTIALS = {
    'username': 'Fcore2407',
    'password': 'lunaisttoll'
}

# Spotify API-Endpunkte für die Steuerelemente
@app.route('/spotify/status', methods=['GET'])
async def spotify_status():
    try:
        # Verwende die existierende Funktion zur Abfrage des Spotify-Status
        playback_info = await get_current_spotify_playback()
        
        # Bei Fehlern oder wenn nicht authentifiziert
        if not playback_info or 'error' in playback_info:
            error_msg = playback_info.get('error', 'Not authenticated') if playback_info else 'Not authenticated'
            return jsonify({
                'success': False,
                'error': error_msg
            }), 401 if 'authenticate' in error_msg.lower() else 500
        
        # Wenn nichts abgespielt wird
        if not playback_info.get('playing', False):
            return jsonify({
                'success': True,
                'is_playing': False,
                'track_info': None
            })
        
        # Wenn Track-Informationen verfügbar sind
        try:
            # Direkten Zugriff auf die Spotify API für zusätzliche Details wie Album-Cover
            track_id = playback_info.get('track_id')
            
            # Wenn wir eine track_id haben, hole detaillierte Informationen
            if track_id:
                # Spotify-Client erstellen wenn verfügbar
                if session.get('token_info'):
                    token_info = session.get('token_info')
                    spotify = spotipy.Spotify(auth=token_info['access_token'])
                    track_details = spotify.track(track_id)
                    
                    # Album-Cover und weitere Details extrahieren
                    images = track_details.get('album', {}).get('images', [])
                    cover_url = images[0]['url'] if images else None
                else:
                    # Fallback für den Fall, dass keine Token-Info verfügbar ist
                    cover_url = None
            else:
                cover_url = None
            
            # Track-Informationen zusammenstellen
            track_info = {
                'name': playback_info.get('track_name', 'Unbekannter Titel'),
                'artist': playback_info.get('artist_name', 'Unbekannter Künstler'),
                'album': playback_info.get('album', ''),
                'cover_url': cover_url,
                'duration_ms': playback_info.get('duration_ms', 0),
                'progress_ms': playback_info.get('progress_ms', 0)
            }
            
            return jsonify({
                'success': True,
                'is_playing': playback_info.get('playing', False),
                'track_info': track_info
            })
            
        except Exception as e:
            print(f"Fehler beim Extrahieren der Track-Details: {e}")
            # Einfache Informationen zurückgeben, wenn detaillierte Informationen fehlschlagen
            return jsonify({
                'success': True,
                'is_playing': playback_info.get('playing', False),
                'track_info': {
                    'name': playback_info.get('track_name', 'Unbekannter Titel'),
                    'artist': playback_info.get('artist_name', 'Unbekannter Künstler'),
                    'album': playback_info.get('album', ''),
                    'cover_url': None
                }
            })
            
    except Exception as e:
        print(f"Unerwarteter Fehler in spotify_status: {e}")
        return jsonify({
            'success': False, 
            'error': f'Fehler beim Abrufen des Spotify-Status: {str(e)}'
        }), 500

@app.route('/spotify/play', methods=['POST'])
@login_required
def spotify_play_endpoint():
    try:
        # Spotify-Client neu laden, um sicherzustellen, dass er aktuell ist
        if not reload_spotify_client():
            return jsonify({
                'success': False,
                'error': "Spotify-Client konnte nicht geladen werden"
            })
        
        # Spotify-Wiedergabe fortsetzen
        sp.start_playback()
        
        # Aktuellen Track abrufen
        playback_result = get_current_spotify_playback()
        current_playback = asyncio.run(playback_result) if inspect.iscoroutine(playback_result) else playback_result
        
        if current_playback and 'item' in current_playback:
            track_info = {
                'name': current_playback['item']['name'],
                'artist': ', '.join([artist['name'] for artist in current_playback['item']['artists']])
            }
            return jsonify({
                'success': True,
                'track_info': track_info
            })
        else:
            return jsonify({
                'success': True,
                'track_info': None
            })
    except Exception as e:
        print(f"Fehler beim Starten der Wiedergabe: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/spotify/pause', methods=['POST'])
@login_required
def spotify_pause_endpoint():
    try:
        # Spotify-Client neu laden, um sicherzustellen, dass er aktuell ist
        if not reload_spotify_client():
            return jsonify({
                'success': False,
                'error': "Spotify-Client konnte nicht geladen werden"
            })
            
        # Spotify-Wiedergabe pausieren
        sp.pause_playback()
        return jsonify({
            'success': True
        })
    except Exception as e:
        print(f"Fehler beim Pausieren der Wiedergabe: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/spotify/next', methods=['POST'])
@login_required
def spotify_next_endpoint():
    try:
        # Spotify-Client neu laden, um sicherzustellen, dass er aktuell ist
        if not reload_spotify_client():
            return jsonify({
                'success': False,
                'error': "Spotify-Client konnte nicht geladen werden"
            })
            
        # Zum nächsten Track springen
        sp.next_track()
        
        # Kurze Pause, um sicherzustellen, dass der nächste Track geladen ist
        time.sleep(0.5)
        
        # Aktuellen Track abrufen
        playback_result = get_current_spotify_playback()
        current_playback = asyncio.run(playback_result) if inspect.iscoroutine(playback_result) else playback_result
        
        if current_playback and 'item' in current_playback:
            track_info = {
                'name': current_playback['item']['name'],
                'artist': ', '.join([artist['name'] for artist in current_playback['item']['artists']])
            }
            return jsonify({
                'success': True,
                'track_info': track_info
            })
        else:
            return jsonify({
                'success': True,
                'track_info': None
            })
    except Exception as e:
        print(f"Fehler beim Wechseln zum nächsten Track: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/spotify/previous', methods=['POST'])
@login_required
def spotify_previous_endpoint():
    try:
        # Spotify-Client neu laden, um sicherzustellen, dass er aktuell ist
        if not reload_spotify_client():
            return jsonify({
                'success': False,
                'error': "Spotify-Client konnte nicht geladen werden"
            })
            
        # Zum vorherigen Track springen
        sp.previous_track()
        
        # Kurze Pause, um sicherzustellen, dass der vorherige Track geladen ist
        time.sleep(0.5)
        
        # Aktuellen Track abrufen
        playback_result = get_current_spotify_playback()
        current_playback = asyncio.run(playback_result) if inspect.iscoroutine(playback_result) else playback_result
        
        if current_playback and 'item' in current_playback:
            track_info = {
                'name': current_playback['item']['name'],
                'artist': ', '.join([artist['name'] for artist in current_playback['item']['artists']])
            }
            return jsonify({
                'success': True,
                'track_info': track_info
            })
        else:
            return jsonify({
                'success': True,
                'track_info': None
            })
    except Exception as e:
        print(f"Fehler beim Wechseln zum vorherigen Track: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/songs')
def songs_page():
    """
    Zeigt die Luna Einstellungsseite an.
    """
    try:
        # Prüfe, ob der Benutzer eingeloggt ist
        if not session.get('logged_in'):
            return redirect('/login')
            
        # HTML-Datei einlesen und zurückgeben
        with open("luna_songs.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        
        return html_content
    except Exception as e:
        print(f"Fehler beim Laden der Einstellungsseite: {str(e)}")
        return f"Fehler beim Laden der Einstellungsseite: {str(e)}"



@app.route('/api/check-auth')
def check_auth_api():
    """
    API-Endpunkt zum Überprüfen des Authentifizierungsstatus.
    """
    try:
        # Prüfe, ob der Benutzer eingeloggt ist
        if session.get('logged_in'):
            return jsonify({'success': True, 'authenticated': True})
        else:
            return jsonify({'success': True, 'authenticated': False})
    except Exception as e:
        print(f"Fehler bei Authentifizierungsprüfung: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/luna-memorys-songs')
def get_luna_memorys_songs():
    """
    API-Endpunkt zum Abrufen aller Songs aus der 'Luna Memorys' Playlist.
    """
    try:
        # Prüfe, ob der Benutzer eingeloggt ist
        if not session.get('logged_in'):
            return jsonify({'error': 'Nicht angemeldet'}), 401
        
        # Suche nach der Playlist "Luna Memorys"
        try:
            # Verwende einen synchronen Wrapper, um asynchrone Funktionen aufzurufen
            import asyncio
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            user_playlists = loop.run_until_complete(get_user_playlists())
            loop.close()
        except Exception as e:
            print(f"Fehler beim Abrufen der Playlists: {e}")
            return jsonify({'error': f'Fehler beim Abrufen der Playlists: {str(e)}'}), 500
        
        luna_memorys_id = None
        
        # Fehlerbehandlung für den Fall, dass user_playlists None ist
        if not user_playlists:
            return jsonify({'error': 'Keine Playlists gefunden'}), 404
            
        for playlist in user_playlists:
            if playlist['name'].lower() == 'luna memorys':
                luna_memorys_id = playlist['id']
                break
        
        if not luna_memorys_id:
            return jsonify([])
        
        # Hole die Songs aus der Playlist
        try:
            # Verwende einen synchronen Wrapper, um asynchrone Funktionen aufzurufen
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            playlist_tracks = loop.run_until_complete(get_playlist_tracks(luna_memorys_id))
            loop.close()
        except Exception as e:
            print(f"Fehler beim Abrufen der Playlist-Tracks: {e}")
            return jsonify({'error': f'Fehler beim Abrufen der Playlist-Tracks: {str(e)}'}), 500
        
        # Fehlerbehandlung für den Fall, dass playlist_tracks None ist
        if playlist_tracks is None:
            return jsonify([])
        
        # Ausführliches Debug-Logging
        print(f"Rohdaten der ersten 2 Tracks:")
        if len(playlist_tracks) > 0:
            import json
            for i, track in enumerate(playlist_tracks[:2]):
                print(f"Track {i+1}:")
                print(json.dumps(track, indent=2, ensure_ascii=False))
        
        # Transformiere die Tracks, um sicherzustellen, dass alle erforderlichen Felder vorhanden sind
        transformed_tracks = []
        for track in playlist_tracks:
            if track is None:
                continue
                
            transformed_track = {}
            
            # Song ID
            transformed_track['id'] = track.get('id', f"unknown_{len(transformed_tracks)}")
            
            # Song Name
            transformed_track['name'] = track.get('name', 'Unbekannter Song')
            
            # Künstler extrahieren - passe die Verarbeitung je nach Datenformat an
            artist_name = 'Unbekannter Künstler'
            
            # Fall 1: Direkt als 'artist' angegeben
            if 'artist' in track and track['artist']:
                artist_name = track['artist']
                print(f"Künstler direkt gefunden: {artist_name}")
                
            # Fall 2: Als Liste von Künstlerobjekten
            elif 'artists' in track and isinstance(track['artists'], list) and track['artists']:
                artist_list = []
                for artist in track['artists']:
                    if isinstance(artist, dict) and 'name' in artist:
                        artist_list.append(artist['name'])
                    elif isinstance(artist, str):
                        artist_list.append(artist)
                if artist_list:
                    artist_name = ', '.join(artist_list)
                    print(f"Künstler aus Liste extrahiert: {artist_name}")
            
            # Setze den Künstlernamen
            transformed_track['artist'] = artist_name
            transformed_track['artists'] = [{'name': artist_name}]
            
            # Album-Informationen
            album_data = track.get('album', {})
            if isinstance(album_data, dict):
                transformed_track['album'] = {
                    'name': album_data.get('name', 'Unbekanntes Album'),
                    'images': album_data.get('images', [{'url': '/static/lunabild.jpg'}])
                }
            else:
                transformed_track['album'] = {
                    'name': 'Unbekanntes Album',
                    'images': [{'url': '/static/lunabild.jpg'}]
                }
                
            transformed_tracks.append(transformed_track)
        
        # Debug-Ausgabe der transformierten Daten
        print(f"Transformierte Daten:")
        if transformed_tracks:
            print(json.dumps(transformed_tracks[0], indent=2, ensure_ascii=False))
            
        return jsonify(transformed_tracks)
    
    except Exception as e:
        print(f"Fehler beim Abrufen der Luna Memorys Songs: {e}")
        return jsonify({'error': str(e)}), 500


# Funktionen für Song-Spitznamen
def load_song_nicknames():
    """
    Lädt die gespeicherten Song-Spitznamen aus der JSON-Datei.
    """
    try:
        nickname_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'song_nicknames.json')
        
        if not os.path.exists(nickname_file):
            # Wenn die Datei nicht existiert, erstelle eine leere Datei
            with open(nickname_file, 'w', encoding='utf-8') as f:
                json.dump([], f)
            return []
        
        with open(nickname_file, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if not content:  # Leere Datei
                return []
            return json.loads(content)
    except Exception as e:
        print(f"Fehler beim Laden der Song-Spitznamen: {e}")
        return []

def save_song_nickname_to_json(nickname, song_id, song_name, artist_name):
    """
    Speichert einen Song-Spitznamen in der JSON-Datei.
    """
    try:
        print(f"Speichere Spitznamen: {nickname} für Song: {song_name} von {artist_name} (ID: {song_id})")
        nickname_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'song_nicknames.json')
        
        # Stelle sicher, dass die Datei existiert und eine gültige Liste enthält
        if not os.path.exists(nickname_file):
            # Wenn die Datei nicht existiert, erstelle eine leere Liste
            with open(nickname_file, 'w', encoding='utf-8') as f:
                json.dump([], f)
        
        # Lade die Spitznamen
        try:
            with open(nickname_file, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if not content:  # Leere Datei
                    nicknames = []
                else:
                    loaded_data = json.loads(content)
                    # Stelle sicher, dass wir eine Liste haben
                    if isinstance(loaded_data, list):
                        nicknames = loaded_data
                    else:
                        print(f"Warnung: Spitznamen nicht im erwarteten Format. Erstelle neue Liste.")
                        nicknames = []
        except Exception as e:
            print(f"Fehler beim Laden der vorhandenen Spitznamen: {e}")
            # Falls ein Fehler auftritt, beginne mit einer leeren Liste
            nicknames = []
        
        # Debug
        print(f"Aktuelle Spitznamen: {nicknames}")
        
        # Überprüfe, ob der Spitzname bereits existiert
        for item in nicknames:
            if isinstance(item, dict) and item.get('nickname') == nickname:
                return {'success': False, 'message': 'Dieser Spitzname existiert bereits.'}
        
        # Füge den neuen Spitznamen hinzu
        new_nickname = {
            'nickname': nickname,
            'id': song_id,
            'name': song_name,
            'artist': artist_name
        }
        
        nicknames.append(new_nickname)
        print(f"Neuer Nickname-Eintrag: {new_nickname}")
        print(f"Aktualisierte Spitznamen: {nicknames}")
        
        # Speichere die aktualisierte Liste
        with open(nickname_file, 'w', encoding='utf-8') as f:
            json.dump(nicknames, f, ensure_ascii=False, indent=4)
        
        # Verifiziere, dass die Datei korrekt geschrieben wurde
        with open(nickname_file, 'r', encoding='utf-8') as f:
            content = f.read()
            print(f"Dateiinhalt nach dem Speichern: {content[:100]}...")
        
        return {'success': True, 'message': 'Spitzname erfolgreich gespeichert.'}
    except Exception as e:
        print(f"Fehler beim Speichern des Song-Spitznamens: {e}")
        import traceback
        traceback.print_exc()
        return {'success': False, 'message': f'Fehler: {str(e)}'}


def get_song_by_nickname(nickname=None):
    """
    Findet einen Song anhand seines Spitznamens oder gibt alle gespeicherten Spitznamen zurück.
    Diese Funktion wird vom LLM verwendet, um Songs anhand ihrer Spitznamen zu identifizieren.
    
    Args:
        nickname (str, optional): Der Spitzname des Songs. Wenn None, werden alle Spitznamen zurückgegeben.
        
    Returns:
        dict or list: Song-Informationen oder Liste aller Spitznamen, oder None, wenn nicht gefunden
    """
    try:
        nicknames = load_song_nicknames()
        
        # Wenn kein Spitzname angegeben ist, gib alle zurück
        if nickname is None:
            if nicknames:
                print(f"Alle verfügbaren Spitznamen: {len(nicknames)} gefunden")
                return nicknames
            else:
                print("Keine Spitznamen gefunden")
                return []
        
        # Normalisiere den Spitznamen (Kleinbuchstaben, Leerzeichen entfernen)
        normalized_nickname = nickname.lower().strip()
        
        # Suche nach dem Spitznamen
        for song in nicknames:
            if song.get('nickname', '').lower().strip() == normalized_nickname:
                print(f"Song mit Spitznamen '{nickname}' gefunden: {song['name']} von {song['artist']}")
                return song
                
        print(f"Kein Song mit Spitznamen '{nickname}' gefunden")
        return None
    except Exception as e:
        print(f"Fehler beim Suchen des Songs nach Spitznamen: {e}")
        return []


async def play_song_by_nickname(nickname, via_telegram=False):
    """
    Spielt einen Song basierend auf seinem Spitznamen ab.
    Diese Funktion kann vom LLM aufgerufen werden, um Songs anhand ihrer Spitznamen abzuspielen.
    
    Args:
        nickname (str): Der Spitzname des Songs
        via_telegram (bool, optional): Ob der Befehl über Telegram kam
        
    Returns:
        dict: Ergebnis der Operation
    """
    try:
        # Finde den Song anhand des Spitznamens
        song_info = get_song_by_nickname(nickname)
        
        if not song_info:
            message = f"Ich konnte keinen Song mit dem Spitznamen '{nickname}' finden."
            if via_telegram:
                await send_telegram_message(message)
            return {'success': False, 'message': message}
        
        # Spiele den Song mit seiner ID ab
        song_id = song_info.get('id')
        song_name = song_info.get('name')
        artist_name = song_info.get('artist')
        
        if not song_id:
            message = f"Fehler: Keine ID für den Song mit Spitznamen '{nickname}' gefunden."
            if via_telegram:
                await send_telegram_message(message)
            return {'success': False, 'message': message}
            
        # Rufe die bestehende Funktion zum Abspielen eines Songs auf
        result = await play_spotify_track(song_id)
        
        if result.get('success'):
            message = f"Ich spiele jetzt '{song_name}' von {artist_name}."
            if via_telegram:
                await send_telegram_message(message)
            return {'success': True, 'message': message}
        else:
            message = f"Fehler beim Abspielen von '{song_name}': {result.get('message', 'Unbekannter Fehler')}"
            if via_telegram:
                await send_telegram_message(message)
            return {'success': False, 'message': message}
    
    except Exception as e:
        message = f"Fehler beim Abspielen des Songs mit Spitznamen '{nickname}': {str(e)}"
        print(message)
        if via_telegram:
            await send_telegram_message(message)
        return {'success': False, 'message': message}

@app.route('/api/song-nicknames')
def get_song_nicknames_api():
    """
    API-Endpunkt zum Abrufen aller gespeicherten Song-Spitznamen.
    """
    try:
        # Prüfe, ob der Benutzer eingeloggt ist
        if not session.get('logged_in'):
            return jsonify({'error': 'Nicht angemeldet'}), 401
        
        # Lade Spitznamen aus der JSON-Datei
        nicknames = load_song_nicknames()
        return jsonify(nicknames)
    except Exception as e:
        print(f"Fehler beim Abrufen der Song-Spitznamen: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/save-song-nickname', methods=['POST'])
def save_song_nickname_api():
    """
    API-Endpunkt zum Speichern eines Song-Spitznamens.
    """
    try:
        # Prüfe, ob der Benutzer eingeloggt ist
        if not session.get('logged_in'):
            return jsonify({'error': 'Nicht angemeldet'}), 401
        
        data = request.json
        if not data:
            return jsonify({'error': 'Keine Daten empfangen'}), 400
            
        nickname = data.get('nickname')
        song_id = data.get('id')
        song_name = data.get('name')
        artist_name = data.get('artist')
        
        print(f"Empfangene Daten: {data}")
        
        if not all([nickname, song_id, song_name, artist_name]):
            missing = []
            if not nickname: missing.append('nickname')
            if not song_id: missing.append('id')
            if not song_name: missing.append('name')
            if not artist_name: missing.append('artist')
            return jsonify({'error': f'Unvollständige Daten. Fehlende Felder: {", ".join(missing)}'}), 400
        
        # Speichere den Spitznamen
        result = save_song_nickname_to_json(nickname, song_id, song_name, artist_name)
        return jsonify(result)
    except Exception as e:
        print(f"Fehler beim Speichern des Song-Spitznamens: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/settings')
def settings_page():
    """
    Zeigt die Luna Einstellungsseite an.
    """
    try:
        # Prüfe, ob der Benutzer eingeloggt ist
        if not session.get('logged_in'):
            return redirect('/login')
            
        # HTML-Datei einlesen und zurückgeben
        with open("luna_settings.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        
        return html_content
    except Exception as e:
        print(f"Fehler beim Laden der Einstellungsseite: {str(e)}")
        return f"Fehler beim Laden der Einstellungsseite: {str(e)}"

@app.route('/get_settings', methods=['GET'])
def get_settings():
    """Gibt die aktuellen Einstellungen zurück."""
    if not session.get('logged_in'):
        return jsonify({"error": "Nicht angemeldet"}), 401
    
    try:
        # GPT-Einstellungen
        gpt_settings = {
            "use4o": GPT_CONFIG.get('use_4o', True),
            "fastPlayEnabled": nightly_settings.get('fast_play_enabled', False)
        }
        
        # Nightly-Einstellungen
        load_nightly_settings()  # Stelle sicher, dass wir die aktuellen Einstellungen haben
        nightly_settings_copy = {
            "enabled": nightly_settings.get('nightly_mode', False),
            "wakeBeforeMinutes": nightly_settings.get('wake_before_minutes', 30),
            "workHour": nightly_settings.get('nightly_work_hour', 18),
            "workMinute": nightly_settings.get('nightly_work_minute', 0),
            "reflectionHour": nightly_settings.get('reflection_hour', 21),
            "reflectionMinute": nightly_settings.get('reflection_minute', 30)
        }
        
        # Untis-Einstellungen
        untis_settings = {
            "enabled": bool(nightly_settings.get('webuntis_username', '')),
            "username": nightly_settings.get('webuntis_username', ''),
            "password": nightly_settings.get('webuntis_password', '')
        }
        
        # Wake-Word-Einstellungen
        wake_word_settings = {
            "service": WAKE_WORD_SERVICE
        }
        
        return jsonify({
            "gpt": gpt_settings,
            "nightly": nightly_settings_copy,
            "untis": untis_settings,
            "wake_word": wake_word_settings
        })
    except Exception as e:
        print(f"Fehler beim Abrufen der Einstellungen: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/save_settings', methods=['POST'])
def save_settings():
    """Speichert die Einstellungen."""
    if not session.get('logged_in'):
        return jsonify({"error": "Nicht angemeldet"}), 401
    
    try:
        data = request.get_json()

        # Prüfe ob FastPlay-Einstellung geändert wurde
        fast_play_changed = False
        if 'gpt' in data:
            old_fast_play = nightly_settings.get('fast_play_enabled', False)
            new_fast_play = data['gpt'].get('fastPlayEnabled', False)
            if old_fast_play != new_fast_play:
                fast_play_changed = True

        # GPT-Einstellungen aktualisieren
        if 'gpt' in data:
            GPT_CONFIG['use_4o'] = data['gpt'].get('use4o', True)
            # Aktualisiere das Model entsprechend
            GPT_CONFIG['model'] = 'gpt-4.1' if GPT_CONFIG['use_4o'] else 'gpt-3.5-turbo'
            # FastPlay-Einstellung aktualisieren
            nightly_settings['fast_play_enabled'] = data['gpt'].get('fastPlayEnabled', False)

        # Nightly-Einstellungen aktualisieren
        if 'nightly' in data:
            nightly_settings['nightly_mode'] = data['nightly'].get('enabled', False)
            nightly_settings['wake_before_minutes'] = data['nightly'].get('wakeBeforeMinutes', 30)
            nightly_settings['nightly_work_hour'] = data['nightly'].get('workHour', 18)
            nightly_settings['nightly_work_minute'] = data['nightly'].get('workMinute', 0)
            nightly_settings['reflection_hour'] = data['nightly'].get('reflectionHour', 21)
            nightly_settings['reflection_minute'] = data['nightly'].get('reflectionMinute', 30)

        # Untis-Einstellungen aktualisieren
        if 'untis' in data:
            if data['untis'].get('enabled', False):
                nightly_settings['webuntis_username'] = data['untis'].get('username', '')
                nightly_settings['webuntis_password'] = data['untis'].get('password', '')
            else:
                nightly_settings['webuntis_username'] = ''
                nightly_settings['webuntis_password'] = ''

        # Wake-Word-Einstellungen aktualisieren
        if 'wake_word' in data:
            new_service = data['wake_word'].get('service', 'rhino')
            if set_wake_word_service(new_service):
                print(f"Wake-Word-Dienst erfolgreich auf {new_service} gewechselt")
            else:
                print(f"Fehler beim Wechseln des Wake-Word-Dienstes auf {new_service}")

        # Einstellungen speichern
        save_nightly_settings()

        # Wenn FastPlay geändert wurde, Programm beenden
        if fast_play_changed:
            print("🔄 FastPlay-Einstellung geändert - Programm wird beendet...")
            import threading
            def shutdown():
                import time
                time.sleep(1)  # Kurz warten, damit Response noch gesendet wird
                os._exit(0)
            threading.Thread(target=shutdown).start()

        return jsonify({"status": "success"})
    except Exception as e:
        print(f"Fehler beim Speichern der Einstellungen: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.before_request
def check_authentication():
    """Prüft vor jeder Anfrage, ob der Benutzer authentifiziert ist."""
    # Ignoriere bestimmte Routen, die ohne Authentifizierung zugänglich sein müssen
    if request.path == '/home' or request.path == '/static/luna.js' or \
       request.path == '/login' or request.path.startswith('/static/') or \
       request.path == '/check_session' or request.path == '/calender' or \
       request.path == '/calendar' or request.path.startswith('/api/album-cover/'):
        return None
        
    # Prüfe, ob der Benutzer eingeloggt ist
    if not session.get('logged_in'):
        # Wenn AJAX-Anfrage, gib 401 zurück
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'error': 'Nicht authentifiziert. Bitte melde dich an.'}), 401
        # Ansonsten leite zur Login-Seite um
        return redirect('/home')
    
    return None

@app.route('/reminders')
def reminders_page():
    """
    Zeigt die Luna Erinnerungen & Wecker Seite an.
    """
    try:
        # Prüfe, ob der Benutzer eingeloggt ist
        if not session.get('logged_in'):
            return redirect('/login')
            
        # HTML-Datei einlesen und zurückgeben
        with open("luna_reminders.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        
        return html_content
    except Exception as e:
        print(f"Fehler beim Laden der Erinnerungsseite: {str(e)}")
        return f"Fehler beim Laden der Erinnerungsseite: {str(e)}"

@app.route('/get_reminders', methods=['GET'])
def get_reminders():
    """Gibt alle aktiven Erinnerungen zurück."""
    if not session.get('logged_in'):
        return jsonify({"error": "Nicht angemeldet"}), 401
    
    try:
        reminders = []
        if os.path.exists(REMINDER_FILE):
            with open(REMINDER_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    reminders = json.loads(content)
        
        # Füge eine ID zu jeder Erinnerung hinzu (basierend auf Index)
        for i, reminder in enumerate(reminders):
            reminder['id'] = i
        
        return jsonify({"reminders": reminders})
    except Exception as e:
        print(f"Fehler beim Abrufen der Erinnerungen: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/add_reminder', methods=['POST'])
def add_reminder():
    """Fügt eine neue Erinnerung hinzu."""
    if not session.get('logged_in'):
        return jsonify({"error": "Nicht angemeldet"}), 401
    
    try:
        data = request.get_json()
        datetime_str = data.get('datetime')
        text = data.get('text')
        
        if not datetime_str or not text:
            return jsonify({"error": "Datum/Uhrzeit und Text sind erforderlich"}), 400
        
        # Lade vorhandene Erinnerungen
        reminders = []
        if os.path.exists(REMINDER_FILE):
            try:
                with open(REMINDER_FILE, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if content:
                        reminders = json.loads(content)
            except:
                reminders = []
        
        # Füge neue Erinnerung hinzu
        reminders.append({
            "datetime": datetime_str,
            "text": text,
            "chat_id": session.get('user_id', 'web')  # Füge Nutzer-ID oder 'web' als Quelle hinzu
        })
        
        # Speichere aktualisierte Erinnerungen
        with open(REMINDER_FILE, "w", encoding="utf-8") as f:
            json.dump(reminders, f, indent=4)
        
        return jsonify({"status": "success"})
    except Exception as e:
        print(f"Fehler beim Hinzufügen der Erinnerung: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/delete_reminder/<int:reminder_id>', methods=['DELETE'])
def delete_reminder(reminder_id):
    """Löscht eine Erinnerung anhand ihrer ID."""
    if not session.get('logged_in'):
        return jsonify({"error": "Nicht angemeldet"}), 401
    
    try:
        # Lade vorhandene Erinnerungen
        reminders = []
        if os.path.exists(REMINDER_FILE):
            with open(REMINDER_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    reminders = json.loads(content)
        
        # Prüfe, ob die ID gültig ist
        if reminder_id < 0 or reminder_id >= len(reminders):
            return jsonify({"error": "Ungültige Erinnerungs-ID"}), 400
        
        # Lösche die Erinnerung
        reminders.pop(reminder_id)
        
        # Speichere aktualisierte Erinnerungen
        with open(REMINDER_FILE, "w", encoding="utf-8") as f:
            json.dump(reminders, f, indent=4)
        
        return jsonify({"status": "success"})
    except Exception as e:
        print(f"Fehler beim Löschen der Erinnerung: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/get_timers', methods=['GET'])
def get_timers():
    """Gibt alle aktiven Wecker zurück."""
    if not session.get('logged_in'):
        return jsonify({"error": "Nicht angemeldet"}), 401
    
    try:
        timers = []
        if os.path.exists(TIMER_FILE_PATH):
            with open(TIMER_FILE_PATH, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    data = json.loads(content)
                    # Prüfe, ob es sich um eine Liste oder ein Dict handelt
                    if isinstance(data, dict):
                        timers = data.get("timers", [])
                    elif isinstance(data, list):
                        timers = data
        
        # Füge eine ID zu jedem Wecker hinzu (basierend auf Index)
        for i, timer in enumerate(timers):
            timer['id'] = i
        
        return jsonify({"timers": timers})
    except Exception as e:
        print(f"Fehler beim Abrufen der Wecker: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/add_timer', methods=['POST'])
def add_timer():
    """Fügt einen neuen Wecker hinzu."""
    if not session.get('logged_in'):
        return jsonify({"error": "Nicht angemeldet"}), 401
    
    try:
        data = request.get_json()
        timer_datetime = data.get('timer_datetime')
        label = data.get('label', 'Wecker')
        
        if not timer_datetime:
            return jsonify({"error": "Datum/Uhrzeit ist erforderlich"}), 400
        
        # Lade vorhandene Wecker
        timers = []
        if os.path.exists(TIMER_FILE_PATH):
            try:
                with open(TIMER_FILE_PATH, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if content:
                        data = json.loads(content)
                        # Prüfe, ob es sich um eine Liste oder ein Dict handelt
                        if isinstance(data, dict):
                            timers = data.get("timers", [])
                        elif isinstance(data, list):
                            timers = data
            except:
                timers = []
        
        # Füge neuen Wecker hinzu
        timers.append({
            "timer_datetime": timer_datetime,
            "label": label
        })
        
        # Sortiere Wecker nach Ablaufzeit
        timers.sort(key=lambda x: x["timer_datetime"])
        
        # Speichere aktualisierte Wecker
        with open(TIMER_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(timers, f, indent=4)
        
        return jsonify({"status": "success"})
    except Exception as e:
        print(f"Fehler beim Hinzufügen des Weckers: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/luna/set_volume', methods=['POST'])
def set_volume():
    """Setzt die Systemlautstärke und die Spotify-Gerätelautstärke auf den angegebenen Wert.
    Erwartet einen JSON-Body mit 'volume' als Wert zwischen 0 und 100.
    """
    try:
        # Get volume level from request
        data = request.json
        volume_level = data.get('volume')
        
        if volume_level is None:
            return jsonify({
                'success': False,
                'error': 'Missing volume parameter'
            }), 400
        
        # Convert to integer if needed
        try:
            volume_level = int(volume_level)
            # Ensure volume is within valid range
            if volume_level < 0 or volume_level > 100:
                return jsonify({
                    'success': False,
                    'error': 'Volume must be between 0 and 100'
                }), 400
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'Volume must be a number'
            }), 400
        
        # Process volume level - Systemlautstärke setzen
        print(f"Setting system volume to {volume_level}%")
        
        # Setze auch die Spotify-Gerätelautstärke, falls Spotify verbunden ist
        spotify_result = None
        try:
            # Erstelle einen neuen Event-Loop, wenn keiner existiert
            try:
                loop = asyncio.get_event_loop()
            except RuntimeError:
                # Wenn kein Event-Loop im aktuellen Thread existiert, erstelle einen neuen
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
            # Rufe die vorhandene Funktion asynchron auf
            spotify_result = loop.run_until_complete(set_spotify_volume(volume_level))
            print(f"Spotify volume set: {spotify_result}")
        except Exception as spotify_error:
            print(f"Error setting Spotify volume: {spotify_error}")
            # Fehler bei Spotify ignorieren, da wir trotzdem die Systemlautstärke setzen wollen
        
        return jsonify({
            'success': True,
            'volume': volume_level,
            'spotify_result': spotify_result
        })
    except Exception as e:
        print(f"Error setting volume: {e}")
        return jsonify({
            'success': False,
            'error': f'Error setting volume: {str(e)}'
        }), 500

@app.route('/delete_timer/<int:timer_id>', methods=['DELETE'])
def delete_timer(timer_id):
    """Löscht einen Wecker anhand seiner ID."""
    if not session.get('logged_in'):
        return jsonify({"error": "Nicht angemeldet"}), 401
    
    try:
        # Lade vorhandene Wecker
        timers = []
        if os.path.exists(TIMER_FILE_PATH):
            with open(TIMER_FILE_PATH, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    data = json.loads(content)
                    # Prüfe, ob es sich um eine Liste oder ein Dict handelt
                    if isinstance(data, dict):
                        timers = data.get("timers", [])
                    elif isinstance(data, list):
                        timers = data
        
        # Prüfe, ob die ID gültig ist
        if timer_id < 0 or timer_id >= len(timers):
            return jsonify({"error": "Ungültige Wecker-ID"}), 400
        
        # Lösche den Wecker
        timers.pop(timer_id)
        
        # Speichere aktualisierte Wecker
        with open(TIMER_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(timers, f, indent=4)
        
        return jsonify({"status": "success"})
    except Exception as e:
        print(f"Fehler beim Löschen des Weckers: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/luna/command', methods=['POST'])
def handle_luna_command():
    """Verarbeitet Befehle von der Luna App."""
    if not request.is_json:
        return jsonify({"error": "Nur JSON-Anfragen erlaubt"}), 400
    
    data = request.get_json()
    command = data.get('command')
    parameters = data.get('parameters', {})
    
    # Hier können Sie die Befehle verarbeiten und entsprechende Funktionen aufrufen
    # Beispiel:
    if command == 'play_song':
        asyncio.run(play_song_simple_handler(parameters.get('song_name'), False, parameters.get('artist_name')))
        return jsonify({"status": "success"})
    elif command == 'set_timer':
        asyncio.run(parse_and_set_timer(parameters.get('timer_text')))
        return jsonify({"status": "success"})
    # Fügen Sie hier weitere Befehle hinzu
    
    return jsonify({"error": "Unbekannter Befehl"}), 400

async def get_chatGPT_answer_for_amy(user_prompt):
    """Spezielle Version von get_chatGPT_answer für Amy-Delegation mit Telegram-Output statt TTS."""
    global current_model, chat_history, text_to_speech_enabled
    
    # Speichere den ursprünglichen TTS-Status
    original_tts_state = text_to_speech_enabled
    
    try:
        # Deaktiviere TTS für Amy-Delegation
        text_to_speech_enabled = False
        
        # Markiere die Nachricht als von Amy kommend
        amy_marked_prompt = f"Nachricht von Amy: {user_prompt}"
        
        # Verarbeite die Anfrage normal aber mit Amy-Markierung
        result = await get_chatGPT_answer(amy_marked_prompt)
        
        # Sende Telegram-Nachricht statt TTS
        if result:
            telegram_message = f"🤖 Ich hab in Amys Namen gehandelt. Hier ist meine Nachricht:\n\n{result}"
            await send_amy_delegation_telegram(telegram_message)
        
        return result
        
    finally:
        # Stelle den ursprünglichen TTS-Status wieder her
        text_to_speech_enabled = original_tts_state

async def send_amy_delegation_telegram(message):
    """Sendet eine Telegram-Nachricht für Amy-Delegation."""
    try:
        # Verwende die gleiche Chat-ID Logik wie send_telegram_notification
        chat_id = CONFIG.get('telegram_chat_id')
        if not chat_id:
            # Fallback: Verwende die großgeschriebene Version
            chat_id = CONFIG.get('TELEGRAM_CHAT_ID')
        
        # Zusätzlicher Fallback: Verwende eine bekannte Chat-ID falls verfügbar
        if not chat_id or chat_id == 'your_telegram_chat_id':
            # Verwende die Chat-ID aus der luna.html als Fallback
            chat_id = '7796005334'
            print(f"Verwende Fallback Chat-ID: {chat_id}")
        
        if chat_id and telegram_app:
            await telegram_app.bot.send_message(
                chat_id=chat_id,
                text=message
            )
            print(f"Amy-Delegation Telegram-Nachricht gesendet: {message[:100]}...")
        else:
            print(f"Telegram nicht verfügbar - Amy-Delegation Nachricht: {message}")
    except Exception as e:
        print(f"Fehler beim Senden der Amy-Delegation Telegram-Nachricht: {e}")
        print(f"Amy-Delegation Nachricht (Fehler): {message}")

@app.route('/api/luna/command', methods=['POST'])
def handle_amy_delegation():
    """Verarbeitet delegierte Aufgaben von Amy mit Bearer-Token-Authentifizierung."""
    # Geheimer Token für die Authentifizierung
    SECRET_TOKEN = "luna_amy_secret_2024_secure_token"
    
    # 1. Token-Authentifizierung
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        # Sende Telegram-Benachrichtigung über unbefugten Zugriff
        try:
            asyncio.run(send_telegram_notification("Unbefugter Zugriffsversuch auf Luna-API: Kein Bearer-Token"))
        except Exception as e:
            print(f"Fehler beim Senden der Telegram-Benachrichtigung: {e}")
        return jsonify({"error": "Ungültiger Token"}), 401
    
    token = auth_header[7:]  # Entferne "Bearer " Präfix
    if token != SECRET_TOKEN:
        # Sende Telegram-Benachrichtigung über unbefugten Zugriff
        try:
            asyncio.run(send_telegram_notification("Unbefugter Zugriffsversuch auf Luna-API: Ungültiger Token"))
        except Exception as e:
            print(f"Fehler beim Senden der Telegram-Benachrichtigung: {e}")
        return jsonify({"error": "Ungültiger Token"}), 401
    
    # 2. JSON-Body validieren
    if not request.is_json:
        return jsonify({"error": "Nur JSON-Anfragen erlaubt"}), 400
    
    data = request.get_json()
    message = data.get('message')
    
    if not message:
        return jsonify({"error": "Nachricht fehlt"}), 400
    
    # 3. Nachricht an spezielle Amy-Delegation Funktion weiterleiten
    try:
        print(f"Amy-Delegation empfangen: {message}")
        result = asyncio.run(get_chatGPT_answer_for_amy(message))
        return jsonify({"response": result}), 200
    except Exception as e:
        print(f"Fehler bei der Verarbeitung der Amy-Delegation: {e}")
        return jsonify({"error": "Fehler bei der Verarbeitung"}), 500

async def send_telegram_notification(message):
    """Sendet eine Telegram-Benachrichtigung an den Admin."""
    try:
        # Verwende die gleiche Chat-ID Logik wie send_amy_delegation_telegram
        chat_id = CONFIG.get('telegram_chat_id')
        if not chat_id:
            # Fallback: Verwende die großgeschriebene Version
            chat_id = CONFIG.get('TELEGRAM_CHAT_ID')
        
        # Zusätzlicher Fallback: Verwende eine bekannte Chat-ID falls verfügbar
        if not chat_id or chat_id == 'your_telegram_chat_id':
            # Verwende die Chat-ID aus der luna.html als Fallback
            chat_id = '7796005334'
            print(f"Verwende Fallback Chat-ID: {chat_id}")
        
        if chat_id and telegram_app:
            await telegram_app.bot.send_message(
                chat_id=chat_id,
                text=message
            )
            print(f"Telegram-Benachrichtigung gesendet: {message}")
        else:
            print(f"Telegram nicht verfügbar - Chat-ID: {chat_id}, telegram_app: {telegram_app is not None}")
            print(f"Nachricht (nicht gesendet): {message}")
    except Exception as e:
        print(f"Fehler beim Senden der Telegram-Benachrichtigung: {e}")
        print(f"Nachricht (Fehler): {message}")

@app.route('/luna/text', methods=['POST'])
def handle_luna_text():
    """Verarbeitet Texteingaben von der Luna App wie Sprachbefehle."""
    if not request.is_json:
        return jsonify({"error": "Nur JSON-Anfragen erlaubt"}), 400
    
    data = request.get_json()
    text = data.get('text')
    
    if not text:
        return jsonify({"error": "Keine Texteingabe gefunden"}), 400
    
    # Verarbeite die Texteingabe
    try:
        # Markiere diese Anfrage als von der App kommend
        result = asyncio.run(process_app_message(text))
        return jsonify({"status": "success", "response": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/luna/send-to-telegram', methods=['POST'])
def handle_send_to_telegram():
    """Sendet eine Frage-Antwort-Kombination an Telegram."""
    if not request.is_json:
        return jsonify({"error": "Nur JSON-Anfragen erlaubt"}), 400
    
    data = request.get_json()
    user_message = data.get('userMessage')
    luna_message = data.get('lunaMessage')
    spotify_url = data.get('spotifyUrl')  # Optional: Spotify-Link falls verfügbar
    
    if not user_message or not luna_message:
        return jsonify({"error": "Frage und Antwort benötigt"}), 400
    
    try:
        # Formatiere die Telegram-Nachricht
        telegram_message = f"💬 Chat von der Website:\n\n🙋‍♀️ Frage: \"{user_message}\"\n\n🤖 Lunas Antwort: {luna_message}"
        
        # Füge Spotify-Link hinzu, falls verfügbar
        if spotify_url:
            telegram_message += f"\n\n🎵 Song-Link: {spotify_url}"
        
        # Sende die Nachricht an Telegram
        asyncio.run(send_telegram_notification(telegram_message))
        
        return jsonify({
            "status": "success", 
            "message": "Nachricht wurde erfolgreich an Telegram gesendet!"
        })
    except Exception as e:
        print(f"Fehler beim Senden an Telegram: {e}")
        return jsonify({"error": f"Fehler beim Senden: {str(e)}"}), 500

@app.route('/verarbeite/<nachricht>')
def verarbeite_nachricht(nachricht):
    """
    Verarbeitet eine Nachricht direkt aus der URL.
    Einfacher GET-Endpunkt für App Inventor und ähnliche Tools.
    Gibt die Antwort direkt als Text zurück, ohne JSON-Formatierung.
    """
    try:
        print(f"URL-Nachricht empfangen: {nachricht}")
        # Entscheide direkt, ob es ein bekannter einfacher Befehl ist
        if nachricht.lower() == 'hallo':
            return 'Hallo! Wie kann ich dir helfen?'
            
        # Verarbeite die Nachricht
        result = asyncio.run(process_app_message(nachricht))
        
        # Gib das Ergebnis direkt als Text zurück
        return result
    except Exception as e:
        print(f"Fehler bei URL-Anfrage: {str(e)}")
        return f"Fehler: {str(e)}"
 


@app.route('/hue/set_brightness', methods=['POST'])
def hue_set_brightness():
    """Setzt die Helligkeit eines Philips Hue Lichts"""
    try:
        data = request.json
        light_id = data.get('light_id')
        brightness = data.get('brightness')  # Wert zwischen 0-100
        
        if not light_id or brightness is None:
            return jsonify({'success': False, 'message': 'Licht-ID oder Helligkeit fehlt'})
        
        # Importiere Konfiguration und Funktionen
        from hue_functions import load_hue_config, set_light_brightness
        
        # Lade aktuelle Konfiguration
        config = load_hue_config()
        bridge_ip = config.get('bridge_ip')
        username = config.get('username')
        
        if not bridge_ip or not username:
            return jsonify({'success': False, 'message': 'Hue nicht konfiguriert'})
        
        # Setze Helligkeit
        result = set_light_brightness(bridge_ip, username, light_id, brightness)
        
        if result and not any('error' in item for item in result):
            return jsonify({'success': True, 'message': f'Helligkeit auf {brightness}% gesetzt', 'brightness': brightness})
        else:
            return jsonify({'success': False, 'message': f'Fehler beim Setzen der Helligkeit: {result}'})
            
    except Exception as e:
        print(f"Fehler bei Helligkeitseinstellung: {str(e)}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/home')
def home():
    """
    Leitet zur Login-Seite weiter.
    """
    return redirect('/login')

@app.route('/login')
def login_page():
    """
    Zeigt die Luna Login-Seite an.
    """
    try:
        # HTML-Datei einlesen und zurückgeben
        with open("luna_login.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        
        return html_content
    except Exception as e:
        print(f"Fehler beim Laden der Login-Seite: {str(e)}")
        return f"Fehler beim Laden der Login-Seite: {str(e)}"

@app.route('/chat')
def chat_page():
    """
    Zeigt die Luna Chat-Seite an.
    """
    try:
        # Prüfe, ob der Benutzer eingeloggt ist
        if not session.get('logged_in'):
            return redirect('/login')
            
        # HTML-Datei einlesen und zurückgeben
        with open("luna_chat.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        
        return html_content
    except Exception as e:
        print(f"Fehler beim Laden der Chat-Seite: {str(e)}")
        return f"Fehler beim Laden der Chat-Seite: {str(e)}"

@app.route('/luna_settings_widget_new.html')
def settings_widget():
    """
    Zeigt das Settings-Widget an.
    """
    try:
        # Prüfe, ob der Benutzer eingeloggt ist
        if not session.get('logged_in'):
            return redirect('/login')
            
        # HTML-Datei einlesen und zurückgeben
        with open("luna_settings_widget_new.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        
        return html_content
    except Exception as e:
        print(f"Fehler beim Laden des Settings-Widgets: {str(e)}")
        return f"Fehler beim Laden des Settings-Widgets: {str(e)}"

@app.route('/luna_reminder_widget.html')
def reminders_widget():
    """
    Zeigt das Erinnerungen-Widget an.
    """
    try:
        # Prüfe, ob der Benutzer eingeloggt ist
        if not session.get('logged_in'):
            return redirect('/login')
            
        # HTML-Datei einlesen und zurückgeben
        with open("luna_reminder_widget.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        
        return html_content
    except Exception as e:
        print(f"Fehler beim Laden des Erinnerungen-Widgets: {str(e)}")
        return f"Fehler beim Laden des Erinnerungen-Widgets: {str(e)}"

@app.route('/luna_timer_widget.html')
def timers_widget():
    """
    Zeigt das Timer & Wecker-Widget an.
    """
    try:
        # Prüfe, ob der Benutzer eingeloggt ist
        if not session.get('logged_in'):
            return redirect('/login')
            
        # HTML-Datei einlesen und zurückgeben
        with open("luna_timer_widget.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        
        return html_content
    except Exception as e:
        print(f"Fehler beim Laden des Timer-Widgets: {str(e)}")
        return f"Fehler beim Laden des Timer-Widgets: {str(e)}"
    """
    Zeigt das Settings-Widget an.
    """
    try:
        # Prüfe, ob der Benutzer eingeloggt ist
        if not session.get('logged_in'):
            return redirect('/login')
            
        # HTML-Datei einlesen und zurückgeben
        with open("luna_settings_widget_new.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        
        return html_content
    except Exception as e:
        print(f"Fehler beim Laden des Settings-Widgets: {str(e)}")
        return f"Fehler beim Laden des Settings-Widgets: {str(e)}"

@app.route('/verarbeiteweb/<nachricht>')
def verarbeite_web_nachricht(nachricht):
    try:
        # Prüfe, ob der Benutzer eingeloggt ist
        if not session.get('logged_in'):
            return jsonify({'error': 'Nicht authentifiziert. Bitte melde dich an.'}), 401

        # Nachricht verarbeiten
        response = asyncio.run(process_web_message(nachricht))
        return jsonify(response)  # Gibt das komplette Antwort-Dictionary zurück
    except Exception as e:
        return jsonify({'error': str(e), 'album_cover': None}), 500

# Route für die Anmeldung (POST-Methode für API-Anfragen)
@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        # Überprüfe die Anmeldedaten
        if username == LOGIN_CREDENTIALS['username'] and password == LOGIN_CREDENTIALS['password']:
            # Setze die Session-Variable
            session['logged_in'] = True
            session.permanent = True  # Session bleibt auch nach Browserschließung bestehen
            
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Ungültiger Benutzername oder Passwort'}), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Route für die Abmeldung
@app.route('/logout')
def logout():
    # Lösche die Session-Variable
    session.pop('logged_in', None)
    return redirect(url_for('login_page'))

# Route zum Überprüfen des Anmeldestatus
@app.route('/check_session')
def check_session():
    return jsonify({'logged_in': session.get('logged_in', False)})

# Route für das Smarthome-Panel
@app.route('/panel')
@login_required
def panel_page():
    # Direkt aus dem Hauptverzeichnis senden
    return send_file('luna_panel.html')

# Philips Hue-Endpoints
@app.route('/hue/set_ip', methods=['POST'])
@login_required
def set_hue_ip():
    try:
        from hue_functions import save_hue_config, load_hue_config
        
        data = request.get_json()
        bridge_ip = data.get('bridge_ip')
        if not bridge_ip:
            return jsonify({'success': False, 'message': 'Bridge-IP fehlt'})
            
        config = load_hue_config()
        save_hue_config(bridge_ip, config.get('username'))
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/hue/connect', methods=['POST'])
@login_required
def connect_hue():
    try:
        from hue_functions import create_user, load_hue_config
        
        config = load_hue_config()
        bridge_ip = config.get('bridge_ip')
        if not bridge_ip:
            return jsonify({'success': False, 'message': 'Bitte zuerst die Bridge-IP einstellen'})
            
        result = create_user(bridge_ip)
        if isinstance(result, str) and result.startswith('Fehler'):
            return jsonify({'success': False, 'message': result})
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/hue/lights', methods=['GET'])
@login_required
def get_hue_lights():
    try:
        from hue_functions import get_lights, load_hue_config
        
        config = load_hue_config()
        bridge_ip = config.get('bridge_ip')
        username = config.get('username')
        
        if not bridge_ip or not username:
            return jsonify({'success': False, 'message': 'Hue Bridge nicht konfiguriert'})
            
        lights = get_lights(bridge_ip, username)
        if 'error' in lights:
            return jsonify({'success': False, 'message': lights['error']})
            
        return jsonify({'success': True, 'lights': lights})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/hue/toggle_light', methods=['POST'])
@login_required
def toggle_hue_light():
    try:
        from hue_functions import set_light_state, get_lights, load_hue_config
        
        data = request.get_json()
        light_id = data.get('light_id')
        turn_on = data.get('on', False)
        
        if not light_id:
            return jsonify({'success': False, 'message': 'Light-ID fehlt'})
            
        config = load_hue_config()
        bridge_ip = config.get('bridge_ip')
        username = config.get('username')
        
        if not bridge_ip or not username:
            return jsonify({'success': False, 'message': 'Hue Bridge nicht konfiguriert'})
            
        result = set_light_state(bridge_ip, username, light_id, turn_on)
        if 'error' in result[0] if isinstance(result, list) else result:
            error_msg = result[0]['error'] if isinstance(result, list) else result['error']
            return jsonify({'success': False, 'message': error_msg})
            
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# Neue Funktion zur Verarbeitung von Web-Nachrichten
async def process_web_message(text):
    """
    Verarbeitet Texteingaben von der Luna Webseite.
    
    Args:
        text (str): Der Text, der von der Webseite eingegeben wurde
        
    Returns:
        dict: Die Antwort des Systems als Text und ggf. zusätzliche Daten
    """
    print(f"Web-Nachricht empfangen: {text}")
    
    # Markiere die Nachricht als von der Webseite kommend
    web_text = add_web_marker(text)
    
    # Speichere den ursprünglichen TTS-Zustand
    global text_to_speech_enabled
    original_tts_state = text_to_speech_enabled
    
    # Deaktiviere TTS für die Web-Verarbeitung
    text_to_speech_enabled = False
    
    album_cover_url = None
    spotify_url = None
    track_name = None
    artist_name = None
    weather_widget_data = None
    settings_widget_data = None
    response_text = ""
    music_tool_used = False
    weather_tool_used = False
    settings_tool_used = False
    
    try:
        # Prüfe, ob es sich um einen definierten Befehl handelt
        command_result = await process_commands(web_text, disable_audio=True)
        
        # Prüfen, ob ein Musik-Tool, Wetter-Tool oder Settings-Tool verwendet wurde
        # Diese Prüfung muss an die tatsächliche Implementierung von process_commands angepasst werden
        # Hier nehmen wir an, dass wir erkennen können, wenn ein Tool verwendet wurde
        music_tool_used = check_if_music_tool_used(command_result, str(text))
        weather_tool_used = check_if_weather_tool_used(command_result, str(text))
        settings_tool_used = check_if_settings_tool_used(command_result, str(text))
        
        if command_result:
            response_text = command_result
        else:
            # Wenn kein definierter Befehl, sende an ChatGPT
            response = await get_chatGPT_answer(web_text)
            
            if response is None:
                response_text = "Ich konnte deine Anfrage leider nicht verarbeiten."
            else:
                # Falls response ein Tuple ist, extrahiere nur den Text
                if isinstance(response, tuple):
                    response_text = response[0]
                else:
                    response_text = str(response)
        
        # Wenn ein Song abgespielt wird, prüfe auf Album-Cover
        # 1. Wenn musikbezogene Schlüsselwörter enthalten sind
        # 2. ODER wenn das Musik-Tool-Flag gesetzt ist
        # 3. ODER wenn bestimmte Musik-Tool-Namen in der Antwort/Anfrage erkannt werden
        song_related_keywords = ["spiel", "musik", "lied", "song", "track", "album", "künstler", "playlist"]
        music_tool_names = ["getCurrentTrack", "playSong", "playSongSimple", "fastPlay", "addToQueue", "saveSongToMemorys", "startPlayback"]
        
        # Wetter-Tool-Erkennung
        weather_tool_names = ["getWeather"]
        weather_related_keywords = ["wetter", "temperatur", "regen", "sonne", "wolken", "wind", "vorhersage", "grad", "celsius"]
        
        # Settings-Tool-Erkennung
        settings_tool_names = ["openSettings"]
        settings_related_keywords = ["einstellungen", "settings", "konfiguration", "konfig", "setup", "webuntis", "nightly", "ki-modell", "modell"]
        
        # Prüfe auf Musik-Tool-Namen in der Antwort
        tool_name_found = False
        if isinstance(command_result, str):
            tool_name_found = any(tool_name.lower() in command_result.lower() for tool_name in music_tool_names)
        
        # Prüfe auch den ursprünglichen Text, falls das Tool dort erwähnt wird
        if not tool_name_found:
            # Speichere, welches Tool gefunden wurde (für die Ausgabe am Ende)
            found_tools = [tool_name for tool_name in music_tool_names if tool_name.lower() in text.lower()]
            tool_name_found = len(found_tools) > 0
            if tool_name_found:
                print(f"[TOOL DETECTION] Musikbezogene Tools erkannt im Text: {', '.join(found_tools)}")
        
        # Prüfe auf Wetter-Tool-Namen in der Antwort
        weather_tool_name_found = False
        if isinstance(command_result, str):
            weather_tool_name_found = any(tool_name.lower() in command_result.lower() for tool_name in weather_tool_names)
        
        # Prüfe auch den ursprünglichen Text, falls das Wetter-Tool dort erwähnt wird
        if not weather_tool_name_found:
            found_weather_tools = [tool_name for tool_name in weather_tool_names if tool_name.lower() in text.lower()]
            weather_tool_name_found = len(found_weather_tools) > 0
            if weather_tool_name_found:
                print(f"[TOOL DETECTION] Wetterbezogene Tools erkannt im Text: {', '.join(found_weather_tools)}")
        
        # Prüfe auf Settings-Tool-Namen in der Antwort
        settings_tool_name_found = False
        if isinstance(command_result, str):
            settings_tool_name_found = any(tool_name.lower() in command_result.lower() for tool_name in settings_tool_names)
        
        # Prüfe auch den ursprünglichen Text, falls das Settings-Tool dort erwähnt wird
        if not settings_tool_name_found:
            found_settings_tools = [tool_name for tool_name in settings_tool_names if tool_name.lower() in text.lower()]
            settings_tool_name_found = len(found_settings_tools) > 0
            if settings_tool_name_found:
                print(f"[TOOL DETECTION] Einstellungsbezogene Tools erkannt im Text: {', '.join(found_settings_tools)}")
        
        # Prüfe zusätzlich nach "was läuft" - Phrasen, die häufig mit getCurrentTrack verbunden sind
        current_song_phrases = ["was läuft", "aktueller song", "welcher song", "welches lied", "aktuelles lied"]
        found_phrases = [phrase for phrase in current_song_phrases if phrase in text.lower()]
        current_song_query = len(found_phrases) > 0
        if current_song_query:
            print(f"[TOOL DETECTION] Abfrage nach aktuellem Song erkannt: {', '.join(found_phrases)}")

        # Sammle alle Auslöser, die zum Abrufen von Album-Cover-Informationen führen
        keyword_match = any(keyword in text.lower() for keyword in song_related_keywords)
        triggers = []
        if keyword_match:
            matched_keywords = [kw for kw in song_related_keywords if kw in text.lower()]
            triggers.append(f"Musikbezogene Schlüsselwörter: {', '.join(matched_keywords)}")
        if music_tool_used_flag:
            triggers.append("Musik-Tool-Flag gesetzt")
        if tool_name_found:
            triggers.append("Musik-Tool im Text/Antwort erkannt")
        if current_song_query:
            triggers.append("Abfrage nach aktuellem Song")
            
        if keyword_match or music_tool_used_flag or tool_name_found or current_song_query:
            print(f"[ALBUM COVER] Abrufen von Album-Cover-Informationen ausgelöst durch: {' | '.join(triggers)}")
            await asyncio.sleep(1.5)  # Etwas längere Verzögerung, um sicherzustellen, dass der Song-Start verarbeitet wurde
            try:
                # Direkte Implementierung der Album-Cover-Funktion hier
                playback = await asyncio.get_event_loop().run_in_executor(
                    None, lambda: sp.current_playback()
                )
                
                if playback and playback.get('item'):
                    track = playback['item']
                    
                    # Spotify-URL des Songs erfassen
                    spotify_url = track.get('external_urls', {}).get('spotify')
                    
                    # Track-Name und Künstler erfassen
                    track_name = track.get('name')
                    artists = track.get('artists', [])
                    artist_name = ", ".join([artist['name'] for artist in artists]) if artists else None
                    
                    # Album-Cover-URL erfassen
                    if track.get('album') and track['album'].get('images') and len(track['album']['images']) > 0:
                        # Wähle das größte Bild (erste in der Liste)
                        album_cover_url = track['album']['images'][0]['url']
                        print(f"Album-Cover-URL gefunden: {album_cover_url}")
                        print(f"Spotify-URL gefunden: {spotify_url}")
            except Exception as e:
                print(f"Fehler beim Abrufen der Spotify-Informationen: {e}")
        
        # Wenn ein Wetter-Tool verwendet wurde, sammle Wetter-Widget-Daten
        weather_keyword_match = any(keyword in text.lower() for keyword in weather_related_keywords)
        weather_triggers = []
        if weather_keyword_match:
            matched_weather_keywords = [kw for kw in weather_related_keywords if kw in text.lower()]
            weather_triggers.append(f"Wetterbezogene Schlüsselwörter: {', '.join(matched_weather_keywords)}")
        if weather_tool_used:
            weather_triggers.append("Wetter-Tool-Flag gesetzt")
        if weather_tool_name_found:
            weather_triggers.append("Wetter-Tool im Text/Antwort erkannt")
            
        if weather_keyword_match or weather_tool_used or weather_tool_name_found:
            print(f"[WEATHER WIDGET] Sammeln von Wetter-Widget-Daten ausgelöst durch: {' | '.join(weather_triggers)}")
            try:
                # Extrahiere Stadt aus dem Text (einfache Heuristik)
                city = extract_city_from_text(text)
                if city:
                    print(f"[WEATHER WIDGET] Erkannte Stadt: {city}")
                    weather_data = await get_weather(city, 0)  # Aktuelles Wetter
                    if weather_data and "error" not in weather_data:
                        weather_widget_data = {
                            "city": weather_data.get("city"),
                            "temperature": weather_data.get("temperature"),
                            "description": weather_data.get("description"),
                            "icon": weather_data.get("icon"),
                            "humidity": weather_data.get("humidity"),
                            "wind_speed": weather_data.get("wind_speed"),
                            "feels_like": weather_data.get("feels_like")
                        }
                        print(f"[WEATHER WIDGET] Wetter-Widget-Daten gesammelt für {city}")
                    else:
                        print(f"[WEATHER WIDGET] Fehler beim Abrufen der Wetterdaten: {weather_data.get('error', 'Unbekannter Fehler')}")
                else:
                    print("[WEATHER WIDGET] Keine Stadt im Text erkannt")
            except Exception as e:
                print(f"Fehler beim Sammeln der Wetter-Widget-Daten: {e}")
        
        # Sammle alle Auslöser, die zum Öffnen des Settings-Widgets führen
        settings_keyword_match = any(keyword in text.lower() for keyword in settings_related_keywords)
        settings_triggers = []
        if settings_keyword_match:
            matched_settings_keywords = [kw for kw in settings_related_keywords if kw in text.lower()]
            settings_triggers.append(f"Einstellungsbezogene Schlüsselwörter: {', '.join(matched_settings_keywords)}")
        if settings_tool_used:
            settings_triggers.append("Settings-Tool-Flag gesetzt")
        if settings_tool_name_found:
            settings_triggers.append("Settings-Tool im Text/Antwort erkannt")
            
        if settings_keyword_match or settings_tool_used or settings_tool_name_found:
            print(f"[SETTINGS WIDGET] Öffnen des Settings-Widgets ausgelöst durch: {' | '.join(settings_triggers)}")
            settings_widget_data = True  # Einfacher Flag, dass das Widget geöffnet werden soll
            
        # Fasse die verwendeten Tools und Trigger zusammen
        print("\n[ZUSAMMENFASSUNG]")
        print(f"Text: {text}")
        if command_result:
            print(f"Befehl verarbeitet: {command_result[:100]}..." if len(command_result) > 100 else f"Befehl verarbeitet: {command_result}")
        if album_cover_url:
            print(f"Album-Cover gefunden: {album_cover_url}")
            print(f"Track: {track_name or 'Unbekannt'} - Artist: {artist_name or 'Unbekannt'}")
        else:
            print("Kein Album-Cover gefunden")
        print("[ENDE ZUSAMMENFASSUNG]\n")
        
        return {
            "response": response_text,
            "album_cover": album_cover_url,
            "spotify_url": spotify_url,
            "track_name": track_name,
            "artist_name": artist_name,
            "weather_widget": weather_widget_data,
            "open_settings": settings_widget_data
        }
    except Exception as e:
        print(f"Fehler bei Web-Anfrage: {e}")
        return {
            "response": f"Es gab einen Fehler: {str(e)}",
            "album_cover": None,
            "spotify_url": None,
            "track_name": None,
            "artist_name": None,
            "weather_widget": None,
            "open_settings": None
        }
    finally:
        # Stelle den ursprünglichen TTS-Zustand wieder her
        text_to_speech_enabled = original_tts_state

def check_if_weather_tool_used(command_result, text):
    """Prüft, ob ein Wetter-Tool verwendet wurde."""
    if command_result is None:
        return False
    
    weather_indicators = ["getWeather", "weather", "wetter", "temperatur"]
    
    # Prüfe, ob command_result ein String ist
    command_lower = command_result.lower() if isinstance(command_result, str) else ""
    text_lower = text.lower() if isinstance(text, str) else ""
    
    return any(indicator in command_lower or indicator in text_lower for indicator in weather_indicators)

def check_if_settings_tool_used(command_result, text):
    """
    Überprüft, ob ein Settings-Tool bei der Verarbeitung der Anfrage verwendet wurde.
    
    Args:
        command_result: Das Ergebnis des process_commands-Aufrufs
        text: Der ursprüngliche Text der Anfrage
        
    Returns:
        bool: True wenn ein Settings-Tool verwendet wurde
    """
    global settings_tool_used_flag
    
    if settings_tool_used_flag:
        # Flag zurücksetzen nach dem Prüfen
        settings_tool_used_flag = False
        return True
    
    # Fallback: Prüfe auf Settings-bezogene Indikatoren im Text oder Ergebnis
    if command_result is None:
        return False
    
    settings_indicators = ["openSettings", "einstellungen", "settings", "konfiguration", "konfig"]
    
    # Prüfe, ob command_result ein String ist
    command_lower = command_result.lower() if isinstance(command_result, str) else ""
    text_lower = text.lower() if isinstance(text, str) else ""
    
    return any(indicator in command_lower or indicator in text_lower for indicator in settings_indicators)

def extract_city_from_text(text):
    """Extrahiert eine Stadt aus dem Text (einfache Heuristik)."""
    import re
    
    # Häufige deutsche Städte
    german_cities = [
        "berlin", "hamburg", "münchen", "köln", "frankfurt", "stuttgart", "düsseldorf", 
        "dortmund", "essen", "leipzig", "bremen", "dresden", "hannover", "nürnberg",
        "duisburg", "bochum", "wuppertal", "bielefeld", "bonn", "münster", "karlsruhe",
        "mannheim", "augsburg", "wiesbaden", "gelsenkirchen", "mönchengladbach", "braunschweig",
        "chemnitz", "kiel", "aachen", "halle", "magdeburg", "freiburg", "krefeld", "lübeck",
        "oberhausen", "erfurt", "mainz", "rostock", "kassel", "hagen", "potsdam", "saarbrücken",
        "hamm", "mülheim", "ludwigshafen", "leverkusen", "oldenburg", "osnabrück", "solingen",
        "heidelberg", "herne", "neuss", "darmstadt", "paderborn", "regensburg", "ingolstadt",
        "würzburg", "fürth", "wolfsburg", "offenbach", "ulm", "heilbronn", "pforzheim",
        "göttingen", "bottrop", "trier", "recklinghausen", "reutlingen", "bremerhaven",
        "koblenz", "bergisch gladbach", "jena", "remscheid", "erlangen", "moers", "siegen",
        "hildesheim", "salzgitter"
    ]
    
    text_lower = text.lower()
    
    # Suche nach Städten im Text
    for city in german_cities:
        if city in text_lower:
            return city.title()
    
    # Fallback: Suche nach Mustern wie "in [Stadt]" oder "für [Stadt]"
    patterns = [
        r'\bin\s+([A-ZÄÖÜ][a-zäöüß]+)',
        r'\bfür\s+([A-ZÄÖÜ][a-zäöüß]+)',
        r'\bvon\s+([A-ZÄÖÜ][a-zäöüß]+)',
        r'\baus\s+([A-ZÄÖÜ][a-zäöüß]+)',
        r'\b([A-ZÄÖÜ][a-zäöüß]+)\s+wetter',
        r'\bwetter\s+([A-ZÄÖÜ][a-zäöüß]+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            potential_city = match.group(1)
            # Filtere häufige Nicht-Städte aus
            if potential_city.lower() not in ['heute', 'morgen', 'gestern', 'aktuell', 'jetzt']:
                return potential_city
    
    # Standard-Fallback
    return "Berlin"

def add_web_marker(text, is_web=True):
    """Markiert einen Text als von der Webseite kommend für interne Verarbeitung."""
    if is_web:
        return f"[WEB] {text}"
    return text

# Globale Variable, um zu speichern, welches Musik-Tool zuletzt verwendet wurde
music_tool_used_flag = False

# Globale Variable, um zu speichern, ob ein Settings-Tool verwendet wurde
settings_tool_used_flag = False

def check_if_music_tool_used(command_result, text):
    """
    Überprüft, ob ein Musik-Tool bei der Verarbeitung der Anfrage verwendet wurde.
    
    Args:
        command_result: Das Ergebnis des process_commands-Aufrufs
        text: Der ursprüngliche Eingabetext
        
    Returns:
        bool: True, wenn ein Musik-Tool verwendet wurde, sonst False
    """
    global music_tool_used_flag
    
    # Wenn das Flag gesetzt ist, wurde ein Musik-Tool verwendet
    if music_tool_used_flag:
        # Setze das Flag zurück für die nächste Anfrage
        music_tool_used_flag = False
        return True
    
    # Fallback: Prüfe den Text auf musikbezogene Schlüsselwörter
    music_keywords = ["spiel", "musik", "lied", "song", "track", "album", "künstler", "playlist"]
    if any(keyword in text.lower() for keyword in music_keywords):
        return True
    
    return False

# Neue Funktion zur Verarbeitung von App-Nachrichten
async def process_app_message(text):
    """
    Verarbeitet Texteingaben von der Luna App.
    Ähnlich wie process_commands, aber speziell für die App.
    
    Args:
        text (str): Der Text, der von der App eingegeben wurde
        
    Returns:
        str: Die Antwort des Systems als Text
    """
    print(f"App-Nachricht empfangen: {text}")
    
    # Markiere die Nachricht als von der App kommend
    app_text = add_app_marker(text)
    
    # Speichere den ursprünglichen TTS-Zustand
    global text_to_speech_enabled
    original_tts_state = text_to_speech_enabled
    
    # Deaktiviere TTS für die App-Verarbeitung
    text_to_speech_enabled = False
    
    try:
        # Prüfe, ob es sich um einen definierten Befehl handelt
        command_result = await process_commands(app_text, disable_audio=True)
        
        if command_result:
            return command_result
        
        # Wenn kein definierter Befehl, sende an ChatGPT
        response = await get_chatGPT_answer(app_text)
        
        if response is None:
            return "Ich konnte deine Anfrage leider nicht verarbeiten."
        
        # Falls response ein Tuple ist, extrahiere nur den Text
        if isinstance(response, tuple):
            response = response[0]
            
        return str(response)
    except Exception as e:
        print(f"Fehler bei App-Anfrage: {e}")
        return f"Es gab einen Fehler: {str(e)}"
    finally:
        # Stelle den ursprünglichen TTS-Zustand wieder her
        text_to_speech_enabled = original_tts_state

def add_app_marker(text, is_app=True):
    """Markiert einen Text als von der App kommend für interne Verarbeitung."""
    if is_app:
        return f"[APP] {text}"
    return text

@app.route('/luna/status')
def get_luna_status():
    """Gibt den aktuellen Status des Systems zurück."""
    return jsonify({
        "status": "online",
        "current_track": current_track_info,
        "nightly_mode": nightly_settings["nightly_mode"],
        "fast_mode": fast_mode
    })

@app.route('/get_luna_settings')
def get_luna_settings():
    """Gibt die aktuellen Einstellungen zurück."""
    try:
        settings = {
            "untis": {
                "enabled": bool(nightly_settings.get("webuntis_username") and nightly_settings.get("webuntis_password")),
                "username": nightly_settings.get("webuntis_username", ""),
                "password": nightly_settings.get("webuntis_password", "")
            },
            "nightly": {
                "enabled": nightly_settings.get("nightly_mode", False),
                "wakeBeforeMinutes": nightly_settings.get("wake_before_minutes", 30),
                "workHour": nightly_settings.get("nightly_work_hour", 18),
                "workMinute": nightly_settings.get("nightly_work_minute", 0)
            },
            "gpt": {
                "use4o": GPT_CONFIG.get("use_4o", True),
                "autoStartMic": False,  # Wird aus Cookie gelesen
                "fastPlayEnabled": False  # Standardwert
            },
            "wake_word": {
                "service": nightly_settings.get("wake_word_service", WAKE_WORD_SERVICE)
            }
        }
        
        return jsonify(settings)
    except Exception as e:
        print(f"Fehler beim Laden der Einstellungen: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/save_luna_settings', methods=['POST'])
def save_luna_settings():
    """Speichert die Einstellungen."""
    data = request.get_json()
    
    # Untis-Einstellungen
    if "untis" in data:
        untis_data = data["untis"]
        nightly_settings["webuntis_username"] = untis_data.get("username", "")
        nightly_settings["webuntis_password"] = untis_data.get("password", "")
    
    # Nightly-Einstellungen
    if "nightly" in data:
        nightly_data = data["nightly"]
        nightly_settings["nightly_mode"] = nightly_data.get("enabled", False)
        nightly_settings["wake_before_minutes"] = nightly_data.get("wakeBeforeMinutes", 30)
        nightly_settings["nightly_work_hour"] = nightly_data.get("workHour", 18)
        nightly_settings["nightly_work_minute"] = nightly_data.get("workMinute", 0)
    
    # GPT-Einstellungen
    if "gpt" in data:
        gpt_data = data["gpt"]
        GPT_CONFIG["use_4o"] = gpt_data.get("use4o", True)
    
    # Wake-Word-Einstellungen
    if "wake_word" in data:
        wake_word_data = data["wake_word"]
        global WAKE_WORD_SERVICE
        new_service = wake_word_data.get("service", "rhino")
        if new_service in ["rhino", "porcupine"]:
            old_service = WAKE_WORD_SERVICE
            WAKE_WORD_SERVICE = new_service
            nightly_settings["wake_word_service"] = new_service  # In nightly_settings persistieren
            print(f"Wake-Word-Dienst gewechselt zu: {WAKE_WORD_SERVICE}")
            
            # Wenn sich der Dienst tatsächlich geändert hat, signalisiere Neustart
            if old_service != new_service:
                print(f"🔄 Wake-Word-Dienst geändert von {old_service} zu {new_service}")
                print("� Programm wird neu gestartet. Bitte warten Sie...")
                print("💡 Nach dem Neustart wird das neue Wake-Word-System aktiv sein.")
                
                # Speichere zuerst die Einstellungen
                save_nightly_settings()
                
                # Signalisiere Neustart
                global restart_requested
                restart_requested = True
                
                return jsonify({"success": True, "restart": True})
    
    # Speichere nightly_settings
    save_nightly_settings()
    
    return jsonify({"success": True})

@app.route('/calender')
def calender():
    """Rendert die Kalender-Seite ohne Anmeldung."""
    return render_template('luna_calendar.html')

@app.route('/api/album-cover/<track_id>')
def get_album_cover(track_id):
    """Holt das Album-Cover für einen Spotify Track."""
    global sp
    try:
        if not sp:
            return jsonify({'error': 'Spotify client not available'}), 500
        
        track = sp.track(track_id)
        if track and 'album' in track and 'images' in track['album'] and len(track['album']['images']) > 0:
            cover_url = track['album']['images'][0]['url']
            return jsonify({'cover_url': cover_url})
        else:
            return jsonify({'error': 'No album cover found'}), 404
    except Exception as e:
        print(f"Error fetching album cover: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/static/<path:filename>')
def serve_static(filename):
    """Serviert statische Dateien aus dem static-Ordner."""
    return send_from_directory('static', filename)

@app.route('/static/Kalender/<filename>')
def serve_kalender_image(filename):
    """Serviert Kalender-Bilder aus dem Kalender-Ordner."""
    return send_from_directory('Kalender', filename)

def run_flask():
    """Startet den Flask Server."""
    print(f" * Starte Flask Server auf http://localhost:{CONFIG['FLASK_PORT']}")
    app.run(host='0.0.0.0', port=CONFIG['FLASK_PORT'], use_reloader=False)

if __name__ == "__main__":
    try:
        # SCHRITT 1: Google Cloud deaktiviert - nutzen Groq
        print("🚀 SCHRITT 1: Google Cloud übersprungen (Groq aktiv)")
        # initialize_google_cloud_global()  # DEAKTIVIERT
        
        # Setze den ngrok Authtoken
        try:
            ngrok.set_auth_token(CONFIG['NGROK_AUTHTOKEN'])
            print(" * ngrok Authtoken gesetzt.")
        except Exception as e:
            print(f"Fehler beim Setzen des ngrok Authtokens: {e}")
            exit()

        # Starte Flask in einem separaten Thread
        flask_thread = threading.Thread(target=run_flask)
        flask_thread.daemon = True
        flask_thread.start()

        # Warte kurz, bis Flask gestartet ist
        time.sleep(2)

        # Konfiguriere und starte den ngrok Tunnel
        conf.get_default().region = 'eu'

        try:
            print(f" * Versuche ngrok Tunnel zu öffnen für Port {CONFIG['FLASK_PORT']} mit Domain {CONFIG['STATIC_DOMAIN']}...")
            public_url = ngrok.connect(CONFIG['FLASK_PORT'], domain=CONFIG['STATIC_DOMAIN'])
            print(f" * ngrok Tunnel geöffnet: {public_url}")
            print("--- Server ist bereit ---")
            print("Drücke Strg+C zum Beenden.")

            # Starte den Haupt-Event-Loop
            asyncio.run(main())

        except KeyboardInterrupt:
            print("\n--- Server wird heruntergefahren ---")
        except Exception as e:
            print(f"\nFehler beim Starten oder Betreiben des ngrok Tunnels: {e}")
        finally:
            # Trenne alle ngrok Tunnel beim Beenden
            print(" * Schließe ngrok Tunnel...")
            try:
                # Beende alle ngrok-Prozesse
                ngrok.kill()
            except Exception as e:
                print(f"Fehler beim Schließen des Tunnels: {e}")
            print(" * Flask Thread wird beendet...")
            print("--- Server gestoppt ---")
            os._exit(0)

    except Exception as e:
        print(f"Fehler beim Starten des Servers: {e}")
        sys.exit(1)




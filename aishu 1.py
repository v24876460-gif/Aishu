import tkinter as tk
from tkinter import scrolledtext
import pyttsx3
import speech_recognition as sr
import os
import threading
import time
import subprocess
import psutil
import pygetwindow as gw

# ================= CONFIG =================
ASSISTANT_NAME = "Aishu"
AUTO_SLEEP_SECONDS = 120

engine = pyttsx3.init()
engine.setProperty('rate', 170)

assistant_active = False
last_activity_time = time.time()

# ================= SPEAK =================
def speak(text):
    global last_activity_time
    last_activity_time = time.time()
    output_box.insert(tk.END, f"{ASSISTANT_NAME}: {text}\n")
    output_box.see(tk.END)
    engine.say(text)
    engine.runAndWait()

# ================= LISTEN =================
def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.5)
        audio = r.listen(source)
    try:
        text = r.recognize_google(audio).lower()
        output_box.insert(tk.END, f"You: {text}\n")
        output_box.see(tk.END)
        return text
    except:
        return ""

# ================= SMART OPEN =================
def smart_open(target):
    target = target.lower().strip()

    app_map = {
        "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "paint": "mspaint.exe",
        "cmd": "cmd.exe",
        "explorer": "explorer.exe",
        "youtube": "https://www.youtube.com",
        "gmail": "https://mail.google.com",
        "google": "https://www.google.com"
    }

    # Switch if already open
    for window in gw.getAllTitles():
        if target in window.lower():
            try:
                gw.getWindowsWithTitle(window)[0].activate()
                speak(f"Switched to {target}")
                return
            except:
                pass

    # If mapped app
    if target in app_map:
        path = app_map[target]

        # Website
        if path.startswith("http"):
            subprocess.Popen(["start", "chrome", path], shell=True)
            speak(f"Opening {target}")
            return

        # Local EXE
        try:
            os.system(f'start "" "{path}"')
            speak(f"Opening {target}")
            return
        except:
            speak(f"Could not open {target}")
            return

    # Try generic EXE
    try:
        os.system(f'start "" "{target}.exe"')
        speak(f"Opening {target}")
        return
    except:
        pass

    # Fallback Google search
    url = f"https://www.google.com/search?q={target}"
    subprocess.Popen(["start", "chrome", url], shell=True)
    speak(f"Searching {target}")

# ================= CLOSE APP =================
def close_app(target):
    closed = False
    for proc in psutil.process_iter(['pid', 'name']):
        if proc.info['name'] and target in proc.info['name'].lower():
            proc.kill()
            closed = True
    if closed:
        speak(f"Closed {target}")
    else:
        speak(f"{target} not running")

# ================= SYSTEM CONTROL =================
def system_control(cmd):
    if "shutdown" in cmd:
        speak("Shutting down")
        os.system("shutdown /s /t 5")

    elif "restart" in cmd:
        speak("Restarting")
        os.system("shutdown /r /t 5")

    elif "lock" in cmd:
        speak("Locking computer")
        os.system("rundll32.exe user32.dll,LockWorkStation")

# ================= AUTO SLEEP =================
def auto_sleep_check():
    global assistant_active
    if assistant_active:
        if time.time() - last_activity_time > AUTO_SLEEP_SECONDS:
            assistant_active = False
            speak("Going to sleep")
    root.after(5000, auto_sleep_check)

# ================= COMMAND LOOP =================
def command_loop():
    global assistant_active
    speak("Supreme Control Protocol Activated")

    while True:
        cmd = listen()
        if not cmd:
            continue

        if "start assistant" in cmd:
            assistant_active = True
            speak("Activated")
            continue

        if "stop assistant" in cmd:
            assistant_active = False
            speak("Stopped")
            continue

        if not assistant_active:
            continue

        try:
            cmd = cmd.lower()

            # OPEN
            if cmd.startswith("open "):
                smart_open(cmd.replace("open ", "").strip())

            # CLOSE
            elif cmd.startswith("close "):
                close_app(cmd.replace("close ", "").strip())

            # PLAY (YouTube FIXED)
            elif "play" in cmd:
                query = cmd.replace("play", "")
                query = query.replace("on youtube", "")
                query = query.replace("in youtube", "")
                query = query.strip()

                if query == "":
                    speak("What should I play?")
                else:
                    url = f"https://www.youtube.com/results?search_query={query}"
                    subprocess.Popen(["start", "chrome", url], shell=True)
                    speak(f"Playing {query}")

            # SEARCH
            elif cmd.startswith("search "):
                query = cmd.replace("search ", "").strip()
                url = f"https://www.google.com/search?q={query}"
                subprocess.Popen(["start", "chrome", url], shell=True)
                speak(f"Searching {query}")

            # SYSTEM
            elif any(x in cmd for x in ["shutdown", "restart", "lock"]):
                system_control(cmd)

            else:
                speak("Command not recognized")

        except Exception as e:
            print("ERROR:", e)
            speak("System error")

# ================= UI =================
def open_dashboard():
    global root, output_box
    root = tk.Tk()
    root.title("AISHU - SUPREME CONTROL PROTOCOL")
    root.geometry("750x800")
    root.configure(bg="black")

    title = tk.Label(root, text="SUPREME CONTROL PROTOCOL",
                     fg="cyan", bg="black",
                     font=("Arial", 22, "bold"))
    title.pack(pady=10)

    output_box = scrolledtext.ScrolledText(
        root, width=95, height=40,
        bg="#111111", fg="white"
    )
    output_box.pack(pady=10)

    threading.Thread(target=command_loop, daemon=True).start()
    auto_sleep_check()
    root.mainloop()

# ================= START =================
open_dashboard()
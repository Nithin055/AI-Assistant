import subprocess
import wolframalpha
import pyttsx3
import tkinter
import json
import random
import speech_recognition as sr
import datetime
import wikipedia
import webbrowser
import os
import winshell
import feedparser
import smtplib
import ctypes
import time
import requests
import shutil
import playsound
from bs4 import BeautifulSoup
from urllib.request import urlopen

CONFIG_FILE = 'config.json'

def load_config():
    with open(CONFIG_FILE, 'r') as f:
        return json.load(f)

config = load_config()

engine = pyttsx3.init('sapi5')
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)

# --- Non-blocking speech and queue system ---
_speech_queue = []

def speak_worker():
    """Processes the speech queue in a separate thread."""
    while True:
        if _speech_queue:
            text = _speech_queue.pop(0)
            # Schedule the GUI update to happen in the main thread
            chat_widget.master.after(0, _add_assistant_text, text)
            engine.say(text)
            engine.runAndWait()
        time.sleep(0.1)

def _add_assistant_text(text):
    update_chat_window(chat_widget, f"Assistant: {text}", "assistant")

def speak(audio):
    _speech_queue.append(audio)

def wishMe():
    hour = int(datetime.datetime.now().hour)
    if hour >= 0 and hour < 12:
        speak("Good Morning Sir !")
    elif hour >= 12 and hour < 18:
        speak("Good Afternoon Sir !")
    else:
        speak("Good Evening Sir !")

    speak(f"I am your Assistant, {config['assistant_name']}")

def usrname():
    speak("What should I call you, sir?")
    uname = takeCommand()
    speak(f"Welcome, Mister {uname}")
    config['user_name'] = uname
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=4)

    columns = shutil.get_terminal_size().columns
    print("#####################".center(columns))
    print(f"Welcome, Mr. {uname}".center(columns))
    print("#####################".center(columns))
    speak("How can I help you, Sir?")

def takeCommand():
    r = sr.Recognizer()
    r.dynamic_energy_threshold = True # Make recognition more adaptive

    with sr.Microphone() as source:
        print("Calibrating for ambient noise...")
        r.adjust_for_ambient_noise(source, duration=0.5)
        print("Listening...")
        r.pause_threshold = 0.6
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=10)
        except sr.WaitTimeoutError:
            speak("I didn't hear anything. Please try again.")
            return "None"

    try:
        print("Recognizing...")
        query = r.recognize_google(audio, language='en-in')
        print(f"User said: {query}\n")
    except sr.UnknownValueError:
        speak("I couldn't understand that. Could you please repeat?")
        return "None"
    except Exception as e:
        print(e)
        print("Unable to Recognize your voice.")
        return "None"
    return query

def get_news():
    try:
        jsonObj = urlopen(f"https://newsapi.org/v1/articles?source=the-times-of-india&sortBy=top&apiKey={config['news_api_key']}")
        data = json.load(jsonObj)
        i = 1
        speak('Here are some top news from The Times of India')
        print('=============== TIMES OF INDIA ===============\n')
        for item in data['articles']:
            print(f"{i}. {item['title']}\n")
            print(f"{item['description']}\n")
            speak(f"{i}. {item['title']}\n")
            i += 1
    except Exception as e:
        print(str(e))

def open_website(url):
    speak(f"Opening {url.split('.')[0]} in your browser.")
    webbrowser.open(url)

def tell_joke():
    try:
        response = requests.get("https://v2.jokeapi.dev/joke/Any?type=single")
        response.raise_for_status()
        joke_data = response.json()
        if not joke_data['error']:
            speak(joke_data['joke'])
        else:
            speak("I couldn't find a good joke right now, sorry.")
    except requests.exceptions.RequestException:
        speak("I'm having trouble connecting to the joke factory. Please try again later.")

def calculate(query):
    client = wolframalpha.Client(config['wolframalpha_api_id'])
    indx = query.lower().split().index('calculate')
    query = query.split()[indx + 1:]
    res = client.query(' '.join(query))
    answer = next(res.results).text
    print(f"The answer is {answer}")
    speak(f"The answer is {answer}")

def answer_question(query):
    # First, try to get a direct answer from Wikipedia
    try:
        speak("Let me check that for you...")
        search_term = query.replace("what is", "").replace("who is", "").replace("tell me about", "").strip()
        summary = wikipedia.summary(search_term, sentences=2)
        speak(summary)
    except Exception:
        # If Wikipedia fails, fall back to a general web search
        search_internet(query)

def write_note():
    speak("What should I write, sir?")
    note = takeCommand()
    with open('notes.txt', 'w') as file:
        speak("Sir, should I include the date and time?")
        snfm = takeCommand()
        if 'yes' in snfm or 'sure' in snfm:
            strTime = datetime.datetime.now().strftime("%H:%M:%S")
            file.write(f"{strTime} :- {note}")
        else:
            file.write(note)

def open_chrome_safely():
    speak("Opening Google in your browser.")
    try:
        webbrowser.open("http://www.google.com")
    except Exception as e:
        print(f"Failed to open browser. Error: {e}")
        speak("I couldn't open your web browser.")

def play_music(query):
    music_dir = config.get('music_directory')
    if not music_dir or not os.path.exists(music_dir):
        speak("Sorry, the music directory is not configured correctly.")
        return

    songs = os.listdir(music_dir)
    if not songs:
        speak("I couldn't find any songs in your music directory.")
        return

    # Try to find a specific song
    search_term = query.lower().replace("play", "").replace("music", "").replace("song", "").strip()
    if search_term:
        found_songs = [song for song in songs if search_term in song.lower()]
        if found_songs:
            song_to_play = random.choice(found_songs)
            speak(f"Playing {song_to_play.split('.')[0]}")
            os.startfile(os.path.join(music_dir, song_to_play))
            return

    # If no specific song is found, play a random one
    speak("Playing a random song from your library.")
    os.startfile(os.path.join(music_dir, random.choice(songs)))


def search_internet(query):
    # Check for intent to search in a browser
    if "in chrome" in query or "on google" in query:
        search_triggers = ['search for', 'in chrome', 'on google', 'search', 'look up', 'find']
        search_term = query
        for trigger in search_triggers:
            search_term = search_term.replace(trigger, "")
        search_term = search_term.strip()
        if not search_term:
            speak("What would you like me to search for in your browser?")
            return
        
        url = f"https://www.google.com/search?q={search_term}"
        speak(f"Searching for {search_term} in your browser.")
        webbrowser.open(url)
        return

    # Default behavior: perform a web search using DuckDuckGo's Instant Answer API
    search_triggers = ['search for', 'search', 'look up', 'find', 'what is', 'who is', 'tell me about']
    search_term = query
    for trigger in search_triggers:
        search_term = search_term.replace(trigger, "")
    search_term = search_term.strip()
    if not search_term:
        speak("What would you like me to search for?")
        return

    try:
        url = f"https://api.duckduckgo.com/?q={search_term}&format=json"
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        search_results = response.json()

        if search_results.get("AbstractText"):
            speak(search_results["AbstractText"])
        elif search_results.get("RelatedTopics") and search_results["RelatedTopics"][0].get("Text"):
            speak(search_results["RelatedTopics"][0]["Text"])
        else:
            speak(f"Sorry, I couldn't find any results for {search_term}.")

    except Exception as e:
        speak("Sorry, I encountered an error while searching the web.")
        print(f"Error: {e}")

# Using individual keywords for flexible matching
COMMANDS = {
    ('wikipedia', 'what is', 'who is', 'tell me about'): answer_question,
    ('youtube',): lambda: open_website("youtube.com"),
    ('google',): lambda: open_website("google.com"),
    ('stackoverflow',): lambda: open_website("stackoverflow.com"),
    ('music', 'song'): play_music,
    ('time',): lambda: speak(f"Sir, the time is {datetime.datetime.now().strftime('%H:%M:%S')}"),
    ('launch chrome', 'open chrome'): open_chrome_safely,
    ('joke',): tell_joke,
    ('calculate', 'compute'): calculate,
    ('search', 'find', 'look up'): search_internet,
    ('news', 'headlines'): get_news,
    ('lock',): lambda: ctypes.windll.user32.LockWorkStation(),
    ('shutdown',): lambda: subprocess.call(["shutdown", "/s"]),
    ('recycle bin',): lambda: winshell.recycle_bin().empty(confirm=False, show_progress=False, sound=True),
    ('restart', 'reboot'): lambda: subprocess.call(["shutdown", "/r"]),
    ('hibernate',): lambda: subprocess.call("shutdown /h"),
    ('log off', 'sign out'): lambda: subprocess.call(["shutdown", "/l"]),
    ('note',): write_note,
}

import threading

# --- GUI Functions ---
def update_chat_window(chat_widget, message, tag=None):
    chat_widget.config(state=tkinter.NORMAL)
    if tag:
        chat_widget.insert(tkinter.END, message + "\n", tag)
    else:
        chat_widget.insert(tkinter.END, message + "\n")
    chat_widget.config(state=tkinter.DISABLED)
    chat_widget.see(tkinter.END)

def process_command(query, chat_widget):
    # Remove the "typing..." indicator
    chat_widget.config(state=tkinter.NORMAL)
    chat_widget.delete("end-2l", "end-1l") # Deletes the last line
    chat_widget.config(state=tkinter.DISABLED)

    update_chat_window(chat_widget, f"You: {query}", "user")

    if 'exit' in query:
        speak("Thanks for giving me your time")
        # Safely close the GUI window
        chat_widget.master.destroy()
        return

    found_command = False
    # Intelligent command matching
    for keywords, function in COMMANDS.items():
        if any(keyword in query for keyword in keywords):
            # Pass the query to functions that need it
            if function in [play_music, answer_question, calculate, search_internet]:
                function(query)
            else:
                function()

            found_command = True
            break # Exit the inner loop once a keyword is matched
        if found_command:
            break # Exit the outer loop once a command is executed
    
    if not found_command:
        # If no specific command is found, perform a general web search as a last resort
        search_internet(query)

def listen_thread(chat_widget, listen_button):
    listen_button.config(state=tkinter.DISABLED, text="Listening...")
    query = takeCommand().lower()
    listen_button.config(state=tkinter.NORMAL, text="Listen")

    if query and query != "none":
        # Show a "typing..." indicator
        update_chat_window(chat_widget, "Assistant: ...", "typing")
        # Schedule the command processing to run in the main thread
        chat_widget.master.after(100, process_command, query, chat_widget)

if __name__ == '__main__':
    # --- GUI Setup ---
    window = tkinter.Tk()
    window.title("AI Assistant")
    window.geometry("700x600")

    global chat_widget
    chat_widget = tkinter.Text(window, wrap=tkinter.WORD, state=tkinter.DISABLED, font=("Arial", 11))
    chat_widget.tag_config("user", foreground="blue")
    chat_widget.tag_config("assistant", foreground="green")
    chat_widget.tag_config("typing", foreground="gray", font=("Arial", 11, "italic"))
    chat_widget.pack(padx=10, pady=10, expand=True, fill=tkinter.BOTH)

    # Redirect print to the chat widget
    def redirect_print(text):
        update_chat_window(chat_widget, text)
    
    import sys
    class PrintRedirector:
        def __init__(self, widget):
            self.widget = widget
        def write(self, text):
            self.widget.master.after(0, redirect_print, text)
        def flush(self):
            pass
    
    sys.stdout = PrintRedirector(chat_widget)

    button_frame = tkinter.Frame(window)
    button_frame.pack(pady=10)

    listen_button = tkinter.Button(button_frame, text="Listen", command=lambda: threading.Thread(target=listen_thread, args=(chat_widget, listen_button), daemon=True).start())
    listen_button.pack(side=tkinter.LEFT, padx=10)

    exit_button = tkinter.Button(button_frame, text="Exit", command=window.destroy)
    exit_button.pack(side=tkinter.RIGHT, padx=10)

    # --- Initial Startup in GUI ---
    def startup():
        playsound.playsound(config['power_up_sound'])
        playsound.playsound(config['startup_sound'])
        wishMe()
        if not config['user_name']:
            usrname()
        else:
            speak(f"Welcome back, {config['user_name']}")
            speak("How can I help you?")

    # Run startup and speech worker in separate threads to not freeze the GUI
    threading.Thread(target=startup, daemon=True).start()
    threading.Thread(target=speak_worker, daemon=True).start()


    window.mainloop()

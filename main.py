"""
Syntecxhub - Personal Voice Assistant
-------------------------------------
Listens to your voice (speech-to-text), understands simple commands
(rule mapping), and answers with a voice (text-to-speech).

Microphone input uses the "sounddevice" library (no PyAudio needed).
If the microphone does not work, the assistant switches to TEXT MODE
automatically, so it never crashes.
"""

import datetime
import platform
import random
import re
import subprocess
import webbrowser
from collections import deque

import numpy as np
import pyttsx3
import sounddevice as sd
import speech_recognition as sr

ASSISTANT_NAME = "Nova"

# Microphone settings
SAMPLE_RATE = 16000   # 16 kHz is good for speech
BLOCK_SIZE = 1024     # audio is read in small blocks

# ---------------------------------------------------------------------------
# Rules: what the assistant knows how to open
# ---------------------------------------------------------------------------
SITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "gmail": "https://mail.google.com",
    "github": "https://github.com",
    "linkedin": "https://www.linkedin.com",
    "chatgpt": "https://chat.openai.com",
}

# Windows apps (name -> command)
APPS = {
    "notepad": "notepad",
    "calculator": "calc",
    "paint": "mspaint",
    "command prompt": "cmd",
}

JOKES = [
    "Why did the computer go to the doctor? Because it caught a virus!",
    "Why do programmers prefer dark mode? Because light attracts bugs!",
    "Why was the computer cold? It left its Windows open!",
    "I would tell you a UDP joke, but you might not get it.",
]

SAMPLE_COMMANDS = [
    "what time is it",
    "what is today's date",
    "open youtube / google / gmail / github / linkedin",
    "open notepad / calculator / paint",
    "search for machine learning",
    "tell me a joke",
    "who are you",
    "help",
    "exit",
]


# ---------------------------------------------------------------------------
# Text to speech
# ---------------------------------------------------------------------------
def speak(text):
    """Print the reply and say it out loud. If speech fails, only print."""
    print(f"{ASSISTANT_NAME}: {text}")
    try:
        engine = pyttsx3.init()  # new engine each time = more reliable
        engine.setProperty("rate", 170)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except Exception as error:  # a speech engine problem should not stop the app
        print(f"[Voice output problem: {error}]")


# ---------------------------------------------------------------------------
# Speech to text
# ---------------------------------------------------------------------------
class MicrophoneUnavailable(Exception):
    """Raised when the microphone cannot be used."""


def get_level(block):
    """How loud is this small piece of audio?"""
    return float(np.sqrt(np.mean(block.astype(np.float32) ** 2)))


def record_audio(max_wait=6, max_phrase=10, silence_limit=1.0):
    """
    Record from the microphone until the person stops talking.
    Returns sr.AudioData, or None if nobody spoke.
    Raises MicrophoneUnavailable if the microphone cannot be opened.
    """
    block_seconds = BLOCK_SIZE / SAMPLE_RATE
    try:
        with sd.InputStream(
            samplerate=SAMPLE_RATE, channels=1, dtype="int16", blocksize=BLOCK_SIZE
        ) as stream:
            # Step 1: listen to the room for half a second (background noise)
            noise_levels = []
            for _ in range(int(0.5 / block_seconds) + 1):
                block, _ = stream.read(BLOCK_SIZE)
                noise_levels.append(get_level(block))
            threshold = max(float(np.mean(noise_levels)) * 2.5, 400.0)

            print("\nListening... (speak now)")

            # Step 2: wait for speech, then record until silence
            pre_roll = deque(maxlen=3)  # keeps the start of the first word
            frames = []
            started = False
            waited = 0.0
            recorded = 0.0
            silent_time = 0.0

            while True:
                block, _ = stream.read(BLOCK_SIZE)
                level = get_level(block)

                if not started:
                    pre_roll.append(block)
                    waited += block_seconds
                    if level > threshold:
                        started = True
                        frames = list(pre_roll)
                    elif waited >= max_wait:
                        return None  # nobody spoke
                else:
                    frames.append(block)
                    recorded += block_seconds
                    if level > threshold:
                        silent_time = 0.0
                    else:
                        silent_time += block_seconds
                    if silent_time >= silence_limit or recorded >= max_phrase:
                        break
    except (sd.PortAudioError, ValueError, OSError) as error:
        raise MicrophoneUnavailable(str(error))

    audio_bytes = np.concatenate(frames).tobytes()
    return sr.AudioData(audio_bytes, SAMPLE_RATE, 2)  # 2 bytes = 16-bit audio


def listen():
    """
    Listen from the microphone and return the text.
    Returns None if nothing was understood.
    Raises MicrophoneUnavailable if there is no working microphone.
    """
    audio = record_audio()
    if audio is None:
        speak("I did not hear anything. Please try again.")
        return None

    recognizer = sr.Recognizer()
    try:
        text = recognizer.recognize_google(audio)
        print(f"You: {text}")
        return text
    except sr.UnknownValueError:
        speak("Sorry, I could not understand that. Please say it again.")
    except sr.RequestError:
        speak("I cannot reach the speech service. Please check your internet.")
    return None


def get_text_command():
    """Text mode: type the command with the keyboard."""
    try:
        text = input("\nYou (type): ").strip()
        return text if text else None
    except (EOFError, KeyboardInterrupt):
        return "exit"


# ---------------------------------------------------------------------------
# Actions
# ---------------------------------------------------------------------------
def tell_time():
    now = datetime.datetime.now().strftime("%I:%M %p")
    return f"The time is {now}."


def tell_date():
    today = datetime.datetime.now().strftime("%A, %d %B %Y")
    return f"Today is {today}."


def open_site(command):
    for name, url in SITES.items():
        if name in command:
            try:
                webbrowser.open(url)
                return f"Opening {name}."
            except Exception:
                return f"Sorry, I could not open {name}."
    return None


def open_app(command):
    for name, cmd in APPS.items():
        if name in command:
            if platform.system() != "Windows":
                return "Opening apps is only supported on Windows in this version."
            try:
                subprocess.Popen(cmd, shell=True)
                return f"Opening {name}."
            except Exception:
                return f"Sorry, I could not open {name}."
    return None


def search_web(command):
    query = re.sub(r"^(search for|search|google|look up)\s*", "", command).strip()
    if not query:
        return "What would you like me to search for?"
    try:
        webbrowser.open("https://www.google.com/search?q=" + query.replace(" ", "+"))
        return f"Searching Google for {query}."
    except Exception:
        return "Sorry, I could not open the browser."


def show_help():
    print("\nSample commands:")
    for item in SAMPLE_COMMANDS:
        print(f"  - {item}")
    return "You can ask me the time, the date, open websites or apps, search the web, or hear a joke."


# ---------------------------------------------------------------------------
# Rule mapping: command text -> action
# ---------------------------------------------------------------------------
def handle_command(command):
    """
    Returns (reply, keep_running).
    keep_running = False means the assistant should stop.
    """
    command = command.lower().strip()

    if any(word in command for word in ("exit", "quit", "stop", "bye", "goodbye")):
        return "Goodbye! Have a nice day.", False

    if command.startswith(("search", "google", "look up")):
        return search_web(command), True

    if "help" in command or "what can you do" in command:
        return show_help(), True

    if "time" in command:
        return tell_time(), True

    if "date" in command or "day" in command:
        return tell_date(), True

    if command.startswith("open") or "launch" in command or "start" in command:
        reply = open_site(command) or open_app(command)
        if reply:
            return reply, True
        return "Sorry, I do not know how to open that. Say help to see what I can open.", True

    if "joke" in command:
        return random.choice(JOKES), True

    if "who are you" in command or "your name" in command:
        return f"I am {ASSISTANT_NAME}, your personal voice assistant.", True

    if "hello" in command or command == "hi" or "hey" in command:
        return "Hello! How can I help you?", True

    return "Sorry, I do not know that command yet. Say help to hear what I can do.", True


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------
def choose_mode():
    print("=" * 50)
    print(f"  {ASSISTANT_NAME} - Personal Voice Assistant")
    print("=" * 50)
    choice = input("Press Enter for VOICE mode, or type t for TEXT mode: ").strip().lower()
    return choice != "t"  # True = voice mode


def main():
    use_voice = choose_mode()
    speak(f"Hello, I am {ASSISTANT_NAME}. Say help to hear what I can do.")

    running = True
    while running:
        try:
            if use_voice:
                command = listen()
            else:
                command = get_text_command()
        except MicrophoneUnavailable:
            speak("I cannot use the microphone, so I switched to text mode.")
            use_voice = False
            continue
        except KeyboardInterrupt:
            speak("Goodbye!")
            break

        if not command:
            continue

        reply, running = handle_command(command)
        speak(reply)


if __name__ == "__main__":
    main()

# Syntecxhub Personal Voice Assistant

A simple Python voice assistant made for the **Syntecxhub AI Internship (Task 4, Project 1)**.

It listens to your voice, understands your command using simple rules, and answers back with a voice.

## Features

- **Speech-to-text** using the `SpeechRecognition` library (Google Web Speech API)
- **Microphone input** using `sounddevice` (no PyAudio or C++ build tools needed)
- **Rule-based command mapping** (open apps, search the web, tell the time)
- **Text-to-speech** using `pyttsx3` (works offline)
- **Error handling** for no microphone, no internet, unclear speech and unknown commands
- **Text mode** that starts automatically if the microphone does not work

## Project Files

| File | Purpose |
|------|---------|
| `main.py` | The full assistant program |
| `requirements.txt` | Libraries to install |
| `README.md` | This guide |

## How to Install

1. Install Python 3.9 or newer (tested on Windows).
2. Open a terminal in the project folder and run:

```bash
pip install -r requirements.txt
```

## How to Run

```bash
python main.py
```

Press **Enter** for voice mode, or type **t** for text mode.

> Voice mode needs a working microphone and an internet connection (for speech recognition).

## Sample Commands

| Say this | What happens |
|----------|--------------|
| "what time is it" | Tells the current time |
| "what is today's date" | Tells the date and day |
| "open youtube" | Opens YouTube in the browser |
| "open google / gmail / github / linkedin" | Opens that website |
| "open notepad / calculator / paint" | Opens that Windows app |
| "search for machine learning" | Searches Google |
| "tell me a joke" | Tells a random joke |
| "who are you" | The assistant introduces itself |
| "help" | Shows and says the commands list |
| "exit" / "bye" | Stops the assistant |

## Error Handling

- **No microphone found:** switches to text mode.
- **Nothing heard:** asks you to try again.
- **Speech not understood:** asks you to repeat.
- **No internet:** says it cannot reach the speech service.
- **Unknown command:** suggests saying "help".
- **Voice output problem:** prints the reply on screen instead.

## How It Works

1. `listen()` records audio from the microphone and converts it to text.
2. `handle_command()` checks the text against simple rules.
3. The matching action runs (open website, tell time, search, etc.).
4. `speak()` says the reply and prints it.

## Author

Alishba - Syntecxhub AI Internship

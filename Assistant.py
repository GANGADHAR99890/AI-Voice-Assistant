"""Andrew desktop assistant with an optional microphone interface."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
from urllib.parse import urlencode
from urllib.request import urlopen
import webbrowser

commands = json.loads(Path(__file__).with_name("commands.json").read_text(encoding="utf8"))["commands"]
sites = {
    "open_whatsapp": "web.whatsapp.com",
    "open_youtube": "www.youtube.com",
    "open_netflix": "www.netflix.com",
    "open_google": "www.google.com",
    "open_github": "github.com/GANGADHAR99890/AI-Voice-Assistant",
}
engine = None


def speak(text):
    print(text)
    if engine is not None:
        engine.say(text)
        engine.runAndWait()


def listen():
    if engine is None:
        return input("> ").strip()
    import speech_recognition as sr
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        audio = recognizer.listen(source, phrase_time_limit=20)
    try:
        return recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        return ""
    except sr.RequestError as exc:
        raise SystemExit(f"Speech service unavailable: {exc}") from exc


def parse(text):
    text = " ".join(text.split()).rstrip("?!")
    for name, data in commands.items():
        for phrase in data["variations"]:
            if text.lower() == phrase.strip():
                return name, ""
    for name in ("weather", "search", "play", "open"):
        prefix = commands[name]["variations"][-1].strip() + " "
        if text.lower().startswith(prefix):
            return name, text[len(prefix):]
    return None, ""


def get_weather(city):
    key = os.getenv("OPENWEATHER_API_KEY")
    if not key:
        return "Set OPENWEATHER_API_KEY to use weather."
    query = urlencode(dict(q=city, appid=key, units="metric"))
    try:
        with urlopen("https://api.openweathermap.org/data/2.5/weather?" + query, timeout=8) as response:
            data = json.load(response)
        return f"{city}: {data['weather'][0]['description']}, {data['main']['temp']} °C"
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return "Weather unavailable. Check the city, connection and API key."


def take_pic():
    import cv2
    camera = cv2.VideoCapture(0)
    try:
        ok, frame = camera.read()
        path = dt.datetime.now().strftime("photo-%Y%m%d-%H%M%S-%f.jpg")
        if ok and cv2.imwrite(path, frame):
            return f"Saved {path}"
        return "Camera or photo storage unavailable."
    except cv2.error:
        return "Could not capture photo."
    finally:
        camera.release()


def note():
    speak("What should I write?")
    body = listen()
    speak("Choose a filename without the extension.")
    name = listen()
    if not body or not re.fullmatch(r"[\w -]{1,80}", name):
        return "Use a nonempty note and a simple filename."
    with open(name + ".txt", "x", encoding="utf8") as output:
        output.write(body)
    return f"Saved {name}.txt"


def handle_query(text):
    name, arg = parse(text)
    if name == "terminate":
        speak("Goodbye!")
        return False
    replies = {
        "greeting": commands["greeting"]["response"],
        "identity": "I'm Andrew, your virtual assistant.",
        "name": "My name is Andrew.",
        "time": dt.datetime.now().strftime("The time is %I:%M %p."),
        "date": dt.date.today().strftime("Today is %B %d, %Y."),
        "send_message": "Use open WhatsApp to compose and send a message.",
        "joke": "Why did the computer get cold? It left its Windows open.",
    }
    if name in sites or name in ("search", "play", "open"):
        if name in sites:
            url = "https://" + sites[name]
        elif not arg:
            speak("Please include a search term or song title.")
            return True
        elif name == "play":
            url = "https://www.youtube.com/results?" + urlencode({"search_query": arg})
        elif name == "open" and re.fullmatch(r"[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", arg):
            url = "https://" + arg
        else:
            url = "https://www.google.com/search?" + urlencode({"q": arg})
        speak("Opened browser." if webbrowser.open(url) else f"Visit {url}")
    elif name == "weather":
        speak(get_weather(arg) if arg else "Include a city in your question.")
    elif name == "note":
        speak(note())
    elif name == "take_pic":
        speak(take_pic())
    elif name == "conversation":
        for topic in ("color", "hobby", "movie", "food", "book", "genre of music"):
            speak(f"What's your favorite {topic}?")
            answer = listen()
            if not answer or answer.lower() in ("stop", "exit"):
                break
            speak(f"Thanks for telling me about {answer}.")
        speak("It was nice chatting with you!")
    else:
        speak(replies.get(name, "Try hello, what is the time, tell me a joke, or exit."))
    return True


def main():
    global engine
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--voice", action="store_true", help="use speech input and output")
    args = parser.parse_args()
    if args.voice:
        try:
            import speech_recognition
            import pyttsx3
            engine = pyttsx3.init()
        except (ImportError, OSError, RuntimeError) as exc:
            raise SystemExit(f"Voice setup failed: {exc}. See README.md.") from exc
    speak("Hello, I'm Andrew. Say or type exit to quit.")
    while True:
        try:
            text = listen()
            if not handle_query(text):
                break
        except (EOFError, KeyboardInterrupt):
            break
        except ImportError:
            speak("Install the optional dependencies in requirements.txt.")
        except FileExistsError:
            speak("That note already exists.")
        except (OSError, AttributeError) as exc:
            raise SystemExit(f"Device or file unavailable: {exc}") from exc


if __name__ == "__main__":
    main()

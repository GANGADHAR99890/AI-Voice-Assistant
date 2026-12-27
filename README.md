# Andrew voice assistant

Run from this directory with Python 3.12. Typed commands use only the standard library.

```sh
python Assistant.py
```

Try `hello`, `what is the time`, `what is the date`, `tell me a joke` and `exit`. See [commands.json](commands.json) for phrases.

| Command | What happens |
| --- | --- |
| search for tea | Opens Google results in the default browser |
| play jazz | Opens YouTube results for manual selection |
| open whatsapp | Opens WhatsApp Web for manual messaging |
| take a note | Prompts for text and a filename, then creates a new .txt file in the current directory |
| what is the weather in Delhi | Requires an OpenWeather key in the OPENWEATHER_API_KEY environment variable |
| take a pic | Saves a timestamped JPEG in the current directory using OpenCV |

## Optional microphone and camera

Use a virtual environment. PyAudio may require PortAudio development headers. Linux speech output may require eSpeak NG.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python Assistant.py --voice
```

Voice mode sends speech to Google for recognition. Grant microphone access only when ready. Use Ctrl+C to stop. Keep credentials and private notes out of Git.

## Tests

Run `python -m unittest` for offline checks.

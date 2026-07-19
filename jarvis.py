import speech_recognition as sr
import pyttsx3
from google import genai
from dotenv import load_dotenv
import os

# ─────────────────────────────────────────
# SETUP
# ─────────────────────────────────────────

# Load API key from .env file
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

# Connect to Gemini AI
client = genai.Client(api_key=API_KEY)

# Setup voice engine
engine = pyttsx3.init()
engine.setProperty('rate', 170)
engine.setProperty('volume', 1.0)

# Jarvis state — sleeping by default
is_awake = False

# ─────────────────────────────────────────
# FUNCTIONS
# ─────────────────────────────────────────

def speak(text):
    """Jarvis speaks out loud"""
    print(f"Jarvis: {text}")
    engine.say(text)
    engine.runAndWait()

def listen_for_wake_word():
    """Listen ONLY for 'hello jarvis' while sleeping"""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("😴 Sleeping.... say 'Hello Jarvis' to wake me up")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(source, timeout=3, phrase_time_limit=4)
            text = recognizer.recognize_google(audio).lower()
            print(f"Heard: {text}")
            if "hello jarvis" in text:
                return True
        except:
            pass
    return False


def listen_for_command():
    """Listen to your full command while Jarvis is awake"""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("🟢 Listening for your command...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
            command = recognizer.recognize_google(audio).lower()
            print(f"You said: {command}")
            return command
        except sr.UnknownValueError:
            speak("Sorry, I didn't catch that")
            return ""
        except sr.WaitTimeoutError:
            speak("I didn't hear anything")
            return ""

def ask_gemini(prompt):
    """Send command to Gemini AI and get response"""
    response = client.models.generate_content(
        model="gemini-2.0-flash-lite",
        contents=prompt
    )
    return response.text

# ─────────────────────────────────────────
# MAIN LOOP
# ─────────────────────────────────────────

def run_jarvis():
    global is_awake

    print("=" * 40)
    print("   JARVIS IS READY")
    print("   Say 'Hello Jarvis' to wake me up")
    print("   Say 'Jarvis,go to sleep' to put me to sleep")
    print("   Say 'Bye Jarvis' to shut me down")
    print("=" * 40)

    while True:

        # ── SLEEPING STATE ──
        if not is_awake:
            woke_up = listen_for_wake_word()
            if woke_up:
                is_awake = True
                speak("Hello! I am awake. How can I help you?")

        # ── AWAKE STATE ──
        else:
            command = listen_for_command()

            if not command:
                continue

            # Go to sleep
            if "sleep jarvis" in command:
                is_awake = False
                speak("Going to sleep. Say Hello Jarvis to wake me up!")

            # Shut down completely
            elif "bye jarvis" in command:
                speak("Goodbye! Have a great day!")
                break

            # Send everything else to Gemini AI
            else:
                response = ask_gemini(command)
                speak(response)

# ─────────────────────────────────────────
# START
# ─────────────────────────────────────────

if __name__ == "__main__":
    run_jarvis()
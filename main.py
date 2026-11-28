
import os
import json
import datetime
import webbrowser
import speech_recognition as sr
import pyttsx3

from dotenv import load_dotenv
from google import genai

# Setup
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=API_KEY)

engine = pyttsx3.init()
engine.setProperty("rate", 175)

recognizer = sr.Recognizer()

HISTORY_FILE = "history.json"

# Voice settings
def speak(text):
    print("JARVIS:", text)
    engine.say(text)
    engine.runAndWait()


# Load history
def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


history = load_history()


# Save history
def save_history():
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=4)


# Listen to microphone
def listen():
    try:
        with sr.Microphone() as source:
            print("\nListening...")
            recognizer.adjust_for_ambient_noise(
                source, duration=0.5
            )
            audio = recognizer.listen(
                source, timeout=5, phrase_time_limit=12
            )

        command = recognizer.recognize_google(
            audio, language="bn-IN"
        )

        print("You:", command)
        return command.lower()

    except sr.UnknownValueError:
        speak("Sorry, I could not understand.")
        return ""

    except Exception as error:
        print("Microphone error:", error)
        return ""


# Gemini AI
def ask_ai(question):
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                "You are JARVIS, a helpful AI assistant. "
                "Reply in the same language as the user. "
                "Be clear, friendly and intelligent.",
                question
            ]
        )

        answer = response.text

        history.append({
            "question": question,
            "answer": answer,
            "time": str(datetime.datetime.now())
        })

        save_history()
        return answer

    except Exception as error:
        return f"AI Error: {error}"


# Commands
def execute_command(command):

    if not command:
        return

    if "time" in command or "সময়" in command:
        current_time = datetime.datetime.now().strftime(
            "%I:%M %p"
        )
        speak("The current time is " + current_time)

    elif "date" in command or "তারিখ" in command:
        today = datetime.datetime.now().strftime(
            "%d %B %Y"
        )
        speak("Today's date is " + today)

    elif "open youtube" in command:
        webbrowser.open("https://www.youtube.com")
        speak("Opening YouTube")

    elif "open google" in command:
        webbrowser.open("https://www.google.com")
        speak("Opening Google")

    elif "open facebook" in command:
        webbrowser.open("https://www.facebook.com")
        speak("Opening Facebook")

    elif "open chatgpt" in command:
        webbrowser.open("https://chatgpt.com")
        speak("Opening ChatGPT")

    elif "search" in command:
        query = command.replace("search", "").strip()
        webbrowser.open(
            "https://www.google.com/search?q=" + query
        )
        speak("Searching Google")

    elif any(word in command for word in [
        "exit", "stop", "বন্ধ", "বাই"
    ]):
        speak("Goodbye. JARVIS shutting down.")
        return False

    else:
        answer = ask_ai(command)
        speak(answer)

    return True


# Main application
def main():

    speak("Hello! JARVIS AI system is online.")
    speak("How can I help you?")

    while True:

        print("\n========================")
        print("       JARVIS AI")
        print("========================")
        print("1. Voice Command")
        print("2. Text Command")
        print("3. Chat History")
        print("4. Exit")

        choice = input("\nChoose: ")

        if choice == "1":
            command = listen()
            if execute_command(command) is False:
                break

        elif choice == "2":
            command = input("You: ")
            if execute_command(command) is False:
                break

        elif choice == "3":
            for item in history[-10:]:
                print("\nYou:", item["question"])
                print("JARVIS:", item["answer"])

        elif choice == "4":
            speak("JARVIS shutting down.")
            break

        else:
            print("Invalid choice!")


if __name__ == "__main__":
    main()

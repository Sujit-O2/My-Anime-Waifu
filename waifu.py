import os
import dotenv
import requests
import speech_recognition as sr
import edge_tts
import asyncio
import playsound
import time

dotenv.load_dotenv()

# --------------------- SPEECH TO TEXT ---------------------a
def speachToText():
    recognizer = sr.Recognizer()
    recognizer.pause_threshold=2

    with sr.Microphone() as source:
        
        recognizer.adjust_for_ambient_noise(source, duration=2)
        print("Listening...")
        recorded_audio = recognizer.listen(source, phrase_time_limit=4)
        print("Recording done!")

    try:
        print("Recognizing...")
        text = recognizer.recognize_google(recorded_audio, language="en-US")
        return text

    except sr.UnknownValueError:
        return "Sorry,unable to send the msg "
    except sr.RequestError as e:
        return f"Google Speech API Error: {e}"


# --------------------- TEXT TO SPEECH ---------------------
async def speak_async(text):
    voice = "en-US-AriaNeural"
    output_file = "voice.mp3"

    tts = edge_tts.Communicate(text, voice)
    await tts.save(output_file)

    playsound.playsound(output_file)

    time.sleep(0.2)
    if os.path.exists(output_file):
        os.remove(output_file)


def speak(text):
    asyncio.run(speak_async(text))


def chat_loop():
    print("\n--- Voice AI Assistant Started With FULL MEMORY ---")
    print("Say something... (Ctrl+C to stop)\n")

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {os.environ.get('API_KEY')}",
        "Content-Type": "application/json",
    }

    # THIS STORES THE FULL CONVERSATION
    messages = [
        {
            "role": "user",
            "content":
                "Respond like a mature anime waifu: confident, slightly angry attitude, "
                "but caring underneath. No emojis. No roleplay actions., and you are my gf your name is zero Two the anime character ."
        }
    ]

    while True:
        user_input = speachToText()
        print("You said:", user_input)

        messages.append({
            "role": "user",
            "content": user_input
        })

        payload = {
            "model": "moonshotai/kimi-k2-instruct",
            "messages": messages
        }

        try:
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            reply = response.json()["choices"][0]["message"]["content"]

            print("\nAI:", reply)

            messages.append({
                "role": "assistant",
                "content": reply
            })

            speak(reply)

        except Exception as e:
            print("Error:", e)
            speak("There was an error talking to the server.")


if __name__ == "__main__":
    try:
        chat_loop()
    except KeyboardInterrupt:
        print("\nProgram stopped by user.")

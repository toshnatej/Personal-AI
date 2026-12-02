

import subprocess
import json

from ai import ask_ai, clear_conversation


def speak(text):
    try:
        subprocess.run(
            ["termux-tts-speak", str(text)],
            check=False
        )
    except Exception:
        print("Voice output unavailable.")


def voice_input():
    try:
        result = subprocess.run(
            ["termux-speech-to-text"],
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode == 0:
            return result.stdout.strip()

        return ""

    except Exception:
        return ""


def battery_status():
    try:
        result = subprocess.run(
            ["termux-battery-status"],
            capture_output=True,
            text=True,
            timeout=15
        )

        if result.returncode == 0:
            data = json.loads(result.stdout)

            print("\nBATTERY STATUS")
            print(json.dumps(data, indent=4))
        else:
            print("Unable to read battery status.")

    except Exception:
        print("Battery service unavailable.")


def process_message(message):

    if not message.strip():
        return

    print("\nAI: Thinking...")

    answer = ask_ai(message)

    print("\nPERSONAL AI:", answer)

    speak(answer)


def main():

    print("=" * 35)
    print("       PERSONAL AI ASSISTANT")
    print("=" * 35)

    print("AI Engine: Initializing...")
    print("Voice System: Ready!")
    print("System: Online")

    name = input("\nOperator name: ").strip()

    if not name:
        name = "Operator"

    print("\nWelcome", name)

    speak("Welcome " + name + ". Personal AI is online.")

    while True:

        print("\n========== MAIN MENU ==========")
        print("1. Text Input")
        print("2. Voice Input")
        print("3. Battery Status")
        print("4. Clear Conversation")
        print("5. Exit")

        choice = input("\nSelect option: ").strip()

        if choice == "1":

            message = input("\nYou: ")
            process_message(message)

        elif choice == "2":

            print("\nListening...")

            message = voice_input()

            if message:
                print("\nYou:", message)
                process_message(message)
            else:
                print("No voice detected or voice input unavailable.")

        elif choice == "3":

            battery_status()

        elif choice == "4":

            clear_conversation()
            print("Conversation cleared.")

        elif choice == "5":

            speak("Goodbye. Personal AI shutting down.")
            print("Personal AI offline.")
            break

        else:

            print("Invalid option. Try again.")


if __name__ == "__main__":
    main()


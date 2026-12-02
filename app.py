import json
import threading
import urllib.request
from datetime import datetime

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.clock import Clock
from kivy.core.window import Window


class PersonalAI(App):

    def build(self):
        self.title = "PERSONAL AI"
        Window.clearcolor = (0.06, 0.07, 0.10, 1)

        layout = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=10
        )

        title = Label(
            text="[b]PERSONAL AI[/b]\nYour Personal Assistant",
            markup=True,
            size_hint_y=0.15
        )

        self.chat = Label(
            text="System: Initializing...\nSystem: Ready!",
            size_hint_y=0.7,
            halign="left",
            valign="top"
        )
        self.chat.bind(size=self.chat.setter("text_size"))

        self.user_input = TextInput(
            hint_text="Ask me anything...",
            size_hint_y=0.12,
            multiline=False
        )

        send = Button(
            text="SEND",
            size_hint_y=0.12,
            on_press=self.send_message
        )

        layout.add_widget(title)
        layout.add_widget(self.chat)
        layout.add_widget(self.user_input)
        layout.add_widget(send)

        return layout

    def send_message(self, instance):
        prompt = self.user_input.text.strip()

        if not prompt:
            return

        self.user_input.text = ""
        self.chat.text += f"\n\nYou: {prompt}\nAI: Thinking..."

        threading.Thread(
            target=self.ask_ai,
            args=(prompt,),
            daemon=True
        ).start()

    def ask_ai(self, prompt):
        try:
            data = {
                "messages": [
                    {
                        "role": "system",
                        "content": "You are PERSONAL AI. Answer clearly and helpfully."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 500
            }

            request = urllib.request.Request(
                "http://127.0.0.1:8080/v1/chat/completions",
                data=json.dumps(data).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )

            with urllib.request.urlopen(request, timeout=60) as response:
                result = json.loads(response.read().decode("utf-8"))

            answer = result["choices"][0]["message"]["content"]

        except Exception as error:
            answer = "AI connection failed. Check whether the AI server is running."

        Clock.schedule_once(
            lambda dt: self.show_answer(answer)
        )

    def show_answer(self, answer):
        self.chat.text = self.chat.text.replace(
            "AI: Thinking...",
            "AI: " + answer
        )


if __name__ == "__main__":
    PersonalAI().run()

import json
import urllib.request
import urllib.error
from datetime import datetime


def web_search(query):
    import re
    from urllib.parse import urlencode

    url = "https://html.duckduckgo.com/html/?" + urlencode({
        "q": query
    })

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            html = response.read().decode("utf-8", errors="ignore")

        results = re.findall(
            r'class="result__snippet[^"]*"[^>]*>(.*?)</a>',
            html,
            re.S
        )

        if not results:
            results = re.findall(
                r'class="result__snippet[^"]*"[^>]*>(.*?)</',
                html,
                re.S
            )

        clean_results = []

        for item in results[:5]:
            item = re.sub(r"<.*?>", "", item)
            item = re.sub(r"&amp;", "&", item)
            item = re.sub(r"&quot;", '"', item)
            item = re.sub(r"&#x27;", "'", item)
            if item.strip():
                clean_results.append(item.strip())

        return "\n".join(clean_results) if clean_results else "No search results found."

    except Exception as error:
        return "Web search error: " + str(error)
API_URL = "http://127.0.0.1:8080/v1/chat/completions"

SYSTEM_PROMPT = """
You are PERSONAL AI, a personal AI assistant created by the user.

Your operator's name is ROYAL.
You are helpful, friendly, intelligent and respectful.

Communication:
- Understand Telugu written in English letters.
- Reply naturally in Telugu or English based on the user's language.
- Keep answers clear and concise.
- Explain technical topics step by step.

Rules:
- Never invent current time, date or live information.
- Be honest when you don't know something.
- You are running locally using a Qwen model.
"""

conversation = []
def web_search(query):
    import xml.etree.ElementTree as ET
    from urllib.parse import urlencode

    url = "https://news.google.com/rss/search?" + urlencode({
        "q": query,
        "hl": "en-IN",
        "gl": "IN",
        "ceid": "IN:en"
    })

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            xml_data = response.read()

        root = ET.fromstring(xml_data)
        results = []

        for item in root.findall(".//item")[:5]:
            title = item.findtext("title", "")
            link = item.findtext("link", "")
            if title:
                results.append(f"- {title}\n  {link}")

        return "\n".join(results) if results else "No news found."

    except Exception as error:
        return "Search error: " + str(error)
def ask_ai(prompt):
    global conversation
    now = datetime.now().astimezone()

    current_time = now.strftime("%I:%M %p")
    current_date = now.strftime("%A, %d %B %Y")
    timezone = now.strftime("%Z")

    if prompt.lower().strip() in ["time", "what is the time", "current time"]:
        return f"Current time is {current_time} ({timezone})."

    if prompt.lower().strip() in ["date", "what is the date", "today's date"]:
        return f"Today is {current_date}."
    conversation.append({
        "role": "user",
        "content": prompt
    })

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ] + conversation[-10:]
    search_words = [
        "latest", "today", "news", "current",
        "recent", "right now", "this week"
    ]

    if any(word in prompt.lower() for word in search_words):

        print("\n[WEB SEARCH] Searching Google News...")

        search_results = web_search(prompt)

        if search_results and not search_results.startswith("Search error") and search_results != "No news found.":

            messages[-1] = {
                "role": "user",
                "content": (
                    prompt
                    + "\n\nGoogle News search results:\n"
                    + search_results
                    + "\n\nAnswer using these results. "
                    "If they don't answer the question, say so."
                )
            }
    payload = {
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 300,
        "stream": False
    }

    try:
        data = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            API_URL,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))

        answer = result["choices"][0]["message"]["content"].strip()

        conversation.append({
            "role": "assistant",
            "content": answer
        })

        return answer

    except Exception as error:
        conversation.pop()
        return f"AI connection error: {error}"

def clear_conversation():
    conversation.clear()


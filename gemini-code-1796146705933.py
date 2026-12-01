import datetime
import json
import os
import urllib.request

TODAY = datetime.date.today().isoformat()
API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

with open("data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

data["meta"]["updatedAt"] = TODAY

if API_KEY:
    prompt = (
        "Generate 1 realistic daily French B1/B2 dialogue scene and 3 useful French "
        "idioms/connectors in strict JSON format with keys: "
        '{"scene":{"badge":"...","title":"...","tip":"...","script":"...","clues":["...","...","..."],"chainPhrase":"..."},'
        '"cards":[{"tag":"...","fr":"...","ipa":"...","zh":"...","exFr":"...","exZh":"..."}]}'
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }).encode("utf-8")

    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
        text = raw["candidates"][0]["content"]["parts"][0]["text"]
        generated = json.loads(text)

        new_scene = generated.get("scene")
        if new_scene:
            new_scene["dateTag"] = TODAY
            data["dailyPool"].insert(0, new_scene)
            data["dailyPool"] = data["dailyPool"][:14]  # 保留最近 14 天场景

        new_cards = generated.get("cards", [])
        if new_cards and data.get("decks"):
            data["decks"][0]["cards"] = new_cards + data["decks"][0]["cards"]
            data["decks"][0]["count"] = len(data["decks"][0]["cards"])

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
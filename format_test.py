"""Biçim testi: son YouTuber haberini her dilde farklı biçimle yazar, yayınlamaz (yalnızca log)."""
import json, render
from pathlib import Path
st = json.loads(Path("state/state.json").read_text(encoding="utf-8"))
rec = list(st.get("yt_stories", {}).values())[-1]["stories"][0]
text = f"{rec['title']}.\n{rec['facts']}"
print("KAYNAK:", rec["title"], "| audiences:", rec.get("audiences"))
for lang, fmt in (("tr", "uc_soru"), ("en", "zaman"), ("de", "kazanan"), ("tr", "rakamlar")):
    d = render.make_script({"mode": "rewrite", "text": text, "target_lang": lang, "format": fmt})
    words = sum(len(s["text"].split()) for s in d.get("scenes", []))
    print(f"\n=== {lang} / {fmt} | {d.get('title')} | {len(d.get('scenes', []))} sahne, {words} kelime")
    for s in d.get("scenes", []):
        print(f"  [{s.get('headline')}] {s['text']}")

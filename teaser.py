"""Haftalık uzun videodan Instagram/Facebook için dikey fragman (≈50 sn) üretir.
Uzun videonun ilk ~46 sn'si (kanca + ilk bölüm) bulanık arka planlı dikey kareye yerleştirilir,
üstte başlık, altta YouTube çağrısı, son 4 sn tam ekran 'Tamamı YouTube'da' kartı."""
import subprocess, textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FONT = ROOT / "fonts" / "Montserrat-Bold.ttf"
CTA = {
    "tr": ("HAFTALIK ANALİZ", "Tamamı YouTube'da ▶ @worldshifttr", "TAMAMI YOUTUBE'DA", "@worldshifttr\nProfildeki linke dokun"),
    "en": ("WEEKLY DEEP-DIVE", "Full video on YouTube ▶ @worldshift.global", "WATCH THE FULL VIDEO", "on YouTube\n@worldshift.global\nLink in bio"),
    "de": ("WOCHENANALYSE", "Ganzes Video auf YouTube ▶ @worldshiftdeutsch", "GANZES VIDEO AUF YOUTUBE", "@worldshiftdeutsch"),
}


def _dur(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def make_teaser(src, dst, title, lang, body=46.0, card=4.0):
    src, dst = Path(src), Path(dst)
    work = dst.parent / "teaser_work"
    work.mkdir(parents=True, exist_ok=True)
    label, cta, big, small = CTA.get(lang, CTA["en"])
    body = min(body, max(10.0, _dur(src) - 1))
    total = body + card
    files = {"label": label, "title": "\n".join(textwrap.wrap(title, 24)[:4]), "cta": cta, "big": big, "small": small}
    for k, v in files.items():
        (work / f"{k}.txt").write_text(v, encoding="utf-8")
    f = str(FONT)
    t = lambda k: str(work / f"{k}.txt")  # noqa: E731
    body_on, card_on = f"lt(t,{body})", f"gte(t,{body})"
    vf = (
        "[0:v]split[a][b];"
        "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.28[bg];"
        "[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2,"
        f"drawbox=x=0:y=190:w=iw:h=70:color=0xE31A2D@1:t=fill:enable='{body_on}',"
        f"drawtext=fontfile={f}:textfile={t('label')}:fontsize=44:fontcolor=white:x=(w-tw)/2:y=203:enable='{body_on}',"
        f"drawtext=fontfile={f}:textfile={t('title')}:fontsize=62:fontcolor=white:line_spacing=14:x=(w-tw)/2:y=300:"
        f"borderw=3:bordercolor=black@0.8:enable='{body_on}',"
        f"drawbox=x=0:y=ih-470:w=iw:h=110:color=black@0.6:t=fill:enable='{body_on}',"
        f"drawtext=fontfile={f}:textfile={t('cta')}:fontsize=40:fontcolor=white:x=(w-tw)/2:y=h-440:enable='{body_on}',"
        f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.86:t=fill:enable='{card_on}',"
        f"drawtext=fontfile={f}:textfile={t('big')}:fontsize=84:fontcolor=0xE31A2D:x=(w-tw)/2:y=h/2-200:enable='{card_on}',"
        f"drawtext=fontfile={f}:textfile={t('small')}:fontsize=56:fontcolor=white:line_spacing=18:x=(w-tw)/2:y=h/2-40:"
        f"enable='{card_on}',format=yuv420p[v]"
    )
    af = f"[0:a]afade=t=out:st={body - 0.8}:d=0.8,apad[a]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-t", f"{total}", "-filter_complex", vf + ";" + af,
                    "-map", "[v]", "-map", "[a]", "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                    "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-movflags", "+faststart", str(dst)], check=True)
    thumb = dst.parent / "thumb.jpg"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "2", "-i", str(dst), "-frames:v", "1", "-q:v", "3", str(thumb)],
                   check=True)
    return dst

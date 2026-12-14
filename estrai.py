"""Legge le esportazioni di Instagram e TikTok e aggiorna salvati.json.

Uso: python estrai.py <cartella-esportazioni> <salvati.json>
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

PATTERN = {
    "instagram": re.compile(r"instagram\.com/(?:[\w.]+/)?(reels?|p|tv)/([\w-]+)"),
    "tiktok": re.compile(r"tiktok(?:v)?\.com/(?:share/video|@[\w.-]*/(video|photo))/(\d+)"),
    "tiktok-breve": re.compile(r"(?:v[mt]\.tiktok\.com|tiktok\.com/t)/()([\w-]+)"),
    "youtube": re.compile(r"(?:youtube\.com/(watch\?(?:\S*&)?v=|shorts/|live/)|youtu\.be/())([\w-]{11})"),
}


def riconosci(testo):
    """Restituisce (chiave, piattaforma, url pulito) per il primo link, oppure None."""
    for nome, p in PATTERN.items():
        m = p.search(testo)
        if not m:
            continue
        if nome == "instagram":
            tipo = "p" if m[1] == "p" else "reel"
            return f"ig:{m[2]}", "instagram", f"https://www.instagram.com/{tipo}/{m[2]}/"
        if nome == "tiktok":
            return f"tt:{m[2]}", "tiktok", f"https://www.tiktok.com/@/video/{m[2]}"
        if nome == "tiktok-breve":
            return f"tt:{m[2]}", "tiktok", f"https://vm.tiktok.com/{m[2]}/"
        return f"yt:{m[3]}", "youtube", f"https://www.youtube.com/watch?v={m[3]}"
    return None


def ripara(s):
    """Instagram scrive i byte UTF-8 come caratteri Latin-1."""
    try:
        return s.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return s


def nuovo(chiave, piattaforma, url, data="", **altro):
    return {"id": chiave, "piattaforma": piattaforma, "url": url, "data": data, "autore": "",
            "didascalia": "", "raccolte": [], "stato": "nuovo", **altro}


def _campi(record):
    return {x.get("label") or x.get("title"): x for x in record.get("label_values", record.get("dict", []))}


def _post_instagram(record):
    campi = _campi(record)
    trovato = riconosci(campi.get("URL", {}).get("value", ""))
    if not trovato:
        return None
    voce = nuovo(*trovato)
    voce["didascalia"] = ripara(campi.get("Didascalia", {}).get("value", ""))
    for titolare in campi.get("Titolare", {}).get("dict", []):
        utente = _campi(titolare).get("Nome utente", {}).get("value")
        if utente:
            voce["autore"] = ripara(utente)
    return voce


def da_instagram(cartella):
    voci = {}
    for f in Path(cartella).rglob("saved_posts.json"):
        for r in json.loads(f.read_text(encoding="utf-8")):
            v = _post_instagram(r)
            if v:
                v["data"] = datetime.fromtimestamp(r["timestamp"], timezone.utc).strftime("%Y-%m-%d")
                voci[v["id"]] = v
    for f in Path(cartella).rglob("saved_collections.json"):
        for r in json.loads(f.read_text(encoding="utf-8")):
            campi = _campi(r)
            nome = ripara(campi.get("Nome", {}).get("value", "")).strip()
            for post in campi.get("Contenuti multimediali", {}).get("dict", []):
                v = _post_instagram(post)
                if not v or not nome:
                    continue
                voce = voci.setdefault(v["id"], v)
                if nome not in voce["raccolte"]:
                    voce["raccolte"].append(nome)
    return voci


def da_tiktok(cartella):
    """Solo i video salvati: i "mi piace" non sono salvati."""
    voci = {}
    for f in Path(cartella).rglob("user_data*.json"):
        dati = json.loads(f.read_text(encoding="utf-8"))
        lista = dati["Likes and Favorites"]["Favorite Videos"]["FavoriteVideoList"] or []
        for r in lista:
            trovato = riconosci(r.get("Link") or r.get("link", ""))
            if trovato:
                voci[trovato[0]] = nuovo(*trovato, data=(r.get("Date") or r.get("date", ""))[:10])
    return voci


def unisci(vecchie, nuove):
    """Aggiunge le voci mancanti. Non tocca quelle già elaborate."""
    per_id = {v["id"]: v for v in vecchie}
    for k, v in nuove.items():
        per_id.setdefault(k, v)
    return sorted(per_id.values(), key=lambda v: v["data"], reverse=True)


if __name__ == "__main__":
    cartella, uscita = sys.argv[1], Path(sys.argv[2])
    vecchie = json.loads(uscita.read_text(encoding="utf-8")) if uscita.exists() else []
    nuove = {**da_instagram(cartella), **da_tiktok(cartella)}
    tutte = unisci(vecchie, nuove)
    uscita.write_text(json.dumps(tutte, ensure_ascii=False, indent=1), encoding="utf-8")
    conta = lambda p: sum(v["piattaforma"] == p for v in tutte)
    print(f"totale {len(tutte)} | instagram {conta('instagram')} | tiktok {conta('tiktok')}")
    print("con didascalia:", sum(bool(v["didascalia"]) for v in tutte),
          "| con raccolta:", sum(bool(v["raccolte"]) for v in tutte))

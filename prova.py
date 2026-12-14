"""Prova da dove si riesce a leggere. Uso: python prova.py <file-con-un-link-per-riga>"""
import json
import subprocess
import sys
import urllib.parse
import urllib.request


def oembed(url):
    q = "https://www.tiktok.com/oembed?url=" + urllib.parse.quote(url, safe="")
    with urllib.request.urlopen(q, timeout=30) as r:
        return "ok" if json.load(r).get("title") else "vuoto"


def ytdlp(url):
    r = subprocess.run([sys.executable, "-m", "yt_dlp", "-J", "--no-warnings", url],
                       capture_output=True, text=True, encoding="utf-8", timeout=120)
    if r.returncode:
        return "NO " + (r.stderr.strip().splitlines() or ["?"])[-1][-110:]
    d = json.loads(r.stdout)
    return f"ok testo={bool(d.get('description'))} sottotitoli={bool(d.get('subtitles'))} video={bool(d.get('formats'))}"


def gallery(url):
    r = subprocess.run([sys.executable, "-m", "gallery_dl", "-g", url],
                       capture_output=True, text=True, encoding="utf-8", timeout=120)
    n = sum(x.startswith("http") for x in r.stdout.splitlines())
    return f"ok file={n}" if n else "NO " + (r.stderr.strip().splitlines() or ["?"])[-1][-110:]


for i, url in enumerate(open(sys.argv[1], encoding="utf-8").read().split(), 1):
    prove = [("oembed", oembed)] if "tiktok" in url else []
    prove += [("yt-dlp", ytdlp)]
    if "/p/" in url:
        prove += [("gallery-dl", gallery)]
    for nome, f in prove:
        try:
            esito = f(url)
        except Exception as e:
            esito = f"NO {type(e).__name__} {str(e)[:100]}"
        print(i, "tt" if "tiktok" in url else ("ig-post" if "/p/" in url else "ig-reel"), nome, esito, flush=True)

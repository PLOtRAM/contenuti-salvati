from estrai import nuovo, riconosci, ripara, unisci

assert riconosci("https://www.instagram.com/reel/AAAAAAAAAAA/?igsh=abc")[:2] == ("ig:AAAAAAAAAAA", "instagram")
assert riconosci("https://www.instagram.com/pippo/p/BBBBBBBBBBB")[2] == "https://www.instagram.com/p/BBBBBBBBBBB/"
assert riconosci("https://www.tiktokv.com/share/video/7000000000000000001/")[0] == "tt:7000000000000000001"
assert riconosci("guarda https://vm.tiktok.com/ZNabc123/ !")[0] == "tt:ZNabc123"
assert riconosci("https://youtu.be/CCCCCCCCCCC?si=x")[0] == "yt:CCCCCCCCCCC"
assert riconosci("https://www.youtube.com/shorts/CCCCCCCCCCC")[0] == "yt:CCCCCCCCCCC"
assert riconosci("nessun link") is None
assert ripara("perchÃ©") == "perché"
vecchia = nuovo("a", "tiktok", "u", "2026-01-01", stato="ok")
assert unisci([vecchia], {"a": nuovo("a", "tiktok", "u", "2026-01-01")})[0]["stato"] == "ok"
from elabora import pulisci_vtt, serve_trascrizione

assert pulisci_vtt("WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nciao <c>mondo</c>\n\n2\n00:00:01.000 --> 00:00:02.000\nciao mondo\ne basta") == "ciao mondo e basta"
assert serve_trascrizione(nuovo("a", "tiktok", "u", stato="da-guardare"))
assert not serve_trascrizione(nuovo("a", "instagram", "u", stato="da-guardare"))
assert not serve_trascrizione(nuovo("a", "tiktok", "u", stato="ok", categoria="Libri"))
print("ok")

from raccolta import da_completare, inventati, registra

v = nuovo("a", "tiktok", "u", didascalia="3 serie da 12 squat")
registra(v, {"tipo": "esercizio", "titolo": "Gambe", "punti": ["Squat: 3 serie da 12", "Affondi: 45 secondi"], "nomi": [], "manca": "nel video"}, "didascalia")
assert inventati(v) == ["45"] and da_completare(v)
registra(v, {"tipo": "nessuno", "titolo": "", "punti": ["x"], "nomi": [], "manca": "nel video"}, "didascalia")
assert v["cose"]["punti"] == [] and not da_completare(v)
print("ok raccolta")

import elabora

assert not elabora.con_accesso("https://www.instagram.com/p/A/")  # senza cookie tutto resta come prima
elabora.COOKIE_IG = "x"
assert elabora.con_accesso("https://www.instagram.com/p/A/") and not elabora.con_accesso("https://www.tiktok.com/@/video/1")
v = nuovo("a", "instagram", "u", stato="da-guardare", tentativi=3, cose={"punti": [], "completata": True, "errore": "x"})
elabora.riapri_instagram([v])
assert v["tentativi"] == 0 and "completata" not in v["cose"]
v["tentativi"] = 2
elabora.riapri_instagram([v])
assert v["tentativi"] == 2  # un solo giro in più
elabora.COOKIE_IG = None
print("ok accesso")

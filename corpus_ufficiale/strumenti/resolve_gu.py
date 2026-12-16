#!/usr/bin/env python3
"""Risolve le citazioni di Gazzetta Ufficiale del grafo: scarica l'indice del numero e cerca gli atti sulle Note.
Uso: resolve_gu.py <cartella_corpus>"""
import sys, os, re, json, html, time, subprocess

OUT = sys.argv[1]
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
os.makedirs(f"{OUT}/gu", exist_ok=True)
G = json.load(open(f"{OUT}/grafo.json", encoding="utf-8"))
res = {}
for n in G["nodes"]:
    if n["tipo"] != "Gazzetta Ufficiale":
        continue
    dest = f"{OUT}/gu/gu_{n['data']}_n{n['numero']}.html"
    ok = os.path.exists(dest) and os.path.getsize(dest) > 3000
    code = "cached"
    if not ok:
        for i in range(3):
            r = subprocess.run(["curl", "-s", "-L", "-m", "60", "-A", UA, "-o", dest, "-w", "%{http_code}", n["url_eli"]],
                               capture_output=True, text=True)
            code = r.stdout.strip(); time.sleep(1.5)
            if code == "200" and os.path.getsize(dest) > 3000:
                ok = True; break
            time.sleep(3 * (i + 1))
    acts = []
    if ok:
        t = open(dest, encoding="utf-8", errors="replace").read()
        for h, x in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', t, flags=re.S):
            x = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip()
            if "caricaDettaglioAtto" in h and re.search(r"\bnot[ae]\b", x, re.I) and re.search(r"AIFA|farmac|determin", x, re.I):
                m = re.search(r"codiceRedazionale=([0-9A-Z]+)", h)
                acts.append({"titolo": x[:300], "codice_redazionale": m.group(1) if m else None})
    n["risolto"] = bool(acts)
    n["indice_scaricato"] = ok
    n["atti_sulle_note"] = acts
    res[n["id"]] = (ok, len(acts))
    print(n["id"], code, "indice" if ok else "NO", "atti:", len(acts), flush=True)
json.dump(G, open(f"{OUT}/grafo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
tot = len(res); idx = sum(1 for a, b in res.values() if a); ris = sum(1 for a, b in res.values() if b)
print(f"FINE numeri citati:{tot} indici scaricati:{idx} con atto sulle Note trovato:{ris}")

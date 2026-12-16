#!/usr/bin/env python3
"""Serve sito/dist in locale con le stesse intestazioni di sicurezza previste in produzione.

  python3 sito/servi.py [porta]        (predefinita 8765, solo su 127.0.0.1)

Serve a provare il sito sul proprio computer nelle stesse condizioni del server vero:
in particolare con la regola che vieta alla pagina di contattare qualunque altro sito.
Non è un server di produzione.
"""
import http.server, json, os, sys

QUI = os.path.dirname(os.path.abspath(__file__))
INTESTAZIONI = {k: v for k, v in json.load(open(os.path.join(QUI, "servizio", "intestazioni.json"), encoding="utf-8")).items()
                if not k.startswith("_") and k != "Strict-Transport-Security"}  # in locale non c'è HTTPS


class Gestore(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=os.path.join(QUI, "dist"), **k)

    def end_headers(self):
        for k, v in INTESTAZIONI.items():
            self.send_header(k, v)
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, *a):  # nessun registro delle richieste
        pass


if __name__ == "__main__":
    porta = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"http://127.0.0.1:{porta}/  (Ctrl+C per fermare)")
    http.server.ThreadingHTTPServer(("127.0.0.1", porta), Gestore).serve_forever()

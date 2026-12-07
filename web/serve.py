#!/usr/bin/env python3
"""Statischer Webserver fuer den 3D-Viewer, Port 8080.

Dient web/ aus (relativ zu diesem Skript), damit der Dienst
unabhaengig vom Arbeitsverzeichnis des systemd-Aufrufs funktioniert.
"""
import pathlib
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

WEB_DIR = pathlib.Path(__file__).resolve().parent
HOST = "0.0.0.0"
PORT = 8080


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def end_headers(self):
        # Browser muss bei jedem Laden nachfragen (Antwort 304, wenn
        # unveraendert) - sonst zeigt das Handy nach einem Neuerzeugen der
        # GLB-Dateien noch die alte Geometrie aus dem Cache.
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, fmt, *args):
        pass  # ruhiges Log, systemd/journald zeigt nur Start/Fehler


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Windkanal-Viewer: serving {WEB_DIR} on http://{HOST}:{PORT}/")
    server.serve_forever()


if __name__ == "__main__":
    main()

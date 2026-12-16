# Regeln für Claude-Code-Sitzungen in diesem Repo

## Git: Arbeit gilt erst als fertig, wenn sie auf GitHub liegt

- Jede Sitzung arbeitet in einem **eigenen Ordner** (eigener Klon oder `git worktree`), nie im selben Ordner wie eine andere Sitzung. Branch-Wechsel in einem geteilten Ordner verschieben die Arbeit anderer Sitzungen.
- Vor der Arbeit: `git fetch origin` und `git status -sb`; prüfen, dass der richtige Branch ausgecheckt ist (Turbine/CAD: `main`, Software: `software-1212`, Messeinrichtung: `messeinrichtung`).
- Regelmäßig committen, spätestens nach jedem abgeschlossenen Teilauftrag.
- Am Ende jedes Auftrags **immer**:
  1. `git push origin HEAD:<branch>`
  2. `git fetch origin && git log -1 --format="%h %cd %s" origin/<branch>`
  3. Diesen Hash und die Zeit im Abschlussbericht nennen. Stimmt er nicht mit dem lokalen `HEAD` überein, ist der Auftrag **nicht** fertig.
- Schlägt der Push fehl (Rechte, Konflikt, Netz), das im Bericht deutlich sagen, statt "fertig" zu melden. Bei Konflikt: `git pull --rebase origin <branch>`, Tests, erneut pushen.

## Freigegebene Teile

Teile mit Status "freigegeben" oder "gedruckt" in `docs/Bauteilstatus.md` werden ohne ausdrückliche Rückfrage nicht geändert. Nötige Änderungen melden.

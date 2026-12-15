# Mini-Display – Wochenbriefing für den Kindle

Baut alle 30 Min ein PNG (Woche + Wetter Ulm + Einkaufsliste + Monat) und legt es
als `briefing.png` im Repo ab. Der Kindle holt sich dieses Bild.

## Einrichten
1. Neues **öffentliches** Repo anlegen (z. B. `mini-display`).
2. Diese Dateien hochladen (inkl. Ordner `fonts/` und `.github/`).
3. Unter **Settings → Secrets and variables → Actions** diese Secrets anlegen:
   - `CAL_PRIVAT`  = webcal-Link deines privaten iCloud-Kalenders
   - `CAL_GESCH`   = webcal-Link deines geschäftlichen Kalenders
   - `BRING_EMAIL` = deine Bring!-Login-Mail
   - `BRING_PASSWORD` = dein Bring!-Passwort
   - `BRING_LIST`  = (optional) Name deiner Bring!-Liste, z. B. `Einkaufen`
4. Tab **Actions** → Workflow aktivieren → **Run workflow**.
5. Nach ~1 Min liegt `briefing.png` im Repo. Bild-URL:
   `https://raw.githubusercontent.com/<DEIN-NAME>/<REPO>/main/briefing.png`

Design ändern = `render.py` anpassen. Kein Eingriff am Kindle nötig.

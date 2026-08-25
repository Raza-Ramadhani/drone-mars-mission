# Drone Mars Mission
## 1 Spielidee
DMM wird allein gespielt. Ziel ist es ein Paket innerhalb einer bestimmten Zeit zu liefern. Dabei stösst der Spieler bzw. die Drohne auf Herausforderungen (Wind, Steinwinde und andere Flugobjekte) zu. Schafft der Spieler diese Mission, kommt die nächste schwierigere Mission.
## 2 Motivation
Unser Spiel DMM ist teilweise vom Roman The Martian von Andy Weir inspiriert. Gemeinsamkeiten bestehen insbesondere in der Darstellung der Umgebung, der Windstürme sowie weiterer Hindernisse, die eine vergleichbare Atmosphäre und Herausforderung erzeugen.
## 3 Installation & Spiel starten

### Voraussetzungen
- **Python 3** (Version 3.8 oder neuer)
- **Git** (falls das Repository per Git geklont wird)

---

### Schritt 1: Projekt herunterladen & Ordner öffnen

#### Option A: Mit Git klonen
```bash
git clone https://github.com/Raza-Ramadhani/drone-mars-mission.git
cd drone-mars-mission
```

#### Option B: Ordner herunterladen / entpacken
1. Das Projekt als ZIP-Datei herunterladen und entpacken (bzw. den Ordner öffnen).
2. Ein Terminal (PowerShell / Eingabeaufforderung / Bash) im Projektordner öffnen oder dorthin navigieren:
   ```bash
   cd pfad/zum/Projektordner
   ```

---

### Schritt 2: Abhängigkeiten installieren

*(Optional, aber empfohlen)* Eine virtuelle Umgebung anlegen und aktivieren:
- **Windows:**
  ```powershell
  python -m venv .venv
  .venv\Scripts\activate
  ```
- **macOS / Linux:**
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```

Installiere die benötigten Pakete (`pgzero`):
```bash
pip install -r requirements.txt
```
*(Alternativ: `pip install pgzero`)*

---

### Schritt 3: Spiel starten

Starte das Spiel mit folgendem Befehl:
```bash
python main.py
```
*oder über Pygame Zero:*
```bash
pgzrun main.py
```

---

## 4 Steuerung

| Taste | Aktion |
|---|---|
| `W` / `S` | Drohne vorwärts / rückwärts fliegen |
| `A` / `D` | Drohne nach links / rechts fliegen |
| `Q` / `E` oder `Pfeil Links` / `Pfeil Rechts` | Drohne drehen |
| `Leertaste` | Laser abfeuern |
| `Enter` | Spiel starten / Menüauswahl bestätigen |
| `H` | Steuerungsübersicht (Help/Controls) |
| `S` | Highscores anzeigen |
| `R` | Nach Spielende neu starten |
| `C` | Spielername ändern |


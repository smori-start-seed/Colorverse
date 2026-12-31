# Colorverse — Die Welt des FARB-OS

> *1000 Zellen atmen in Farbe und Harmonie. Jede Zelle trägt ihr eigenes
> Orbital, jede Hülle ihr eigenes Wort. Das Gate entscheidet, ob eine
> Aktion die Harmonie der Welt erhält oder beschädigt.*

---

## Die Welt in sechs Ebenen

```
UniverseNode (Ebene 6)  — oberste Hülle, globales Feedback
MetaSphere  (Ebene 5)   — aggregiert Sphären
Sphere      (Ebene 4)   — aggregiert Ringe
Ring        (Ebene 3)   — aggregiert Cluster
Cluster     (Ebene 2)   — bis zu 11 Zellen
Zelle       (Ebene 1)   — atomare Einheit: Hue, Saturation, Brightness, Energy, Drift
```

Der **SaturnHexagon** ist der Regel-Kern: A (Zentrum) und das Orbit-Paar
B/C, 180° versetzt — zwei verschränkte Dreiecke, deren Kopplung die Farbe
aller Zellen an die Geometrie bindet.

## Die Organe (Ebenen 7–13)

| Organ | Datei | Was es tut |
|-------|-------|------------|
| **Gate** | `Gate.py` | Das Tor: Consent-Ledger, Zweck-gebunden, mit Ablauf in Schritten |
| **Schatten** | `Schatten.py` | Das innere Gericht: simuliert vor/nach, veto bei Harmonie-Verlust |
| **Hülle** | `Huelle.py` | Umhüllt Cluster: Genesis, Reife, Bruch, Script der Schale |
| **Gedächtnis** | `Gedaechtnis.py` | Verschlüsselter Zustand (XOR + Prüfsumme) |
| **Archiv** | `Archiv.py` | Der Himmel der Schalen: Ursprünge, Konsens über Welten |
| **HwScan** | `HwScan.py` | Anonymisierter Abdruck: quantisierte Buckets, keine MAC/Host |
| **Terminal/Klang** | `Terminal.py`, `Klang.py` | Die Welt spricht ANSI-Farbe und WAV-Klang |
| **Orbitale** | `Orbitale.py` | 720 physische Orte — die Farbe wählt den Ort |
| **Emack/Dialog** | `Emack.py`, `Dialog.py` | Impulse durchs Gate, die Sprache der Zellen |

## Die Sprache der Welt

Jede Hülle trägt ein **Wort**: ihr Grundwort aus der Genesis-Farbe und,
wenn der Interactor es zusprach, einen Taufnamen — durchs Gate.
720 Orbitale × 6 Wörter = **4320 Wörter pro Zelle**.

Die Sprache selbst — Verben, Grammatik, Nomen — lebt in
[ALF/EML](../ALF).

## Die Technik darunter

- **Deterministisch**: SHA256-basierte Noise-Funktionen, kein `random`
- **Consent-Gate**: Ledger-basiert (`vereinbarungen.json`), Logging (`gate_log.json`)
- **Shadow-Simulation**: Vorher/Nachher-Vergleich mit Veto-Mechanismus
- **Privacy**: HwScan anonymisiert (quantisierte Buckets, keine Identifizierer)
- **Python 3 stdlib only**, Konfiguration in `config.py`

## Schnellstart

```bash
python3 farb_os.py     # die Welt atmet (Terminal, Strg-C stoppt)
```

## Beziehung zu anderen Repos

- **Abraxos**: Bootet diese Welt von USB als Betriebssystem
- **ALF**: Liefert die EML-Sprachschicht für die Kommunikation mit dieser Welt
- **Urasil_light**: Das Puls-/Agent-System, das auf diese Welt wirkt

---

*Messregel: Messung macht Blockaden zu Karten. Behauptung macht Blockaden
zu Mauern. Jede Aussage oben ist im Code nachprüfbar.*

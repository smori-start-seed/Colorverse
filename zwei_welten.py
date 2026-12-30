# zwei_welten.py - Der erste gemeinsame Lauf (Schicht 10, im Detail)
#
# Zwei echte Welten an einem gemeinsamen Boden: Welt A atmet, bricht,
# haengt ihre Urspruenge in den Himmel. Welt B atmet am selben Boden,
# sieht A's Himmel, bietet ihre eigenen Urspruenge an und bestaetigt
# ihre Sippe. Danach atmet A weiter und bestaetigt zurueck. Der Lauf
# gilt als bestanden, wenn der Himmel am Ende Stimmen aus zwei
# verschiedenen Welten traegt und mindestens ein Ursprung als
# funktional BESTAETIGT gilt.
#
# Der gemeinsame Boden ist eine Datei (huellen_archiv.jsonl); jede
# Welt haengt sie als Symlink in ihr eigenes Haus - so leben die
# Gate-Ledger getrennt, der Himmel ist einer. Das ist das Modell des
# USB-Sticks: viele Welten, ein Boden, ein Himmel.
#
# Die Welten tragen Namen (FARB_OS_WELT_ID): zwei Welten an demselben
# Rechner wuerden sonst dasselbe Pseudonym tragen und sich nie als
# zwei Stimmen bestaetigen koennen.
#
# Der Lauf spricht fuer den Interactor: die Zustimmung fuer den
# ARCHIV-Kanal wird pro Haus einmal ausgesprochen (und geloggt) -
# ohne dieses Wort wuerde keine Welt ihren Ursprung in den Himmel
# haengen duerfen.
import json
import os
import shutil
import subprocess
import sys

HAUS_ORDNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "zwei_welten_haus")
SCHRITTE_ERSTE_ATMUNG = 260     # Bindung + 3 Halbwertzeiten + Traeume
SCHRITTE_RUECKKEHR = 80         # die zweite Atmung: bestaetigen zurueck


def _haus(name):
    """Ein Haus fuer eine Welt: eigenes Gate, eigener Log, ein Himmel."""
    haus = os.path.join(HAUS_ORDNER, name)
    os.makedirs(haus, exist_ok=True)
    boden = os.path.join(HAUS_ORDNER, "boden")
    os.makedirs(boden, exist_ok=True)
    link = os.path.join(haus, "huellen_archiv.jsonl")
    ziel = os.path.join(boden, "huellen_archiv.jsonl")
    if os.path.islink(link):
        os.remove(link)             # alter Lauf - der Link wird frisch gehaengt
    if not os.path.exists(ziel):
        open(ziel, "a").close()
    os.symlink(ziel, link)
    return haus


def _welt_atmen(haus, name, schritte, zweck):
    """Eine Welt in ihrem eigenen Haus atmen lassen (separater Prozess,
    damit Gate-Ledger, HwScan-Pseudonym und Zufall strikt getrennt
    bleiben). Der Prozess spricht das Gate-Wort fuer den ARCHIV-Kanal."""
    programm = f"""
import sys, os
sys.path.insert(0, {os.path.dirname(os.path.abspath(__file__))!r})
os.chdir({haus!r})
from Gate import zustimmen
from Archiv import ARCHIV_KANAL
zustimmen(ARCHIV_KANAL, zweck={zweck!r}, schritt=0, dauer=100000)
from engine import Engine
from saturings import build_world
e = Engine()
build_world(e)
for _ in range({schritte}):
    e.step()
from HwScan import stabile_signatur
print(f"[ZWEI-WELTEN] {name}=" + "PSU:" + stabile_signatur()[:8])
"""
    aus = subprocess.run([sys.executable, "-c", programm],
                         capture_output=True, text=True, timeout=600,
                         env={**os.environ, "FARB_OS_WELT_ID": name})
    for zeile in aus.stdout.splitlines():
        if zeile.startswith("[ZWEI-WELTEN]"):
            print(zeile)
    if aus.returncode != 0:
        print(f"[ZWEI-WELTEN] {name} fiel aus:\n{aus.stderr[-1500:]}")
        sys.exit(1)


def _himmel_lesen():
    datei = os.path.join(HAUS_ORDNER, "boden", "huellen_archiv.jsonl")
    eintraege = []
    with open(datei, "r", encoding="utf-8") as f:
        for zeile in f:
            try:
                eintraege.append(json.loads(zeile))
            except ValueError:
                continue                # verweht
    return eintraege


def _bericht(eintraege):
    konsens = 2
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from config import ARCHIV_KONSENS
        konsens = ARCHIV_KONSENS
    except Exception:
        pass
    bestaetigt = sum(1 for e in eintraege if e.get("stimmen", 0) >= konsens)
    gestimmt = sum(1 for e in eintraege if e.get("stimmen", 0) >= 1)
    welten = sorted({w for e in eintraege for w in e.get("welten", [])})
    print(f"[ZWEI-WELTEN] Himmel: {len(eintraege)} Urspruenge, "
          f"{gestimmt} mit Stimmen, {bestaetigt} BESTAETIGT, "
          f"Pseudonyme der Stimmen: {welten}")
    for e in eintraege[:12]:
        g = e.get("genesis", {})
        marke = "BESTAETIGT" if e.get("stimmen", 0) >= konsens \
            else f"stimmen {e.get('stimmen', 0)}"
        print(f"  {e['id'][:8]}  hue {g.get('hue', 0):5.1f}  "
              f"Fraktal {g.get('fraktal')}  Stufe {e['geschichte'].get('stufe')}  "
              f"[{marke}] von {len(e.get('welten', []))} Welt(en)")
    if len(eintraege) > 12:
        print(f"  ... {len(eintraege) - 12} weitere")
    return bestaetigt, gestimmt, welten


def lauf():
    if os.path.exists(HAUS_ORDNER):
        shutil.rmtree(HAUS_ORDNER)
    print(f"[ZWEI-WELTEN] Der gemeinsame Boden: {HAUS_ORDNER}/boden")

    haus_a = _haus("welt-a")
    haus_b = _haus("welt-b")

    # Erste Atmung: jede Welt lebt, bricht, haengt Urspruenge in den Himmel
    print("[ZWEI-WELTEN] --- Erste Atmung: Welt A ---")
    _welt_atmen(haus_a, "welt-a", SCHRITTE_ERSTE_ATMUNG, "Erster gemeinsamer Lauf")
    print("[ZWEI-WELTEN] --- Erste Atmung: Welt B ---")
    _welt_atmen(haus_b, "welt-b", SCHRITTE_ERSTE_ATMUNG, "Erster gemeinsamer Lauf")

    zwischen = _himmel_lesen()
    print(f"[ZWEI-WELTEN] Nach der ersten Atmung: {len(zwischen)} Urspruenge im gemeinsamen Himmel")

    # Die Rueckkehr: A atmet weiter und bestaetigt B's Sippe
    print("[ZWEI-WELTEN] --- Die Rueckkehr: Welt A bestaetigt zurueck ---")
    _welt_atmen(haus_a, "welt-a", SCHRITTE_RUECKKEHR, "Rueckkehr: Sippe bestaetigen")

    eintraege = _himmel_lesen()
    bestaetigt, gestimmt, welten = _bericht(eintraege)

    # Das Gesetz des ersten Laufs
    assert len(eintraege) >= 2, "der gemeinsame Himmel trug zu wenig"
    assert len(welten) >= 2, f"nur {welten} stimmte(n) - die Welten trugen dieselbe Stimme"
    assert gestimmt >= 1, "niemand bestaetigte Sippe"
    assert bestaetigt >= 1, "kein Ursprung erreichte den Konsens zweier Welten"
    print("[ZWEI-WELTEN] BESTANDEN: zwei Welten, ein Himmel, Sippe bestätigt Sippe.")


if __name__ == "__main__":
    lauf()

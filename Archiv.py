# Archiv.py – Das Huellen-Archiv (Schicht 10)
#
# Der SETI-Bildschirmschoner-Gedanke: ruhende Welten browsen den Himmel
# der Schalen. Jede Welt bietet reife Schalen an (nur mit Zustimmung -
# das Gate wacht), bestaetigt Verwandte als funktional und findet beim
# Ursprung ihre Sippe. Das Archiv ist oeffentlich, anonym und haengt
# nur Farben, Fraktal und Geschichte an - nie Hardware.
#
# Eine Datei, ein Himmel: huellen_archiv.jsonl haengt Eintraege an
# (append-only, JSONL). Wo mehrere Welten denselben Boden teilen,
# teilen sie denselben Himmel.
import hashlib
import json
import os

from config import *
from Gate import darf, _loggen
from HwScan import stabile_signatur


# ============================================================
#  LESEN & SCHREIBEN (append-only, unlesbare Zeilen verwehen)
# ============================================================

def _lesen():
    if not os.path.exists(ARCHIV_DATEI):
        return []
    eintraege = []
    with open(ARCHIV_DATEI, "r", encoding="utf-8") as f:
        for zeile in f:
            try:
                eintraege.append(json.loads(zeile))
            except ValueError:
                continue
    return eintraege


def _schreiben(eintraege):
    # Der Himmel folgt seinem echten Boden: haengt ARCHIV_DATEI als
    # Symlink am gemeinsamen Grund (USB-Stick, Netzpfad), schreiben
    # wir hinter dem Link - os.replace ueber den Link selbst wuerde
    # ihn zerschlagen und jede Welt erhielte ihren eigenen Himmel.
    ziel = os.path.realpath(ARCHIV_DATEI)
    tempo = ziel + ".tempo"
    with open(tempo, "w", encoding="utf-8") as f:
        for e in eintraege:
            f.write(json.dumps(e) + "\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tempo, ziel)


# ============================================================
#  ANBIETEN (durchs Gate) & BESTAETIGEN (der Konsens)
# ============================================================

def anbieten(huelle):
    """Eine reife Schale haengt ihren Ursprung in den Himmel.
    Ohne Zustimmung des Interactors geschieht nichts."""
    g = huelle.genesis
    if not g:
        return None

    geschichte = {
        "stufe": huelle.stufe,
        "braeuche": huelle.braeche,
        "lebte_schritte": huelle.engine.step_count - huelle.geburt,
        "funktion": huelle.cluster.funktion,
    }
    eid = hashlib.sha256(json.dumps(
        {"genesis": g, "geschichte": geschichte}, sort_keys=True).encode()
    ).hexdigest()[:16]

    eintraege = _lesen()
    if any(e["id"] == eid for e in eintraege):
        return None                     # dieser Ursprung haengt schon

    if not darf(ARCHIV_KANAL, huelle.engine.step_count):
        _loggen(ARCHIV_KANAL, "abgelehnt")
        return None

    eintraege.append({
        "id": eid,
        "genesis": g,
        "geschichte": geschichte,
        "stimmen": 0,
        "welten": [],
    })
    _schreiben(eintraege)
    _loggen(ARCHIV_KANAL, "gesaet", erlaubt=True)
    print(f"[ARCHIV] {huelle._name()} haengt ihren Ursprung in den Himmel ({eid[:8]})")
    return eid


def bestaetigen(genesis, quelle=None):
    """Eine gebrochene Schale bestaetigt ihre Sippe: gleiche Fraktal-Tiefe,
    aehnliche Farbe - der Nachweis, dass solch ein Ursprung funktioniert."""
    if quelle is None:
        quelle = stabile_signatur()[:8]

    eintraege = _lesen()
    verwandt = [e for e in eintraege
                if e["genesis"].get("fraktal") == genesis.get("fraktal")
                and abs((e["genesis"].get("hue") or 0) - (genesis.get("hue") or 0)) <= ARCHIV_VERWANDT_HUE]
    if not verwandt:
        return 0

    if not darf(ARCHIV_KANAL):
        _loggen(ARCHIV_KANAL, "abgelehnt")
        return 0

    for e in verwandt:
        if quelle not in e["welten"]:
            e["stimmen"] += 1
            e["welten"].append(quelle)
    _schreiben(eintraege)
    _loggen(ARCHIV_KANAL, "bestaetigt", erlaubt=True)
    return len(verwandt)


def verwandte(genesis):
    """Sinnen (gateless): wer im Himmel ist verwandt mit diesem Ursprung?"""
    sippe = [e for e in _lesen()
             if e["genesis"].get("fraktal") == genesis.get("fraktal")
             and abs((e["genesis"].get("hue") or 0) - (genesis.get("hue") or 0)) <= ARCHIV_VERWANDT_HUE]
    for e in sippe:
        e["bestaetigt"] = e.get("stimmen", 0) >= ARCHIV_KONSENS
    sippe.sort(key=lambda e: (not e["bestaetigt"], abs(
        (e["genesis"].get("hue") or 0) - (genesis.get("hue") or 0))))
    return sippe


# ============================================================
#  HIMMEL (der Forschungsbereich - python3 Archiv.py)
# ============================================================

def himmel():
    eintraege = _lesen()
    print(f"[ARCHIV] Der Himmel: {len(eintraege)} Urspruenge, "
          f"{sum(1 for e in eintraege if e.get('stimmen', 0) >= ARCHIV_KONSENS)} funktional bestaetigt")
    for e in eintraege:
        g = e["genesis"]
        marke = "BESTAETIGT" if e.get("stimmen", 0) >= ARCHIV_KONSENS else f"stimmen {e.get('stimmen', 0)}"
        print(f"  {e['id'][:8]}  hue {g.get('hue', 0):5.1f}  Fraktal {g.get('fraktal')}  "
              f"Stufe {e['geschichte'].get('stufe')}  Braeuche {e['geschichte'].get('braeuche')}  [{marke}]")
    return eintraege


if __name__ == "__main__":
    himmel()

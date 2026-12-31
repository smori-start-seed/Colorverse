# HwScan.py – Der Abdruck der Maschine (anonymisiert)
# Sammelt nur aggregierte, nicht-identifizierende Hardware-Informationen.
# Kein Hostname, keine MAC-Adresse, keine Kernel-Version.
# Je staerker sie von der Norm abweicht, desto individueller wird die Welt.
import hashlib
import json
import os
import platform
import shutil
from config import *


# ============================================================
#  DIE NORM - eine abstrakte Standardmaschine
# ============================================================

NORM = {
    "plattform": "Linux",
    "architektur": "x86_64",
    "prozessoren_bucket": 4,
    "speicher_bucket": 16,
    "platte_bucket": 500,
}


def _bucket(wert, schritte):
    """Quantisiert einen Wert in Buckets für Privacy."""
    if wert <= 0:
        return -1
    return max(1, round(wert / schritte))


# ============================================================
#  SCAN (anonymisiert)
# ============================================================

def scan():
    u = platform.uname()
    try:
        seite = os.sysconf("SC_PAGE_SIZE")
        rahmen = os.sysconf("SC_PHYS_PAGES")
        speicher_mb = seite * rahmen / (1024 * 1024)
    except (ValueError, OSError, AttributeError):
        speicher_mb = -1.0

    try:
        platte_mb = shutil.disk_usage(os.sep).total / (1024 * 1024)
    except OSError:
        platte_mb = -1.0

    return {
        "plattform": u.system or "unbekannt",
        "architektur": u.machine or "unbekannt",
        # Quantisiert für Privacy — keine exakten Werte
        "prozessoren_bucket": _bucket(os.cpu_count() or -1, 2),
        "speicher_bucket": _bucket(speicher_mb / 1024, 4),  # in GB-Buckets
        "platte_bucket": _bucket(platte_mb / 1024, 100),     # in 100GB-Buckets
    }


# ============================================================
#  ABWEICHUNG & INDIVIDUALITAET
# ============================================================

def abweichung(daten=None):
    daten = daten or scan()
    abw = 0.0

    if daten["plattform"] != NORM["plattform"]:
        abw += 0.10
    if daten["architektur"] != NORM["architektur"]:
        abw += 0.15

    for feld, gewicht in (
        ("prozessoren_bucket", 0.25),
        ("speicher_bucket", 0.20),
        ("platte_bucket", 0.20),
    ):
        norm_wert = NORM[feld]
        wert = daten[feld]
        if wert > 0:
            abw += gewicht * min(1.0, abs(wert - norm_wert) / max(1.0, norm_wert))
        else:
            abw += gewicht

    return min(1.0, abw)


def individualitaet():
    if not ENABLE_HWSCAN:
        return 0.0
    return abweichung()


def user_hue():
    """Die Farbe des Interactors - derselbe Versatz, den samen() der Welt
    einpraegt. Eine Zelle ist auf den User eingestellt, wenn ihre Farbe
    nahe an dieser Wurzel lebt. Ohne HW-Scan gibt es keinen Abstand."""
    if not ENABLE_HWSCAN:
        return None
    return (int(individualitaet() * 360.0)) % 360


# ============================================================
#  SIGNATUR & SAMEN (anonymisiert)
# ============================================================

def signatur(daten=None):
    daten = json.dumps(_kern(daten or scan()), sort_keys=True).encode()
    return hashlib.sha256(daten).hexdigest()


def stabile_signatur(daten=None):
    # Nur der ruhige Kern: Plattform und Architektur aendern sich
    # nicht mit Kernel-Updates.
    daten = daten or scan()
    kern = {k: daten[k] for k in ("plattform", "architektur")}
    welt_id = os.environ.get("FARB_OS_WELT_ID")
    if welt_id:
        kern["welt_id"] = welt_id
    return hashlib.sha256(json.dumps(kern, sort_keys=True).encode()).hexdigest()


def _kern(daten):
    return {k: daten[k] for k in (
        "plattform", "architektur", "prozessoren_bucket",
        "speicher_bucket", "platte_bucket"
    )}


def samen(engine):
    if not ENABLE_HWSCAN:
        return 0.0

    ind = individualitaet()

    feld = engine.harmonie_feld
    feld["stoerimpulse"] = min(1.0, feld["stoerimpulse"] * (0.5 + ind))
    feld["global_drift"] = min(1.0, feld["global_drift"] * (0.5 + ind))

    versatz = int(ind * 360.0)
    for z in engine.zellen:
        z.hue = (z.hue + versatz) % 360

    return ind


if __name__ == "__main__":
    d = scan()
    for k, v in d.items():
        print(f"{k:20}: {v}")
    print("Abweichung    :", round(abweichung(d), 3))
    print("Signatur      :", signatur(d))

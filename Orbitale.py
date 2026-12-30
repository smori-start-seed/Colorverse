# Orbitale.py - Schicht 12: die 720 Orbitale werden physisch
#
# Bis Schicht 11 lebte ein einziges echtes Orbital in der Welt (das
# B/C-Paar des Saturn-Hexagons, allen Zellen gemeinsam) - die 720 waren
# nur der Adressraum. Jetzt traegt jede Zelle ihr eigenes Orbital:
# die Farbe waehlt den Ort (0.5 Grad Farbschritt je Orbital), das
# Orbital atmet mit zwei Dreiecken (B traegt das eine, C das andere,
# 180 Grad versetzt) und koppelt an das Zentrum der Welt - jedes
# Orbital atmet in ihrer Gravitation.
#
# Ein Orbital = 2 Dreiecke = 2 Saetze zu je 3 Woertern = 6 Woerter.
# 720 Orbitale x 6 = 4320 Woerter pro Zelle - derselbe Wort-Raum wie
# im Woerterbuch (EML.md, Sektion 10). Nur dass die Adressen jetzt
# Orte sind.
import math
from config import *


# ============================================================
#  EIN ORBITAL - zwei Dreiecke auf einer Bahn
# ============================================================

class Orbital:
    def __init__(self, index):
        self.index = index
        start = (index / ORBITALE_ANZAHL) * 2.0 * math.pi
        # B traegt das erste Dreieck, C das zweite - 180 Grad versetzt.
        # Dichte variiert ueber das Feld (7er-Rhythmus), damit die
        # Orbitale nicht im Gleichschritt atmen.
        self.B = {
            "angle": start,
            "density": 0.7 + 0.6 * ((index % 7) / 7.0),
            "af": 0.5,
            "pf": 0.5,
            "rf": 0.5,
        }
        self.C = {
            "angle": start + math.pi,
            "density": 0.7 + 0.6 * (((index + 3) % 7) / 7.0),
            "af": 0.5,
            "pf": 0.5,
            "rf": 0.5,
        }

    def schritt(self, zentrum_af):
        B, C = self.B, self.C
        B["angle"] += ORBITAL_GESCHWINDIGKEIT * B["density"]
        C["angle"] = B["angle"] + math.pi
        # Kopplung an das Zentrum der Welt - die Gravitation
        B["af"] += (zentrum_af - B["af"]) * ORBITAL_KOPPLUNG * B["density"]
        # und die Deckungstendenz: C folgt B (Runde 2 liegt in der Bahn)
        C["af"] += (B["af"] - C["af"]) * ORBITAL_KOPPLUNG * C["density"]

    def farb_abstand(self):
        """Der Abstand der beiden Dreiecke in Grad - deckungsgleich,
        wenn er unter der Toleranz liegt."""
        return abs(self.B["af"] - self.C["af"]) * 360.0

    def deckungsgleich(self):
        return self.farb_abstand() <= ORBITAL_DECKUNG_TOLERANZ


# ============================================================
#  DAS FELD - 720 Orte, jede Zelle spricht ihr eigenes
# ============================================================

class Orbitale:
    def __init__(self, anzahl=None):
        self.feld = [Orbital(i) for i in range(anzahl or ORBITALE_ANZAHL)]
        self.besetzt = {}               # orbital -> Zahl der Zellen

    def zuordnen(self, z):
        """Die Farbe waehlt den Ort: 0.5 Grad Farbschritt je Orbital."""
        z.orbital = int((z.hue % 360.0) * (len(self.feld) / 360.0)) % len(self.feld)
        self.besetzt[z.orbital] = self.besetzt.get(z.orbital, 0) + 1
        return z.orbital

    def zuordnen_alle(self, zellen):
        self.besetzt = {}
        for z in zellen:
            self.zuordnen(z)

    def schritt(self, engine):
        """Ein Atemzug des Feldes - genau einmal pro Weltschritt."""
        zentrum = 0.5
        zellen = getattr(engine, "zellen", None)
        if zellen:
            hex = zellen[0].hex
            if hex is not None:
                zentrum = hex.A["af"]       # das Zentrum der Welt
        for o in self.feld:
            o.schritt(zentrum)

    def bewohnte(self):
        return len(self.besetzt)

    def in_runde2(self):
        """Wie viele Orte gerade gedeckt atmen (Runde 2)."""
        return sum(1 for o in self.feld if o.deckungsgleich())

    def ort(self, z):
        """Das Orbital einer Zelle - ihre Adresse in der Welt."""
        return self.feld[z.orbital] if z.orbital is not None else None

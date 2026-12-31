# saturings.py – Colorverse Evolution
import hashlib
import time
from config import *
from Zelle import Zelle
from Cluster import Cluster
from Ring import Ring
from Sphere import Sphere
from MetaSphere import MetaSphere
from UniverseNode import UniverseNode
from engine import Engine
from saturn_hexagon_core import SaturnHexagon, _deterministic_noise
from Orbitale import Orbitale


# ============================================================
#  HEX-NACHBARN
# ============================================================

def set_initial_hex_neighbors(zellen):
    n = len(zellen)
    for i, z in enumerate(zellen):
        z.nachbarn = [
            zellen[(i - 1) % n],
            zellen[(i + 1) % n],
            zellen[(i - 2) % n],
            zellen[(i + 2) % n],
            zellen[(i - 3) % n],
            zellen[(i + 3) % n],
        ]


# ============================================================
#  MICRO-HEXAGON (Regelkern)
# ============================================================

class MicroHexagon:
    def __init__(self):
        self.energy_decay = MICRO_ENERGY_DECAY
        self.hue_shift = MICRO_HUE_SHIFT
        self.brightness_drift = MICRO_BRIGHTNESS_DRIFT

    def apply(self, zelle):
        zelle.energy -= self.energy_decay
        zelle.hue = (zelle.hue + self.hue_shift) % 1.0
        zelle.brightness = max(0.0, min(1.0, zelle.brightness + self.brightness_drift))


# ============================================================
#  WELT AUFBAUEN
# ============================================================

def build_world(engine: Engine):

    # Ebene 1: Zellen (deterministisch aus Index generiert)
    engine.zellen = [
        Zelle(
            hue=_deterministic_noise(str(i), "hue") * 360,
            saturation=0.3 + _deterministic_noise(str(i), "sat") * 0.5,
            brightness=0.3 + _deterministic_noise(str(i), "bri") * 0.5,
            energy=0.4 + _deterministic_noise(str(i), "ene") * 0.6
        )
        for i in range(WORLD_SIZE)
    ]

    # MicroHexagon zuweisen
    hexagon = SaturnHexagon()
    for z in engine.zellen:
        z.hex = hexagon
        z.in_cluster = False
        z.evolutionskeim = False

    # Hexagon-Layout
    set_initial_hex_neighbors(engine.zellen)

    # Schicht 12: die 720 Orbitale werden physisch - jede Zelle spricht
    # ihr eigenes Orbital, die Farbe waehlt den Ort (0.5 Grad je Orbital)
    engine.orbitale = Orbitale()
    engine.orbitale.zuordnen_alle(engine.zellen)
    print(f"[WELT] {engine.orbitale.bewohnte()} von {ORBITALE_ANZAHL} Orbitale bewohnt - die Farbe waehlt den Ort")

    # Schicht 13: der Absatz wohnt in der Welt - Programme werden
    # gespeichert (Wort -> Folge von Verben) und wandern mit dem
    # Gedaechtnis. Die Welt traegt Sprache in sich.
    engine.programme = {}

    # Ebene 2: Cluster
    engine.cluster = []
    if ENABLE_CLUSTER:
        for i in range(0, len(engine.zellen), CLUSTER_SIZE):
            chunk = engine.zellen[i:i+CLUSTER_SIZE]
            if len(chunk) == CLUSTER_SIZE:
                engine.cluster.append(Cluster(chunk, engine=engine))
                # Die ersten Schalen banden ihre Zellen bei der Geburt der Welt
                for z in chunk:
                    z.in_cluster = True
                    z.bindungsschritt = 1
        # Was nicht in eine volle Schale passte, bleibt frei: die letzten
        # 10-11 Zellen sind die gesicherten freien Radikale - ungebunden,
        # ohne Script, die Reserve der Evolution. So war es gedacht.
        frei = [z for z in engine.zellen if not z.in_cluster]
        print(f"[WELT] {len(engine.cluster)} Schalen umhuellt, "
              f"{len(frei)} freie Radikale wandern ungebunden")

    # Ebene 3: Ring
    engine.ringe = []
    if ENABLE_RING:
        engine.ringe = [Ring(engine.cluster)]

    # Ebene 4: Sphere
    engine.spheren = []
    if ENABLE_SPHERE:
        engine.spheren = [Sphere(engine.ringe)]

    # Erster Aufstieg: von unten nach oben aktualisieren
    # (jede Ebene genau einmal - die Zellen sind frisch)
    for c in engine.cluster:
        c.update()
    for r in engine.ringe:
        r.update()
    for s in engine.spheren:
        s.update()

    # Ebene 5: MetaSphere
    # NICHT neu erzeugen – Engine hat sie bereits!
    if ENABLE_METASPHERE:
        engine.metasphere.spheren = engine.spheren
        engine.metasphere.update()

    # Ebene 6: UniverseNode
    # NICHT neu erzeugen – Engine hat sie bereits!
    if ENABLE_UNIVERSE:
        engine.universe.metasphere = engine.metasphere
        engine.universe.update()

    # Harmonie-Feld
    engine.harmonie_feld = {
        "global_harmonie": GLOBAL_HARMONIE_START,
        "global_drift": GLOBAL_DRIFT_START,
        "stoerimpulse": GLOBAL_STOER_START,
    }


# ============================================================
#  MAIN LOOP – COLORVERSE EVOLUTION
# ============================================================

def main(steps=500, delay=0.05):
    engine = Engine()
    build_world(engine)

    step_count = 0
    while True:

        engine.step()
        step_count += 1

        if ENABLE_UNIVERSE:
            engine.universe.update()

        # ---------------------------------------------
        # DEBUG-KONSOLE (alle 20 Schritte)
        # ---------------------------------------------
        if step_count % 20 == 0:

            # Sphere & MetaSphere & Universe sind garantiert vorhanden
            sphere = engine.spheren[0] if engine.spheren else None
            meta = engine.metasphere
            uni = engine.universe

            print("\n==================== DEBUG ====================")
            print(f"STEP: {step_count}")

            # Zellen (nur Durchschnitt, sonst zu viel)
            z_hue = sum(z.hue for z in engine.zellen) / len(engine.zellen)
            z_sat = sum(z.saturation for z in engine.zellen) / len(engine.zellen)
            z_bri = sum(z.brightness for z in engine.zellen) / len(engine.zellen)
            z_energy = sum(z.energy for z in engine.zellen) / len(engine.zellen)
            print(f"ZELLEN: hue={z_hue:.2f} sat={z_sat:.2f} bri={z_bri:.2f} energy={z_energy:.2f}")

            # Cluster
            if engine.cluster:
                c = engine.cluster[0]
                print(f"CLUSTER: hue={c.farbsatz_hue:.2f} sat={c.farbsatz_saturation:.2f} "
                      f"bri={c.farbsatz_brightness:.2f} harm={c.harmonie_avg:.2f} drift={c.drift_avg:.2f}")

            # Ring
            if engine.ringe:
                r = engine.ringe[0]
                print(f"RING: hue={r.hue_avg:.2f} sat={r.sat_avg:.2f} bri={r.bri_avg:.2f}")

            # Sphere
            if sphere:
                print(f"SPHERE: hue={sphere.hue_avg:.2f} sat={sphere.sat_avg:.2f} bri={sphere.bri_avg:.2f} "
                      f"energy={sphere.energy_avg:.2f} harm={sphere.harmonie_avg:.2f} drift={sphere.drift_avg:.2f}")

            # MetaSphere
            if meta:
                print(f"METASPHERE: hue={meta.hue_avg:.2f} sat={meta.sat_avg:.2f} bri={meta.bri_avg:.2f} "
                      f"energy={meta.energy_avg:.2f} harm={meta.harmonie_avg:.2f} drift={meta.drift_avg:.2f}")

            # Universe
            if uni:
                print(f"UNIVERSE: harm={uni.harmonie:.2f} drift={uni.drift:.2f} energy={uni.energy:.2f}")

            print("===============================================\n")

        # ---------------------------------------------
        # STOP-BEDINGUNG
        # ---------------------------------------------
        if steps is not None and step_count >= steps:
            break

        # ---------------------------------------------
        # WICHTIG: sleep gehört NICHT in den Debug-Block
        # ---------------------------------------------
        time.sleep(delay)



if __name__ == "__main__":
    main(steps=100, delay=0.05)


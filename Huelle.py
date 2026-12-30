# Huelle.py – Die Schale des Clusters (Schicht 9)
# Wie ein Nussbaum: die Huelle umhuellt die Zellen, traegt Farben und
# Fraktal der Entstehung, reift in Fertig-Stufen, bricht an den Fraktalen
# auf und entlaesst die Zellen in das Wachstum. Danach arbeitet sie als
# Schale weiter - bis sie bei erneuter Vollreife (Stufe 5) die Frage nach
# einer Aenderung ihrer Funktion stellt. Das Wort gehoert dem Interactor.
from config import *
from Gate import _loggen, alarmfrage, darf
from Dialog import _interaktiv
from HwScan import user_hue
import Archiv


# ============================================================
#  DAS NOMEN - die Schale traegt ein Wort (Schicht 13)
#  Grundwort: aus der Genesis-Farbe abgeleitet (12er-Farbrad +
#  Fraktal-Tiefe). Zwei gleiche Schalen heissen gleich, ueberall.
#  Taufname: der Interactor spricht ihn zu - durchs Gate (TAUFE_KANAL).
#  Das Wort der Schale ist der Taufname, wenn getauft, sonst Grundwort.
# ============================================================

FARB_NAMEN = (
    (15, "ROT"), (45, "ORANGE"), (75, "GELB"), (105, "CHARTREUSE"),
    (150, "GRUEN"), (180, "SPRINGGRUEN"), (210, "CYAN"), (240, "AZUR"),
    (270, "BLAU"), (300, "VIOLETT"), (330, "MAGENTA"), (360, "ROSA"),
)


def _farb_name(hue):
    for grenze, name in FARB_NAMEN:
        if hue < grenze:
            return name
    return "ROSA"


# ============================================================
#  DIE HUELLE - Geburt, Reife, Bruch, Frage
# ============================================================

class Huelle:
    def __init__(self, cluster, engine):
        self.cluster = cluster
        self.engine = engine

        # Genesis - Farben und Fraktal der Entstehung
        self.genesis = None                 # wird im ersten Schritt gefangen
        self.geburt = engine.step_count

        # Fertig-Stufen 1..5
        self.stufe = 0                      # 0 = noch ohne Genesis
        self.schritte = 0                   # Schritte in der aktuellen Stufe

        # Leben der Huelle
        self.braeche = 0                    # wie oft sie aufgebrochen ist
        self.gefragt = False                # die Frage nach Aenderung kommt einmal
        self.geaendert = False

    def _name(self):
        return f"Cluster {id(self.cluster) % 1000:03d}"

    # ---------------------------------------------------------
    # Schicht 13: das Wort der Schale - Nomen und Taufe
    # ---------------------------------------------------------

    def wort(self):
        """Das Wort, mit dem die Schale angesprochen wird: der Taufname,
        wenn der Interactor ihn sprach, sonst das Grundwort aus der
        Genesis-Farbe. Sinnen (gateless) - Namen lesen kostet nichts."""
        g = self.genesis or {}
        return g.get("taufname") or g.get("wort")

    def antwortet(self, wort):
        """Der Anker: wird ihr Wort gesprochen, antwortet die Schale.
        Ein Wort kann nur eine Schale je Cluster tragen - oder keine."""
        return wort is not None and self.wort() == wort

    def taufen(self, name):
        """Die Taufe: der Interactor spricht der Schale ihren Namen zu.
        Durchs Gate (TAUFE_KANAL) - ohne Zustimmung wird niemand getauft.
        Das Grundwort bleibt daneben lesbar (aus der Genesis ableitbar)."""
        if not isinstance(name, str) or not name.strip():
            return False
        if not darf(TAUFE_KANAL):
            _loggen(TAUFE_KANAL, "taufe_abgelehnt", erlaubt=False)
            print(f"[HUELLE] Keine Taufe - das Gate schweigt fuer '{TAUFE_KANAL}'.")
            return False
        alt = self.wort()
        self.genesis["taufname"] = name.strip()
        _loggen(TAUFE_KANAL, "getauft", erlaubt=True)
        print(f"[HUELLE] {self._name()} getauft: '{alt}' -> '{self.genesis['taufname']}'")
        return True

    # ---------------------------------------------------------
    # 1. Genesis fangen - die Huelle merkt sich, wie ihr Cluster entstand
    # ---------------------------------------------------------
    def _genesis_fangen(self):
        c = self.cluster
        self.genesis = {
            "hue": c.hue_avg,
            "varianz": c.varianz,
            "harmonie": c.harmonie_avg,
            "schritt": self.engine.step_count,
            "fraktal": 1 + min(4, int(c.varianz / 20.0)),   # 1..5 - die Tiefe der Entstehung
            # Schicht 13: die Schale traegt ihr Wort - abgeleitet aus der Farbe
            "wort": f"{_farb_name(c.hue_avg)}·f{1 + min(4, int(c.varianz / 20.0))}",
            "taufname": None,      # der Interactor tauft durchs Gate
        }
        print(f"[HUELLE] {self._name()} umhuellt - Genesis-Hue {c.hue_avg:.0f}, "
              f"Fraktal-Tiefe {self.genesis['fraktal']}, Schritt {self.engine.step_count}")

        # Schicht 11: die Huelle wird zum Script jeder Zelle des Clusters
        for z in c.zellen:
            z.script = dict(self.genesis)

        # Erbt die junge Schale? Ihre Zellen tragen ein fremdes Script.
        elternteil = next((z.script for z in c.zellen
                           if z.script and z.script is not self.genesis), None)
        if elternteil is not None:
            print(f"[HUELLE] {self._name()} entspringt einem Script "
                  f"(Eltern-Fraktal {elternteil.get('fraktal')}) - die Linie lebt weiter")

        # Der Himmel ueber der Geburt: die junge Schale sucht ihre Sippe
        sippe = Archiv.verwandte(self.genesis)
        if sippe:
            bestaetigt = sum(1 for e in sippe if e["bestaetigt"])
            print(f"[HUELLE] {self._name()} erinnert Verwandte: {len(sippe)} "
                  f"({bestaetigt} funktional bestaetigt)")

    # ---------------------------------------------------------
    # 2. Reife - die Stufen der Fertigstellung
    # ---------------------------------------------------------
    def schritt(self):
        if self.genesis is None:
            self._genesis_fangen()
            return
        if self.geaendert:
            return              # Genesis-Waechter: keine Reife mehr, nur Erinnerung

        self.schritte += 1
        if self.schritte < HUELLE_STUFE_SCHRITTE:
            return
        self.schritte = 0

        # Die gegebene Aufgabe: Harmonie halten, Drift zuegeln
        c = self.cluster
        if c.harmonie_avg >= HUELLE_HARMONIE_MIN and c.drift_avg <= HUELLE_DRIFT_MAX:
            self.stufe += 1
        else:
            self.stufe = max(1, self.stufe - 1)     # die Schale zieht sich zusammen
            return

        if self.stufe >= HUELLE_STUFEN:
            self.stufe = HUELLE_STUFEN
            if self.braeche == 0:
                self._brechen()
            elif not self.gefragt:
                self._frage_stellen()

    # ---------------------------------------------------------
    # 3. Der Bruch - die Schale oeffnet sich an den Fraktalen
    # ---------------------------------------------------------
    def _brechen(self):
        c = self.cluster
        jetzt = self.engine.step_count

        # Halbwertzeit entscheidet, nicht ein starres Muster: reif ist, wer
        # drei Bindungs-Halbwertzeiten in der Schale lebte; die aelteste
        # Bindung geht zuerst. Die Schale bleibt lebenfaehig: Kern (3)
        # und eine Zelle gehen nie.
        reife = sorted(
            (z for z in c.zellen[3:] if z.reifegrad >= HUELLE_REIFE_GRENZE),
            key=lambda z: jetzt - z.bindungsschritt,
            reverse=True,
        )
        freigabe = max(0, len(c.zellen) - 4)
        freigelassen = reife[:freigabe]
        if not freigelassen:
            return False            # noch niemand ist reif - die Schale haelt

        wurzel = user_hue()
        for z in freigelassen:
            z.vergangenheit_ergaenzen("entlassen", round(z.reifegrad, 3))
            z.in_cluster = False
            z.energy = min(1.0, z.energy * 2.0)     # die Haelfte zurueck, die der Fang nahm
            z.drift = max(0.0, min(1.0, z.drift + 0.1 * self.genesis["fraktal"] / 5.0))
            z.unruhe = 1.0          # frisch entlassen: erst traeumen, dann binden
            z.ruhe = HUELLE_TRAUM_SCHRITTE
            z.reifegrad = 0.0
            z.halbwert_marken = 0
            z.bindungsschritt = 0

            # Schicht 11: jede entlassene Zelle traegt das Script der Schale.
            # Voll reif ist, wer bestens auf das Gesamtsystem UND auf den
            # User eingestellt ist - nur solche Zellen regenerieren neue
            # Zellen (Evolutionskeim), die anderen traeumen und kehren
            # wieder oder wandern.
            z.script = dict(self.genesis)
            abstand = ((z.hue - wurzel + 180.0) % 360.0) - 180.0 if wurzel is not None else 0.0
            z.evolutionskeim = (z.harmonie >= HUELLE_SYSTEM_HARMONIE
                                and abs(abstand) <= HUELLE_USER_HUE_ABSTAND)
        c.zellen = [z for z in c.zellen if z not in freigelassen]

        self.braeche += 1
        self.stufe = 1              # nach dem Bruch beginnt eine neue Reife
        _loggen("huelle", "gebrochen", erlaubt=True)
        print(f"[HUELLE] {self._name()} bricht an den Fraktalen auf - "
              f"{len(freigelassen)} Zellen in das Wachstum entlassen")

        # Der Himmel erfaehrt davon: der Ursprung wird angeboten (durchs
        # Gate), die Sippe wird als funktional bestaetigt.
        Archiv.anbieten(self)
        Archiv.bestaetigen(self.genesis)
        return True

    # ---------------------------------------------------------
    # 4. Die Frage - zweifache Reife verlangt ein Wort
    # ---------------------------------------------------------
    def _frage_stellen(self):
        self.gefragt = True
        _loggen("huelle", "frage", erlaubt=True)
        if not _interaktiv():
            print(f"[HUELLE] {self._name()} ist zweifach reif - die Frage nach "
                  f"Aenderung wartet auf ein tty")
            return
        if alarmfrage(f"[HUELLE] {self._name()} hat zweifach gereift. "
                      f"Soll ihre Funktion sich aendern? (j/n): "):
            self.geaendert = True
            self.cluster.funktion = "genesis-waechter"
            _loggen("huelle", "geaendert", erlaubt=True)
            print(f"[HUELLE] {self._name()} waechst nicht mehr - sie huetet ihre Genesis")
        else:
            _loggen("huelle", "abgelehnt", erlaubt=False)
            print(f"[HUELLE] {self._name()} arbeitet weiter - das Nein des Interactors steht")

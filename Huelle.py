# Huelle.py – Die Schale des Clusters (Schicht 9)
# Wie ein Nussbaum: die Huelle umhuellt die Zellen, traegt Farben und
# Fraktal der Entstehung, reift in Fertig-Stufen, bricht an den Fraktalen
# auf und entlaesst die Zellen in das Wachstum. Danach arbeitet sie als
# Schale weiter - bis sie bei erneuter Vollreife (Stufe 5) die Frage nach
# einer Aenderung ihrer Funktion stellt. Das Wort gehoert dem Interactor.
from config import *
from Gate import _loggen, alarmfrage
from Dialog import _interaktiv
from HwScan import user_hue
import Archiv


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

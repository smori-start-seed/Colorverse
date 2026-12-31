import json
import os
import tempfile
import unittest
import wave
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import mock_open, patch

import Archiv
import Dialog
import Gedaechtnis
import Gate
import HwScan
import installation
import Klang
import Schatten
import Terminal
import Huelle as huelle_modul
from Huelle import Huelle as HuelleKlasse
from Zelle import Zelle
from saturn_hexagon_core import SaturnHexagon


class ArchivTests(unittest.TestCase):
    def test_schreiben_lesen(self):
        with tempfile.TemporaryDirectory() as tmp, patch(
            "Archiv.ARCHIV_DATEI", str(Path(tmp, "archiv.jsonl"))
        ):
            eintraege = [{
                "id": "a",
                "genesis": {},
                "geschichte": {},
                "stimmen": 0,
                "welten": [],
            }]
            Archiv._schreiben(eintraege)
            self.assertEqual(Archiv._lesen(), eintraege)
            with open(Archiv.ARCHIV_DATEI, "a", encoding="utf-8") as datei:
                datei.write("invalid\n")
            self.assertEqual(Archiv._lesen(), eintraege)

    def test_verbundene(self):
        eintraege = [
            {
                "id": "a",
                "genesis": {"hue": 100, "fraktal": 2},
                "stimmen": 2,
                "welten": ["welt-a"],
            },
            {
                "id": "b",
                "genesis": {"hue": 110, "fraktal": 2},
                "stimmen": 0,
                "welten": [],
            },
            {
                "id": "c",
                "genesis": {"hue": 200, "fraktal": 3},
                "stimmen": 2,
                "welten": [],
            },
        ]
        with tempfile.TemporaryDirectory() as tmp, patch(
            "Archiv.ARCHIV_DATEI", str(Path(tmp, "archiv.jsonl"))
        ):
            Archiv._schreiben(eintraege)
            sippe = Archiv.verwandte({"hue": 105, "fraktal": 2})
            self.assertEqual([e["id"] for e in sippe], ["a", "b"])
            self.assertTrue(sippe[0]["bestaetigt"])
            self.assertFalse(sippe[1]["bestaetigt"])

    def test_anbieten_und_bestaetigen(self):
        huelle = SimpleNamespace(
            genesis={"hue": 100.0, "fraktal": 2},
            stufe=3,
            braeche=1,
            engine=SimpleNamespace(step_count=10),
            geburt=5,
            cluster=SimpleNamespace(funktion="huelle"),
            _name=lambda: "Cluster 001",
        )
        with tempfile.TemporaryDirectory() as tmp, patch(
            "Archiv.ARCHIV_DATEI", str(Path(tmp, "archiv.jsonl"))
        ), patch("Archiv.darf", return_value=True), patch(
            "Archiv._loggen"
        ), patch("Archiv.stabile_signatur", return_value="abcdef12"):
            eid = Archiv.anbieten(huelle)
            self.assertIsNotNone(eid)
            self.assertEqual(len(Archiv._lesen()), 1)
            self.assertEqual(Archiv.bestaetigen(huelle.genesis, quelle="welt-a"), 1)
            eintrag = Archiv._lesen()[0]
            self.assertEqual(eintrag["stimmen"], 1)
            self.assertEqual(eintrag["welten"], ["welt-a"])
            Archiv.bestaetigen(huelle.genesis, quelle="welt-a")
            self.assertEqual(Archiv._lesen()[0]["stimmen"], 1)

        with tempfile.TemporaryDirectory() as tmp, patch(
            "Archiv.ARCHIV_DATEI", str(Path(tmp, "archiv.jsonl"))
        ), patch("Archiv.darf", return_value=False), patch("Archiv._loggen"):
            self.assertIsNone(Archiv.anbieten(huelle))
            self.assertEqual(Archiv._lesen(), [])


class GateTests(unittest.TestCase):
    def test_zustimmen_darf_und_widerruf(self):
        with tempfile.TemporaryDirectory() as tmp, patch.multiple(
            Gate,
            GATE_LEDGER_DATEI=str(Path(tmp, "ledger.json")),
            GATE_LEDGER_TEMPO=str(Path(tmp, "ledger.tmp")),
            GATE_LOG_DATEI=str(Path(tmp, "gate.log")),
        ), patch("Gate.hardware_signatur", return_value="hardware"):
            self.assertFalse(Gate.darf("kanal", schritt=1))
            Gate.zustimmen("kanal", zweck="test", schritt=10, dauer=5)
            self.assertTrue(Gate.darf("kanal", schritt=10))
            self.assertTrue(Gate.darf("kanal", schritt=15))
            self.assertFalse(Gate.darf("kanal", schritt=16))
            Gate.zustimmen("kanal", schritt=20, dauer=None)
            self.assertTrue(Gate.darf("kanal", schritt=100))
            Gate.widerrufen("kanal")
            self.assertFalse(Gate.darf("kanal", schritt=100))

    def test_senden_empfangen(self):
        with tempfile.TemporaryDirectory() as tmp, patch.multiple(
            Gate,
            GATE_LEDGER_DATEI=str(Path(tmp, "ledger.json")),
            GATE_LEDGER_TEMPO=str(Path(tmp, "ledger.tmp")),
            GATE_LOG_DATEI=str(Path(tmp, "gate.log")),
        ), patch("Gate.hardware_signatur", return_value="hardware"):
            Gate.zustimmen("kanal", schritt=0, dauer=None)
            self.assertEqual(Gate.senden("kanal", {"x": 1}, schritt=1), {"x": 1})
            self.assertEqual(Gate.empfangen("kanal", {"x": 1}, schritt=1), {"x": 1})
            Gate.widerrufen("kanal")
            self.assertIsNone(Gate.senden("kanal", {"x": 1}, schritt=1))


class SchattenTests(unittest.TestCase):
    def test_entscheide(self):
        with patch("Schatten.SCHATTEN_TOLERANZ", 0.05):
            vorher = {"harmonie": 0.5, "drift": 0.2}
            nachher = {"harmonie": 0.48, "drift": 0.21}
            ergebnis = Schatten.entscheide(vorher, nachher)
            self.assertTrue(ergebnis["annahme"])
            self.assertAlmostEqual(ergebnis["harmonie_delta"], -0.02)
            self.assertAlmostEqual(ergebnis["drift_delta"], 0.01)
            nachher = {"harmonie": 0.4, "drift": 0.3}
            self.assertFalse(Schatten.entscheide(vorher, nachher)["annahme"])

    def test_zustand_kopieren_und_einspielen(self):
        zelle = Zelle(hue=10)
        zelle.hex = SaturnHexagon()
        engine = SimpleNamespace(
            zellen=[zelle],
            harmonie_feld={
                "global_harmonie": 0.5,
                "global_drift": 0.4,
                "stoerimpulse": 0.5,
            },
        )
        zustand = Schatten._zustand_kopieren(engine)
        ziel_zelle = Zelle()
        ziel_zelle.hex = SaturnHexagon()
        ziel = SimpleNamespace(zellen=[ziel_zelle], harmonie_feld={})
        self.assertTrue(Schatten._zustand_einspielen(ziel, zustand))
        self.assertEqual(ziel_zelle.hue, 10)
        self.assertEqual(ziel.harmonie_feld["global_harmonie"], 0.5)
        self.assertFalse(
            Schatten._zustand_einspielen(
                SimpleNamespace(zellen=[], harmonie_feld={}), zustand
            )
        )


class TerminalUndKlangTests(unittest.TestCase):
    def test_rgb_und_block(self):
        self.assertEqual(Terminal._rgb(0, 1, 1), (255, 0, 0))
        self.assertEqual(Terminal._rgb(120, 1, 1), (0, 255, 0))
        self.assertIn("48;2;1;2;3", Terminal._block(1, 2, 3))

    def test_akkord_und_erzeuge(self):
        engine = SimpleNamespace(
            metasphere=SimpleNamespace(hue_avg=0.0),
            universe=SimpleNamespace(harmonie=0.8, drift=0.2, energy=0.5),
            harmonie_feld={"stoerimpulse": 0.1},
        )
        stimmen = Klang._akkord(engine)
        self.assertEqual(len(stimmen), 4)
        self.assertAlmostEqual(stimmen[0][0], Klang.KLANG_MIN_FREQ)
        with tempfile.TemporaryDirectory() as tmp, patch("Klang.ENABLE_KLANG", True):
            datei = str(Path(tmp, "ton"))
            ergebnis = Klang.erzeuge(engine, dauer=0.01, datei=datei)
            self.assertTrue(ergebnis.endswith(".wav"))
            with wave.open(ergebnis, "rb") as datei:
                self.assertEqual(datei.getnchannels(), 1)
                self.assertEqual(datei.getframerate(), Klang.SR)


class HwScanTests(unittest.TestCase):
    def daten(self):
        return {
            "plattform": "Linux",
            "kernel": "6.0",
            "architektur": "x86_64",
            "host": "standardhost",
            "prozessoren": 4,
            "speicher": 16000,
            "platte": 500000,
            "mac": 123,
        }

    def test_abweichung_und_signatur(self):
        daten = self.daten()
        self.assertEqual(HwScan.abweichung(daten), 0.0)
        self.assertEqual(len(HwScan.signatur(daten)), 64)
        with patch.dict(os.environ, {"FARB_OS_WELT_ID": ""}):
            ohne = HwScan.stabile_signatur(daten)
        with patch.dict(os.environ, {"FARB_OS_WELT_ID": "welt-a"}):
            mit = HwScan.stabile_signatur(daten)
        self.assertNotEqual(ohne, mit)


class DialogTests(unittest.TestCase):
    def test_zustand(self):
        engine = SimpleNamespace(
            step_count=7,
            universe=SimpleNamespace(
                modus="sanft", harmonie=0.8, drift=0.2, energy=0.5
            ),
            harmonie_feld={"stoerimpulse": 0.1},
        )
        self.assertEqual(
            Dialog._zustand(engine),
            {
                "schritt": 7,
                "modus": "sanft",
                "harmonie": 0.8,
                "drift": 0.2,
                "energie": 0.5,
                "stoerimpulse": 0.1,
            },
        )

    def test_impuls_anwenden_und_einmal_patch(self):
        engine = SimpleNamespace(
            zellen=[Zelle(hue=350)],
            harmonie_feld={"stoerimpulse": 0.5},
        )
        self.assertTrue(
            Dialog._impuls_anwenden(
                engine, {"hue_versatz": 20, "stoerimpulse": 0.8}
            )
        )
        self.assertEqual(engine.zellen[0].hue, 10)
        self.assertEqual(engine.harmonie_feld["stoerimpulse"], 0.8)

        engine = SimpleNamespace(
            zellen=[Zelle(hue=0)], harmonie_feld={"stoerimpulse": 0.5}
        )
        patch_eins = Dialog._einmal_patch({"hue_versatz": 10})
        patch_eins(engine)
        patch_eins(engine)
        self.assertEqual(engine.zellen[0].hue, 10)


class InstallationTests(unittest.TestCase):
    def test_emack_wahl(self):
        self.assertTrue(installation._emack_wahl("0"))
        self.assertTrue(installation._emack_wahl("a"))
        self.assertFalse(installation._emack_wahl("1"))
        self.assertFalse(installation._emack_wahl("b"))


class HuelleTests(unittest.TestCase):
    def make_huelle(self):
        huelle = HuelleKlasse(
            SimpleNamespace(funktion="huelle"),
            SimpleNamespace(step_count=1),
        )
        huelle.genesis = {"wort": "GRUEN·f2", "taufname": None}
        return huelle

    def test_farb_name(self):
        self.assertEqual(huelle_modul._farb_name(0), "ROT")
        self.assertEqual(huelle_modul._farb_name(15), "ORANGE")
        self.assertEqual(huelle_modul._farb_name(359), "ROSA")

    def test_wort_und_antwortet(self):
        huelle = self.make_huelle()
        self.assertEqual(huelle.wort(), "GRUEN·f2")
        self.assertTrue(huelle.antwortet("GRUEN·f2"))
        self.assertFalse(huelle.antwortet(None))

    def test_taufen(self):
        huelle = self.make_huelle()
        with patch("Huelle.darf", return_value=True), patch("Huelle._loggen"):
            self.assertTrue(huelle.taufen("Neuer Name"))
        self.assertEqual(huelle.wort(), "Neuer Name")
        with patch("Huelle.darf", return_value=False), patch("Huelle._loggen"):
            self.assertFalse(huelle.taufen("Anderer Name"))
        self.assertEqual(huelle.wort(), "Neuer Name")


class GedaechtnisTests(unittest.TestCase):
    def test_verschluesseln_entschluesseln(self):
        with patch("Gedaechtnis._schluessel", return_value=b"test-key"):
            paket = Gedaechtnis._verschluesseln(b"Test")
            self.assertEqual(Gedaechtnis._entschluesseln(paket), b"Test")

    def test_zustand_programme(self):
        engine = SimpleNamespace(
            zellen=[],
            cluster=[],
            harmonie_feld={},
            step_count=1,
            programme={"x": ["spark"]},
        )
        self.assertEqual(
            Gedaechtnis._zustand(engine)["programme"], {"x": ["spark"]}
        )

    def test_laden_fehlt(self):
        with tempfile.TemporaryDirectory() as tmp, patch(
            "Gedaechtnis.GEDAECHTNIS_DATEI", str(Path(tmp, "missing"))
        ):
            self.assertFalse(Gedaechtnis.laden(SimpleNamespace()))


if __name__ == "__main__":
    unittest.main()

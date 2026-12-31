import math
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import config
import saturings
from Cluster import Cluster
from MetaSphere import MetaSphere
from Orbitale import Orbital, Orbitale
from Ring import Ring
from Sphere import Sphere
from UniverseNode import UniverseNode
from Zelle import Zelle
from engine import Engine
from saturn_hexagon_core import SaturnHexagon


def make_zellen(anzahl=11):
    return [
        Zelle(hue=float(i * 10), saturation=0.5, brightness=0.5, energy=1.0)
        for i in range(anzahl)
    ]


def farbsatz(hue, saturation, brightness):
    return SimpleNamespace(get_farbsatz=lambda: (hue, saturation, brightness))


class ZelleTests(unittest.TestCase):
    def test_clamp(self):
        z = Zelle(hue=370, saturation=1.2, brightness=-0.1, energy=2.0)
        z.drift = 1.5
        z.harmonie = -0.2
        z.clamp()
        self.assertEqual(z.hue, 10)
        self.assertEqual(z.saturation, 1)
        self.assertEqual(z.brightness, 0)
        self.assertEqual(z.energy, 1)
        self.assertEqual(z.drift, 1)
        self.assertEqual(z.harmonie, 0)

    def test_berechne_drift(self):
        z = Zelle(hue=0)
        z.nachbarn = [SimpleNamespace(hue=10), SimpleNamespace(hue=350)]
        z.berechne_drift()
        self.assertAlmostEqual(z.drift, 10 / 180)
        z.nachbarn = []
        z.berechne_drift()
        self.assertEqual(z.drift, 0.0)

    def test_berechne_harmonie(self):
        z = Zelle()
        z.nachbarn = [SimpleNamespace(hue=0), SimpleNamespace(hue=0)]
        z.berechne_harmonie()
        self.assertEqual(z.harmonie, 1.0)
        z.nachbarn = [SimpleNamespace(hue=0), SimpleNamespace(hue=180)]
        z.berechne_harmonie()
        self.assertEqual(z.harmonie, 0.0)

    def test_notfall(self):
        z = Zelle(hue=10, saturation=0.1, brightness=0.1)
        self.assertTrue(z.notfall())
        self.assertEqual(z.hue, 190)
        self.assertGreaterEqual(z.saturation, 0.25)
        self.assertGreaterEqual(z.brightness, 0.25)

    def test_failsafe(self):
        z = Zelle(saturation=0.5, brightness=0.5)
        z.drift = 0.1
        z.harmonie = 0.9
        self.assertFalse(z.failsafe())
        z.saturation = 0.1
        self.assertTrue(z.failsafe())

    def test_vergangenheit_ergaenzen(self):
        with patch("Zelle.HUELLE_HISTORIE_TIEFE", 3):
            z = Zelle()
            for i in range(5):
                z.vergangenheit_ergaenzen(f"e{i}")
            self.assertEqual(len(z.vergangenheit), 3)
            self.assertEqual(z.vergangenheit[-1], ("e4",))


class ClusterTests(unittest.TestCase):
    def test_cluster_erfordert_11_zellen(self):
        with self.assertRaises(ValueError):
            Cluster(make_zellen(10))

    def test_berechne_clusterwerte(self):
        cluster = Cluster(make_zellen())
        cluster.berechne_clusterwerte()
        self.assertEqual(cluster.hue_avg, 50.0)
        self.assertEqual(cluster.sat_avg, 0.5)
        self.assertEqual(cluster.energy_avg, 1.0)
        self.assertGreater(cluster.varianz, 0)

    def test_farbsatz(self):
        cluster = Cluster(make_zellen())
        cluster.berechne_clusterwerte()
        cluster.berechne_farbsatz()
        hue, saturation, brightness = cluster.get_farbsatz()
        self.assertTrue(0 <= hue < 360)
        self.assertTrue(0 <= saturation <= 1)
        self.assertTrue(0 <= brightness <= 1)

    def test_update_setzt_nachbarn(self):
        zellen = make_zellen()
        cluster = Cluster(zellen)
        cluster.update()
        for i, zelle in enumerate(zellen):
            self.assertEqual(
                zelle.nachbarn,
                [zellen[(i - 1) % 11], zellen[(i + 1) % 11]],
            )


class HierarchieTests(unittest.TestCase):
    def test_ring_aggregation(self):
        ring = Ring([
            farbsatz(0.0, 0.2, 0.4),
            farbsatz(100.0, 0.4, 0.6),
        ])
        ring.berechne_ring_farbsatz()
        hue, saturation, brightness = ring.get_farbsatz()
        self.assertAlmostEqual(hue, 50.0)
        self.assertAlmostEqual(saturation, 0.3)
        self.assertAlmostEqual(brightness, 0.5)
        leer = Ring([])
        leer.berechne_ring_farbsatz()
        self.assertEqual(leer.get_farbsatz(), (0.0, 0.0, 0.0))

    def test_sphere_aggregation(self):
        sphere = Sphere([
            farbsatz(0.0, 0.2, 0.4),
            farbsatz(100.0, 0.4, 0.6),
        ])
        sphere.berechne_sphere_farbsatz()
        self.assertAlmostEqual(sphere.hue_avg, 50.0)
        self.assertAlmostEqual(sphere.sat_avg, 0.3)
        self.assertAlmostEqual(sphere.bri_avg, 0.5)
        self.assertAlmostEqual(sphere.energy_avg, 0.5)
        leer = Sphere([])
        leer.berechne_sphere_farbsatz()
        self.assertEqual(leer.get_farbsatz(), (0.0, 0.0, 0.0))

    def test_metasphere_aggregation(self):
        spheren = [
            SimpleNamespace(
                hue_avg=10.0, sat_avg=0.2, bri_avg=0.4,
                energy_avg=0.5, harmonie_avg=0.6, drift_avg=0.1,
            ),
            SimpleNamespace(
                hue_avg=30.0, sat_avg=0.4, bri_avg=0.6,
                energy_avg=0.7, harmonie_avg=0.8, drift_avg=0.3,
            ),
        ]
        meta = MetaSphere(spheren)
        meta.berechne_metasphere()
        self.assertAlmostEqual(meta.hue_avg, 20.0)
        self.assertAlmostEqual(meta.sat_avg, 0.3)
        self.assertAlmostEqual(meta.bri_avg, 0.5)
        self.assertAlmostEqual(meta.energy_avg, 0.6)
        self.assertAlmostEqual(meta.get_meta()["harmonie"], 0.7)


class UniverseNodeTests(unittest.TestCase):
    def make_node(self):
        engine = SimpleNamespace(
            harmonie_feld={
                "global_harmonie": 0.5,
                "global_drift": 0.4,
                "stoerimpulse": 0.5,
            }
        )
        meta = SimpleNamespace(
            harmonie_avg=0.8,
            drift_avg=0.2,
            energy_avg=0.5,
        )
        return UniverseNode(engine, meta), engine

    def test_berechne_universe_farbsatz(self):
        node, _ = self.make_node()
        node.berechne_universe_farbsatz()
        self.assertEqual(node.harmonie, 0.8)
        self.assertEqual(node.drift, 0.2)
        self.assertEqual(node.energy, 0.5)

    def test_berechne_trends_begrenzt(self):
        node, _ = self.make_node()
        for _ in range(205):
            node.berechne_trends()
        self.assertEqual(len(node.harmonie_trend), 200)
        self.assertEqual(len(node.drift_trend), 200)
        self.assertEqual(len(node.energy_trend), 200)

    def test_waehle_modus(self):
        node, _ = self.make_node()
        node.harmonie = 0.8
        node.drift = 0.2
        node.energy = 0.5
        node.waehle_modus()
        self.assertEqual(node.modus, "sanft")
        node.drift = 0.6
        node.waehle_modus()
        self.assertEqual(node.modus, "chaotisch")
        node.drift = 0.4
        node.energy = 0.5
        node.harmonie = 0.5
        node.waehle_modus()
        self.assertEqual(node.modus, "intelligent")
        node.energy = 0.9
        node.waehle_modus()
        self.assertEqual(node.modus, "chaotisch")

    def test_rueckkopplung_ins_evolutionsfeld(self):
        node, engine = self.make_node()
        node.modus = "sanft"
        node.rueckkopplung_ins_evolutionsfeld()
        self.assertGreater(engine.harmonie_feld["global_harmonie"], 0.5)
        self.assertLess(engine.harmonie_feld["global_drift"], 0.4)
        self.assertLess(engine.harmonie_feld["stoerimpulse"], 0.5)

        engine.harmonie_feld = {
            "global_harmonie": 0.5,
            "global_drift": 0.4,
            "stoerimpulse": 0.5,
        }
        node.modus = "chaotisch"
        node.drift = 0.6
        node.rueckkopplung_ins_evolutionsfeld()
        self.assertLess(engine.harmonie_feld["global_harmonie"], 0.5)
        self.assertGreater(engine.harmonie_feld["global_drift"], 0.4)
        self.assertGreater(engine.harmonie_feld["stoerimpulse"], 0.5)


class SaturnHexagonTests(unittest.TestCase):
    def test_update_saturn(self):
        hexagon = SaturnHexagon()
        alt = hexagon.B["angle"]
        hexagon._update_saturn()
        self.assertAlmostEqual(hexagon.B["angle"], alt + 0.015)
        self.assertAlmostEqual(hexagon.C["angle"], hexagon.B["angle"] + math.pi)
        self.assertAlmostEqual(hexagon.B["x"], math.cos(hexagon.B["angle"]))

    def test_apply(self):
        hexagon = SaturnHexagon()
        zelle = Zelle()
        with patch("saturn_hexagon_core.random.random", return_value=0.5):
            hexagon.apply(zelle)
        self.assertTrue(math.isfinite(zelle.hue))
        self.assertTrue(math.isfinite(zelle.saturation))
        self.assertTrue(math.isfinite(zelle.brightness))
        self.assertTrue(math.isfinite(zelle.energy))


class SaturingsTests(unittest.TestCase):
    def test_set_initial_hex_neighbors(self):
        zellen = make_zellen(6)
        saturings.set_initial_hex_neighbors(zellen)
        self.assertEqual(len(zellen[0].nachbarn), 6)
        self.assertIs(zellen[0].nachbarn[0], zellen[5])
        self.assertIs(zellen[0].nachbarn[1], zellen[1])

    def test_microhexagon_apply(self):
        micro = saturings.MicroHexagon()
        zelle = Zelle(hue=0.5, brightness=0.5, energy=1.0)
        micro.apply(zelle)
        self.assertAlmostEqual(zelle.energy, 1.0 - config.MICRO_ENERGY_DECAY)
        self.assertAlmostEqual(zelle.hue, (0.5 + config.MICRO_HUE_SHIFT) % 1.0)
        self.assertAlmostEqual(
            zelle.brightness,
            min(1.0, 0.5 + config.MICRO_BRIGHTNESS_DRIFT),
        )

    def test_build_world_klein(self):
        with patch("saturings.WORLD_SIZE", 22), patch("builtins.print"):
            engine = Engine()
            saturings.build_world(engine)
            self.assertEqual(len(engine.zellen), 22)
            self.assertEqual(len(engine.cluster), 2)
            self.assertEqual(len(engine.ringe), 1)
            self.assertEqual(len(engine.spheren), 1)
            self.assertIsNotNone(engine.orbitale)
            self.assertEqual(engine.programme, {})
            engine.step()
            self.assertEqual(engine.step_count, 1)


class OrbitaleTests(unittest.TestCase):
    def test_zuordnen_alle(self):
        feld = Orbitale(4)
        zellen = [Zelle(hue=hue) for hue in (0, 90, 180, 270)]
        feld.zuordnen_alle(zellen)
        self.assertEqual([z.orbital for z in zellen], [0, 1, 2, 3])
        self.assertEqual(feld.bewohnte(), 4)
        self.assertIs(feld.ort(zellen[0]), feld.feld[0])

    def test_orbital_schritt_und_deckung(self):
        orbital = Orbital(0)
        alt = orbital.B["angle"]
        orbital.schritt(0.5)
        self.assertNotEqual(orbital.B["angle"], alt)
        orbital.B["af"] = orbital.C["af"]
        self.assertTrue(orbital.deckungsgleich())
        orbital.C["af"] = orbital.B["af"] + 1.0
        self.assertFalse(orbital.deckungsgleich())

    def test_orbitale_schritt(self):
        feld = Orbitale(2)
        engine = SimpleNamespace(
            zellen=[SimpleNamespace(hex=SimpleNamespace(A={"af": 0.5}))]
        )
        alt = [o.B["angle"] for o in feld.feld]
        feld.schritt(engine)
        self.assertNotEqual([o.B["angle"] for o in feld.feld], alt)


if __name__ == "__main__":
    unittest.main()

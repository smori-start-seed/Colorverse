# ============================================================
#  CONFIG.PY – Zentrale Konfiguration für das Colorverse
#  Vollständige, harmonische, ring-basierte Evolution
# ============================================================


# ------------------------------------------------------------
# 1) Feature-Toggles – Aktiviert/Deaktiviert ganze Ebenen
# ------------------------------------------------------------

ENABLE_CLUSTER = True          # Ebene 2: Clusterbildung
ENABLE_RING = True             # Ebene 3: Ring (harmonische Glättung)
ENABLE_SPHERE = True           # Ebene 4: Sphere (globale Muster)
ENABLE_METASPHERE = True       # Ebene 5: MetaSphere (Meta-Muster)
ENABLE_UNIVERSE = True         # Ebene 6: UniverseNode (Aggregat)


# ------------------------------------------------------------
# 2) Welt-Parameter – Grundstruktur des Colorverse
# ------------------------------------------------------------

WORLD_SIZE = 1000              # Anzahl der Zellen im Colorverse
                               # 90 Schalen x 11 = 990 gebundene Zellen; der
                               # Rest (10-11) sind die gesicherten freien
                               # Radikale - bewusst ungebunden, die Reserve
                               # der Evolution (kein Rundungsfehler)
CLUSTER_SIZE = 11              # Zellen pro Cluster (harmonisch)
RING_COUNT = 1                 # Anzahl der Ringe (meist 1)


# ------------------------------------------------------------
# 3) Startwerte für Zellen – Initialisierung der Welt
# ------------------------------------------------------------

START_HUE_RANGE = (0, 360)     # Start-Farbwinkel
START_SAT_RANGE = (0.3, 0.8)   # Start-Sättigung
START_BRI_RANGE = (0.3, 0.8)   # Start-Helligkeit
START_ENERGY_RANGE = (0.4, 1.0)# Start-Energie

# Globale Start-Harmonie
GLOBAL_HARMONIE_START = 1.0
GLOBAL_DRIFT_START = 0.4
GLOBAL_STOER_START = 0.9


# ------------------------------------------------------------
# 4) MicroHexagon – Mikroevolution der Zellen
# ------------------------------------------------------------

MICRO_ENERGY_DECAY = 0.01      # Energieverlust pro Schritt
MICRO_HUE_SHIFT = 0.001        # Farbdrift pro Schritt
MICRO_BRIGHTNESS_DRIFT = 0.002 # Helligkeitsdrift pro Schritt


# ------------------------------------------------------------
# 5) Evolutionsparameter – Schwellen & Dynamik
# ------------------------------------------------------------

DRIFT_THRESHOLD = 0.40         # Ab wann Drift kritisch wird
ENERGY_THRESHOLD = 0.60        # Mindestenergie für Evolution
HARMONIE_THRESHOLD = 0.50      # Mindestharmonie für Stabilität

KEIM_MINIMUM = 11              # Mindestgröße für Evolutionskeime


# ------------------------------------------------------------
# 6) Engine-Parameter – Simulationssteuerung
# ------------------------------------------------------------

ENGINE_STEPS_PER_TICK = 1      # Schritte pro Engine-Tick
DEBUG_INTERVAL = 20            # Ausgabeintervall
ENABLE_LOGGING = True          # Debug-Ausgabe aktivieren


# ------------------------------------------------------------
# 7) Regelkern-Auswahl – Hexagon-Logik
# ------------------------------------------------------------

HEXAGON_CORE = "saturn"        # "saturn" = harmonische Evolution

def load_hexagon():
    if HEXAGON_CORE == "saturn":
        from saturn_hexagon_core import SaturnHexagon
        return SaturnHexagon()
    else:
        raise ValueError(f"Unbekannter Regelkern: {HEXAGON_CORE}")


# ------------------------------------------------------------
# 8) UI-Parameter – Darstellung & Debug
# ------------------------------------------------------------

UI_THEME = "dark"
UI_SHOW_CLUSTER = True
UI_SHOW_NEIGHBORS = False
UI_ANIMATION_SPEED = 1.0


# ------------------------------------------------------------
# 9) Systeminfo
# ------------------------------------------------------------

COLORVERSE_VERSION = "1.1.0-harmony"


# ------------------------------------------------------------
# 10) FARB-OS - Persistenz, Gate & Schattenlauf
# ------------------------------------------------------------

GEDAECHTNIS_DATEI = "colorverse_geist.bin"   # Unikat-Speicher (HW-gebunden)
GEDAECHTNIS_TEMPO = "colorverse_geist.tmp"   # Bühne zum atomaren Verwahren
HASH_DURCHLAEUFE = 100000                    # Schluesselableitung

GATE_LEDGER_DATEI = "vereinbarungen.json"    # Zustimmungen des Interactors
GATE_LEDGER_TEMPO = "vereinbarungen.tmp"     # Bühne zum atomaren Verwahren
GATE_LOG_DATEI = "gate_log.json"             # Jeder Austauschversuch wird notiert

SCHATTEN_SCHRITTE = 30                       # Simulations-Horizont vor/nach Umsetzung
SCHATTEN_TOLERANZ = 0.05                     # Maximal akzeptierte Verschlechterung

SNAPSHOT_INTERVALL = 100                     # Erinnerung alle N Schritte
DEBUG_ZELLE = False                          # Zell-Druck (sonst nur Engine-Ebene)


# ------------------------------------------------------------
# 11) KONSOLE - ANSI-Renderer
# ------------------------------------------------------------

ENABLE_KONSOLE = True
KONSOLE_INTERVALL = 10
TERMINAL_BREITE = 60
TERMINAL_HOEHE = 10


# ------------------------------------------------------------
# 12) KLANG - Audio-Ausgabe
# ------------------------------------------------------------

ENABLE_KLANG = True
KLANG_INTERVALL = 50
KLANG_DAUER = 2.0
KLANG_DATEI = "klang.wav"
KLANG_MIN_FREQ = 110.0
KLANG_MAX_FREQ = 440.0


# ------------------------------------------------------------
# 13) HW-SCAN - Individualisierung durch Abweichung
# ------------------------------------------------------------

ENABLE_HWSCAN = True


# ------------------------------------------------------------
# 14) EMACK - Puls-Kopplung zu Urasil_light
# ------------------------------------------------------------

ENABLE_EMACK = True
EMACK_URASIL_PFAD = ["../Urasil_light", "../github__smori-start-seed__Urasil_light"]
EMACK_SYNC_STAERKE = 0.1
EMACK_MUTATION = 0.02
EMACK_KANAL = "emack-puls"                   # Gate-Kanal des Pulses - Austausch nur mit Zustimmung


# ------------------------------------------------------------
# 14a) DIALOG - das Gespraech mit dem Interactor
# ------------------------------------------------------------

DIALOG_INTERVALL = 25
DIALOG_EINGANG_DATEI = "eingang.json"
DIALOG_AUSGANG_DATEI = "ausgang.json"
DIALOG_KANAL_HINAUF = "interactor-hinauf"
DIALOG_KANAL_HERAB = "interactor-herab"
DIALOG_SCHATTEN = True                      # Impuls erst durchs innere Gericht


# ------------------------------------------------------------
# 15) GEBURT - Attestierung der Identitaet
# ------------------------------------------------------------

GEBURTSAKT_DATEI = "geburtsakt.bin"


# ------------------------------------------------------------
# 16) ZUSTIMMUNG - Ablauf in Schritten des Colorverse
# ------------------------------------------------------------

ZUSTIMMUNG_DAUER = 500   # Schritte, danach fragt das Gate erneut
GATE_FRAGE_SEKUNDEN = 30 # Wie lange das Gate auf das Wort des Interactors wartet - Schweigen lehnt ab


# ------------------------------------------------------------
# 17) BOOT - vom Keim zum Boden (Bootstrap-Stufen)
# ------------------------------------------------------------

BOOT_ORDNER = "bootsatz"                    # hier baut der Bootsatz: kernel, initramfs, iso
BOOT_TIMEOUT = 5                            # Sekunden im GRUB-Bildschirm
BODEN_PARTUUID = None                       # z.B. "1234-ABCD" - die Welt lebt dann auf dieser Partition (Bestaendigkeit), sonst im RAM
BODEN_DATEISYSTEM = "ext4"                  # der Boden, in den gepflanzt wird
BODEN_PYTHON_URL = "https://github.com/astral-sh/python-build-standalone/releases/download/20241016/cpython-3.12.7+20241016-x86_64-unknown-linux-gnu-install_only.tar.gz"
BODEN_INITRAMFS_ORDNER = "initramfs_wurzel" # Wurzel des frisch geborenen Systems


# ------------------------------------------------------------
# 18) HUELLE - die Schale des Clusters (Nussbaum)
# ------------------------------------------------------------

HUELLE_STUFEN = 5            # Fertig-Stufen der Huelle
HUELLE_STUFE_SCHRITTE = 40   # Schritte pro Stufe
HUELLE_HARMONIE_MIN = 0.70   # die gegebene Aufgabe: Harmonie halten
HUELLE_DRIFT_MAX = 0.35      # ... und Drift zuegeln
HUELLE_HALBWERTZEIT = 20    # Schritte, in denen die Haelfte zerfaellt (Unruhe, Bindung)
HUELLE_REIFE_GRENZE = 0.875 # 3 Bindungs-Halbwertzeiten - eine Zelle ist reif zum Gehen
HUELLE_TRAUM_SCHRITTE = 20  # Ruhezeit nach dem Bruch - die Zelle traeumt
HUELLE_HISTORIE_TIEFE = 12  # wie viel Vergangenheit eine Zelle mittraegt
HUELLE_SYSTEM_HARMONIE = 0.60  # aufs System eingestellt: eigene Harmonie darueber
HUELLE_USER_HUE_ABSTAND = 45   # auf den User eingestellt: Farb-Abstand zu seiner Wurzel


# ------------------------------------------------------------
# 19) ARCHIV - der Himmel der Schalen (SETI-Bildschirmschoner)
# ------------------------------------------------------------

ARCHIV_DATEI = "huellen_archiv.jsonl"  # eine Datei, ein Himmel (JSONL, append-only)
ARCHIV_KANAL = "huellen-archiv"        # das Gate wacht: kein Ursprung ohne Wort
ARCHIV_KONSENS = 2                     # Stimmen, bis ein Ursprung als funktional bestaetigt gilt
ARCHIV_VERWANDT_HUE = 30               # Farb-Abstand, in dem Schalen Sippe sind

# ------------------------------------------------------------
# 20) ORBITALE - Schicht 12: die 720 werden physisch
#     Eine Zelle spricht ihr eigenes Orbital: die Farbe waehlt den
#     Ort (0.5 Grad je Orbital), das Orbital atmet mit zwei
#     Dreiecken und koppelt an das Zentrum der Welt.
#     720 x 6 Woerter = 4320 - der Wort-Raum aus EML.md, Sektion 10.
# ------------------------------------------------------------

ORBITALE_ANZAHL = 720            # Adressraum: ein Ort je 0.5 Grad Farbe
ORBITAL_GESCHWINDIGKEIT = 0.015  # Bahn-Geschwindigkeit der Traeger
ORBITAL_KOPPLUNG = 0.02          # Gravitation des Weltzentrums
ORBITAL_DECKUNG_TOLERANZ = 15.0  # Grad, in dem die Dreiecke deckungsgleich sind

# ------------------------------------------------------------
# 21) TA UFE - Schicht 13: der Interactor spricht Namen zu
#     Das Nomen einer Schale ist ihr Grundwort (aus der Genesis-
#     Farbe abgeleitet). Der Taufname kommt durch dieses Gate -
#     Namen sind Vertraege, nicht Ableitungen.
# ------------------------------------------------------------

TAUFE_KANAL = "taufe"    # das Gate wacht: kein Name ohne Zustimmung

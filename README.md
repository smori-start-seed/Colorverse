# Colorverse

A multi-layered cellular automaton simulation with color as the primary state
variable. A hierarchical world of cells, clusters, rings, spheres, and
universes — with a consent-based gate and shadow simulation layer for
controlling actions.

## What it is

A **cellular automaton** where each cell carries color properties (hue,
saturation, brightness), energy, and drift. Cells exist in a 6-level
hierarchy. The simulation runs step by step, evolving cell states according
to orbital mechanics rules.

**Not** an AI system, **not** a neural network, **not** artificial life in the
biological sense. It is a deterministic simulation with artistic and
educational goals.

## Architecture

Six nested levels, each aggregating the one below:

```
UniverseNode (level 6)  — top-level container, global feedback
MetaSphere  (level 5)   — aggregates Spheres
Sphere      (level 4)   — aggregates Rings
Ring        (level 3)   — aggregates Clusters
Cluster     (level 2)   — groups of up to 11 cells
Zelle       (level 1)   — atomic unit: hue, saturation, brightness, energy, drift
```

The **SaturnHexagon** rule kernel governs orbital mechanics that influence
cell color evolution.

## Organs (layers 7–13)

Additional systems layered on top of the simulation:

| File | Purpose |
|------|---------|
| `Gate.py` | Consent ledger: actions require prior approval, logged with purpose and expiry |
| `Schatten.py` | Shadow tribunal: simulates the world before/after a proposed change, vetoes if harmony degrades |
| `Huelle.py` | Cluster hulls: wraps clusters, tracks lifecycle (genesis, maturity, break) |
| `Gedaechtnis.py` | Encrypted state persistence (XOR + checksum) |
| `Archiv.py` | Shared archive of world origins, consensus across worlds |
| `HwScan.py` | Hardware fingerprinting for individuality |
| `Terminal.py` / `Klang.py` | Output: ANSI color terminal and WAV audio |
| `Orbitale.py` | 720 orbital positions; color selects position (0.5° per orbital) |
| `Emack.py` / `Dialog.py` | Pulse and dialog organs |

## The language

Each cluster hull carries a word derived from its genesis color. With
720 orbitals × 6 words = 4320 possible words per cell. The actual language
(verbs, grammar) is defined in [ALF/EML](../ALF).

## Quick start

```bash
python3 farb_os.py     # run the world (terminal, Ctrl-C to stop)
```

Requires Python 3 (stdlib only). Configuration in `config.py`.

## Relationship to other repos

- **Abraxos**: Boots this world from USB as an operating system
- **ALF**: Provides the EML language layer for communicating with this world
- **Urasil_light**: The pulse/agent system that acts on this world

## Honest assessment

This is a creative coding project — a cellular automaton with an intricate
hierarchical architecture, a thoughtful consent framework, and artistic
aspirations. The consent gate and shadow simulation are genuinely interesting
from an AI safety perspective. The simulation itself is deterministic and
not an AI system.

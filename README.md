# Dominion-Simulation mit evolutionärer Strategiesuche

Simulationsumgebung für das Kartenspiel Dominion (fester Kartensatz, 2 Spieler) und ein evolutionärer Algorithmus (EA), der eine priorisierte Liste von Kaufregeln gegen die Referenzstrategie *Big Money* (BM) optimiert.

Abschlussbericht: [`docs/Abschlussbericht.md`](docs/Abschlussbericht.md)

## Ergebnisse

| Ziel | Kriterium | Ergebnis |
|---|---|---|
| 1 | Alle Karten durch Unit-Tests abgedeckt, alle Tests grün | 17 von 17 Karten, 32 von 32 Tests bestanden |
| 2 | ≥ 100 Spiele/s | 365,6 Spiele/s (BM vs BM), 326,5 Spiele/s (beste Strategie vs BM) |
| 3 | ≥ 55 % gegen BM in 10.000 Spielen mit Sitzplatzwechsel | 84,1 % (95-%-Konfidenzintervall 83,3–84,8 %) |
| 4 | Beste Strategie als Regelliste dokumentiert | 6 Regeln, Bericht Abschnitt 8 |

Messumgebung: Python 3.15.2, Windows 11, Intel Core i5-12400F, ein Prozess.

## Voraussetzungen

Python ≥ 3.15 (eingebautes `frozendict`, PEP 814).

```bash
python3.15 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Befehle

| Zweck | Befehl | Laufzeit (Referenz) |
|---|---|---|
| Unit-Tests | `python -m pytest` | < 1 s |
| Gesamtlauf: EA, Evaluation, Regelbereinigung, Ablation, Durchsatz → `data/` | `python -u evolver.py \| tee data/evolver_output.txt` | ca. 8 min |
| Demo: ein Spiel mit Konsolenausgabe, danach 1.000 Spiele ohne Ausgabe | `python demo.py` | ca. 4 s |
| Konsolenspiel für zwei menschliche Spieler | `python human_game_demo.py --seed 42` | – |

Optionen von `demo.py`:

| Option | Wirkung |
|---|---|
| `--seed N` | Seed des gezeigten Spiels; die Turnier-Seeds werden daraus abgeleitet. Ohne Angabe zufällig, der Seed steht in der ersten Ausgabezeile. |
| `--games N` | Anzahl Spiele im anschließenden Turnier (Standard 1.000, `0` = aus) |
| `--bm-first` | BM hat im gezeigten Spiel den ersten Zug |
| `--genome found\|simplified` | Genom aus `data/best_genome.json` (Standard `simplified`) |

`demo.py` liest `data/best_genome.json`; die Datei entsteht beim Gesamtlauf.

## Struktur

| Datei | Inhalt |
|---|---|
| `cards.py` | Kartendefinitionen |
| `players.py` | `PlayerState` (Stapel, Hand, Ressourcen), `Player` |
| `game.py` | Spielablauf, Vorrat, Kartenwirkungen, Spielende, Gewinnerermittlung |
| `controllers.py` | Entscheidungsschnittstelle `Controller`; Human, Random, BigMoney, Evolutionary |
| `game_display.py` | Konsolenausgabe (Basisklasse = keine Ausgabe) |
| `genome.py` | `BuyRule`, `Genome` |
| `tournament.py` | Spielserien mit Sitzplatzwechsel, `TournamentResults`, `GameRecord` |
| `evolver.py` | EA (Initialisierung, Mutation, Crossover, Selektion); Gesamtlauf im `__main__`-Block |
| `evaluation.py` | Testseeds, Konfidenzintervall, Evaluation, Ablation, Regelbereinigung, Durchsatzmessung |
| `rawdata.py` | Schreiben und Lesen der Rohdaten in `data/` |
| `demo.py` | Vorführung für die Abnahme |
| `human_game_demo.py` | Konsolenspiel für menschliche Spieler |
| `tests/cards_test.py` | Unit-Tests der Karten |

## Rohdaten (`data/`)

| Datei | Inhalt | Spalten / Schlüssel |
|---|---|---|
| `evolution.csv` | jedes im EA bewertete Genom, 25 Generationen × 20 Genome | `generation`, `rank` (0 = bestes der Generation), `fitness` (VP-Anteil), `rules` (Regeln in Prioritätsreihenfolge, leerzeichengetrennt, je `KARTE:max_coins:max_copies:max_provinces_left`) |
| `best_genome.json` | bestes Genom: `found` (wie gefunden), `simplified` (ohne nie feuernde Regeln) | je Regel `card`, `max_coins`, `max_copies`, `max_provinces_left` |
| `evaluation_games.csv` | jedes der 10.000 Testspiele; A = gefundenes Genom, B = BM | `seed`, `first_player`, `vp_a`, `vp_b`, `turns_a`, `turns_b`, `result` (Sicht A: `win`, `loss`, `tie`, `turn_limit`) |
| `ablation.csv` | bereinigtes Genom ohne je eine Regel auf denselben 10.000 Spielen; erste Zeile = vollständiges Genom | `removed_rule`, `rule`, `win_rate`, `delta_win_rate`, `vp_share`, `wins`, `losses`, `ties`, `turn_limit` |
| `throughput.csv` | Durchsatzmessung | `pairing`, `games`, `games_per_second`, `python`, `platform` |
| `evolver_output.txt` | Konsolenausgabe des Gesamtlaufs | – |

Alle Ergebnisse außer dem Durchsatz sind deterministisch: Zwei Gesamtläufe mit unterschiedlichem `PYTHONHASHSEED` erzeugten byte-identische `evolution.csv`, `best_genome.json`, `evaluation_games.csv` und `ablation.csv` (geprüft mit Python 3.15.0b4).

# Abschlussbericht: Simulationsumgebung und evolutionäre Strategiesuche für Dominion

| | |
|---|---|
| **Autor** | Marcel René Kräling |
| **Matrikelnummer** | 1347076 |
| **Studiengang** | Angewandte Informatik (B.Sc.), Hochschule RheinMain |
| **Modul** | Portfolio-Projekt (5 CP) |
| **Betreuung** | Prof. Dr.-Ing. Biying Fu |
| **Bearbeitungszeitraum** | 26.10.2026 – 07.12.2026 |

## Inhalt

1. [Zusammenfassung](#1-zusammenfassung)
2. [Aufgabenstellung und Abgrenzung](#2-aufgabenstellung-und-abgrenzung)
3. [Spielmodell](#3-spielmodell)
4. [Architektur](#4-architektur)
5. [Ziel 1: Unit-Tests](#5-ziel-1-unit-tests)
6. [Ziel 2: Durchsatz](#6-ziel-2-durchsatz)
7. [Ziel 3: Strategiesuche und Evaluation](#7-ziel-3-strategiesuche-und-evaluation)
8. [Ziel 4: Beste Strategie als Regelliste](#8-ziel-4-beste-strategie-als-regelliste)
9. [Diskussion und Grenzen](#9-diskussion-und-grenzen)
10. [Reproduktion und Vorführung](#10-reproduktion-und-vorführung)
11. [Begriffe](#11-begriffe)

---

## 1 Zusammenfassung

Das Projekt liefert eine getestete, deterministische Simulation des Kartenspiels Dominion in Python 3.15 und einen evolutionären Algorithmus (EA), der eine priorisierte Liste von Kaufregeln gegen die Referenzstrategie Big Money (BM) optimiert. Alle vier Projektziele sind erreicht.

| Ziel | Kriterium | Ergebnis | Nachweis |
|---|---|---|---|
| 1 | Alle Karten durch Unit-Tests abgedeckt, alle Tests erfolgreich | 17 von 17 Karten abgedeckt, 32 von 32 Tests bestanden | `tests/cards_test.py`, Abschnitt 5 |
| 2 | ≥ 100 Spiele/s | 365,6 Spiele/s (BM vs BM), 326,5 Spiele/s (beste Strategie vs BM) | `data/throughput.csv`, Abschnitt 6 |
| 3 | ≥ 55 % Gewinnrate gegen BM in 10.000 Spielen mit Sitzplatzwechsel | 84,1 % (95-%-Konfidenzintervall 83,3–84,8 %) | `data/evaluation_games.csv`, Abschnitt 7 |
| 4 | Beste Strategie als Regelliste dokumentiert | 6 wirksame Regeln, spielgleich zum gefundenen Genom mit 11 Regeln | `data/best_genome.json`, Abschnitt 8 |

Die gefundene Strategie ist Big Money mit drei Ergänzungen: Moat bei genau 2 Münzen, Duchy statt Silver oder Gold bei 5–7 Münzen, sobald höchstens 5 Provinzen übrig sind, und Gardens bei 4 Münzen, sobald höchstens 2 Provinzen übrig sind. Sie gewinnt vor allem, weil reines BM außer Provinzen keine Punktkarten kauft und viele Partien sonst im Punktegleichstand enden würden (Abschnitt 9.1).

---

## 2 Aufgabenstellung und Abgrenzung

**Aufgabe:** Entwicklung einer getesteten, reproduzierbaren Simulationsumgebung in Python für das Kartenspiel Dominion.

**Ziele:**

1. Alle Karten des Kartensatzes sind durch Unit-Tests abgedeckt, alle Tests laufen erfolgreich durch.
2. Die Simulation erreicht einen Durchsatz von mindestens 100 Spielen pro Sekunde.
3. Die beste gefundene Strategie gewinnt in 10.000 Spielen mit Sitzplatzwechsel mindestens 55 % gegen Big Money.
4. Die beste Strategie ist als Regelliste dokumentiert.

**Ergebnisse:** Git-Repository (Code, Tests, Rohdaten), Abschlussbericht, Veranschaulichung bei der Abnahme.

**Abgrenzung:**

- genau ein fester Kartensatz (Abschnitt 3.1);
- keine kartenspezifischen Spielerentscheidungen: Spieler entscheiden nur, welche Aktionskarte sie ausspielen und welche Karte sie kaufen;
- alle Experimente mit 2 Spielern.

---

## 3 Spielmodell

### 3.1 Kartensatz

| Karte | Typ | Kosten | Wirkung | Vorrat (2 Spieler) |
|---|---|---:|---|---:|
| Copper | Geld | 0 | +1 Münze | 46 |
| Silver | Geld | 3 | +2 Münzen | 40 |
| Gold | Geld | 6 | +3 Münzen | 30 |
| Estate | Punkte | 2 | 1 VP | 8 |
| Duchy | Punkte | 5 | 3 VP | 8 |
| Province | Punkte | 8 | 6 VP | 8 |
| Curse | Fluch | 0 | −1 VP | 10 |
| Village | Aktion | 3 | +1 Karte, +2 Aktionen | 10 |
| Smithy | Aktion | 4 | +3 Karten | 10 |
| Market | Aktion | 5 | +1 Karte, +1 Aktion, +1 Kauf, +1 Münze | 10 |
| Laboratory | Aktion | 5 | +2 Karten, +1 Aktion | 10 |
| Festival | Aktion | 5 | +2 Aktionen, +1 Kauf, +2 Münzen | 10 |
| Council Room | Aktion | 5 | +4 Karten, +1 Kauf; jeder Mitspieler zieht 1 Karte | 10 |
| Merchant | Aktion | 3 | +1 Karte, +1 Aktion; das erste Silver des Zuges bringt +1 Münze je ausgespieltem Merchant | 10 |
| Moat | Aktion, Reaktion | 2 | +2 Karten; auf der Hand schützt Moat vor Witch | 10 |
| Witch | Aktion, Angriff | 5 | +2 Karten; jeder Mitspieler ohne Moat auf der Hand nimmt einen Curse | 10 |
| Gardens | Punkte | 4 | 1 VP je volle 10 Karten im eigenen Deck | 10 |

Startdeck je Spieler: 7 Copper, 3 Estate.

### 3.2 Spielablauf

Ein Zug besteht aus drei Phasen:

1. **Aktionsphase:** Solange der Spieler Aktionen hat, wählt sein Controller eine Aktionskarte aus der Hand oder beendet die Phase.
2. **Kaufphase:** Alle Geldkarten der Hand werden automatisch gespielt. Solange der Spieler Käufe hat, wählt der Controller eine bezahlbare Karte aus einem nicht leeren Stapel oder beendet die Phase.
3. **Aufräumphase:** Hand und ausgespielte Karten wandern auf den Ablagestapel, der Spieler zieht 5 neue Karten; Aktionen, Käufe und Münzen werden auf 1, 1 und 0 gesetzt.

Ist der Nachziehstapel leer, wird der Ablagestapel mit dem Zufallszahlengenerator des Spiels gemischt.

- **Spielende** (zwischen zwei Zügen geprüft): Provinzstapel leer oder mindestens 3 Vorratsstapel leer (bei 5–6 Spielern 4).
- **Sieger:** meiste Siegpunkte (VP); bei Gleichstand gewinnt, wer weniger Züge hatte; bei gleicher Zugzahl teilen sich die Spieler den Sieg.
- **Zuglimit:** Nach 200 Spielerzügen bricht das Spiel mit `TurnLimitReached` ab; Turniere werten das als Unentschieden. In den 10.000 Testspielen und allen Ablationsläufen trat es nicht auf.

### 3.3 Abweichungen von den Originalregeln

| Punkt | Simulation | Original |
|---|---|---|
| Gardens-Stapel | 10 Karten | 8 Karten bei Punkte-Königreichkarten im 2-Spieler-Spiel |
| Moat | wird automatisch aufgedeckt | Aufdecken optional; im vorliegenden Kartensatz nie nachteilig |
| Geldkarten | werden immer alle gespielt | Spieler wählt |
| Zuglimit | 200 Spielerzüge | keins |

---

## 4 Architektur

**Modulübersicht.** Pfeile zeigen, welches Modul welches verwendet. `cards.py` wird von fast allen Modulen importiert und ist nicht eingezeichnet. Die beiden Demo-Skripte bauen ihr Spiel selbst aus `Player`, Controller und `ConsoleDisplay` zusammen; das ist nur als Pfeil auf `game.py` eingezeichnet.

```mermaid
flowchart LR
    demo["demo.py"]
    human["human_game_demo.py"]
    evolver["evolver.py<br/>run_evolution, __main__"]
    evaluation["evaluation.py<br/>evaluate, ablation,<br/>remove_unreachable"]
    rawdata["rawdata.py"]
    data[("data/")]
    tournament["tournament.py<br/>tournament,<br/>TournamentResults, GameRecord"]

    subgraph kern["Simulationskern"]
        game["game.py<br/>Game"]
        players["players.py<br/>Player, PlayerState"]
        controllers["controllers.py<br/>Controller, DecisionContext"]
        display["game_display.py<br/>GameDisplay, ConsoleDisplay"]
        genome["genome.py<br/>Genome, BuyRule"]
    end

    evolver -->|"Fitness"| tournament
    evolver -->|"erzeugt, mutiert"| genome
    evolver -.->|"__main__"| evaluation
    evolver -.->|"__main__"| rawdata
    evaluation --> tournament
    evaluation --> genome
    demo -->|"read_genome"| rawdata
    demo --> evaluation
    demo -->|"BUYABLE_CARDS"| evolver
    demo --> tournament
    demo -->|"Einzelspiel"| game
    human -->|"Spiel mit HumanController"| game
    tournament -->|"2 Spiele je Seed"| game
    tournament -->|"erzeugt Player"| players
    tournament -->|"Controller-Factories"| controllers
    tournament --> genome
    rawdata --> tournament
    rawdata --> genome
    rawdata <-->|"CSV, JSON"| data
    game --> players
    game -->|"DecisionContext"| controllers
    game -->|"Ereignisse"| display
    players -->|"Player = PlayerState + Controller"| controllers
    display --> players
    controllers -->|"EvolutionaryController"| genome
```

| Modul | Verantwortung |
|---|---|
| `cards.py` | Karten als unveränderliche Werte (`attrs.frozen`): Typen, Kosten, Münzen, Karten, Käufe, Aktionen, VP |
| `players.py` | `PlayerState`: Hand, Nachzieh-, Ablagestapel, Spielbereich, Ressourcen; Ziehen, Ausspielen, Bezahlen, Aufräumen, VP-Berechnung. `Player`: Name, `PlayerState` und Controller eines Spielers |
| `game.py` | `Game`: Vorrat, Zugablauf, Kartenwirkungen mit Fremdwirkung (Witch, Council Room), Spielende, Gewinnerermittlung |
| `controllers.py` | Schnittstelle `Controller` mit `choose_action` und `choose_buy`; `HumanController`, `RandomController`, `BigMoneyController`, `EvolutionaryController`; `DecisionContext` mit `PublicPlayerView` und `PrivatePlayerView` |
| `game_display.py` | Ereignisausgabe; die Basisklasse `GameDisplay` gibt nichts aus, `ConsoleDisplay` schreibt auf die Konsole; `GameView` ist die Momentaufnahme des Spiels für die Anzeige |
| `genome.py` | `BuyRule` und `Genome` |
| `tournament.py` | Spielserien mit Sitzplatzwechsel, Kennzahlen (`TournamentResults`), optional jedes Einzelspiel (`GameRecord`) |
| `evolver.py` | EA-Operatoren und -Schleife; der `__main__`-Block führt den Gesamtlauf aus |
| `evaluation.py` | Testseeds, Konfidenzintervall, Evaluation, Ablation, Regelbereinigung, Durchsatzmessung |
| `rawdata.py` | CSV- und JSON-Export nach `data/`, Einlesen des besten Genoms |
| `demo.py`, `human_game_demo.py` | Vorführung gegen BM; Konsolenspiel für Menschen |

**Klassenstruktur.** Gefüllte Raute = Komposition, leere Raute = Aggregation, Dreieck = Vererbung, gestrichelter Pfeil = Abhängigkeit.

```mermaid
classDiagram
    direction TB

    class Game {
        run(max_player_turns) tuple~Player~
    }
    class Player {
        name
    }
    class PlayerState {
        hand, draw_pile, discard_pile, play_area
        actions, buys, coins, turn
        deck, victory_points
        draw(amount, rng)
        play(card, rng)
        gain(card)
        pay(cost)
        cleanup(rng)
    }
    class Controller {
        <<abstract>>
        choose_action(context, options) Card | None
        choose_buy(context, options) Card | None
    }
    class HumanController
    class RandomController {
        rng
    }
    class BigMoneyController
    class EvolutionaryController
    class DecisionContext {
        <<frozen>>
        name, supply, turn
    }
    class PublicPlayerView {
        <<frozen>>
        deck, play_area, victory_points
    }
    class PrivatePlayerView {
        <<frozen>>
        name, hand, draw_pile, discard_pile
        actions, buys, coins
    }
    class Genome {
        <<frozen>>
    }
    class BuyRule {
        <<frozen>>
        max_coins, max_copies, max_provinces_left
    }
    class Card {
        <<frozen>>
        name, cost, coins, draw, buys, actions, victory_points
    }
    class CardType {
        <<enumeration>>
        ACTION, TREASURE, VICTORY, CURSE, ATTACK, REACTION
    }
    class GameDisplay {
        card_played(player, card, cards_drawn)
        card_bought(player, card)
        game_started(view)
    }
    class ConsoleDisplay
    class GameView {
        <<frozen>>
        seed, turn, supply
    }

    Game "1" o-- "2..6" Player : players
    Game "1" o-- "1" GameDisplay : display
    Game --> "*" Card : Vorrat
    Game ..> DecisionContext : erzeugt vor jeder Entscheidung
    Game ..> Controller : ruft choose_action / choose_buy
    Game ..> GameView : erzeugt

    Player "1" *-- "1" PlayerState : state
    Player "1" *-- "1" Controller : controller
    PlayerState o-- "*" Card : Hand, Stapel, Spielbereich

    Controller <|-- HumanController
    Controller <|-- RandomController
    Controller <|-- BigMoneyController
    Controller <|-- EvolutionaryController
    Controller ..> DecisionContext : liest
    EvolutionaryController o-- "1" Genome : genome
    Genome *-- "*" BuyRule : rules
    BuyRule --> "1" Card : card

    DecisionContext *-- "2..6" PublicPlayerView : player_views
    DecisionContext *-- "1" PrivatePlayerView : private_view

    GameDisplay <|-- ConsoleDisplay
    GameDisplay ..> GameView : stellt dar
    GameView o-- "2..6" Player : players

    Card --> "1..*" CardType : types
```

**Entscheidungsschnittstelle.** `Game` erzeugt vor jeder Entscheidung einen unveränderlichen `DecisionContext` (`attrs.frozen`, `frozendict`) mit Vorrat, Zugnummer, der öffentlichen Sicht aller Spieler (Deckzusammensetzung, Spielbereich, VP) und der privaten Sicht des Entscheiders (Hand, Nachzieh- und Ablagestapel, Aktionen, Käufe, Münzen). Ein Controller gibt eine Karte oder `None` zurück und kann den Spielzustand nicht verändern. Die private Sicht enthält die Reihenfolge des eigenen Nachziehstapels; keiner der vorhandenen Controller wertet sie aus.

**Controller.**

| Controller | Aktionswahl | Kaufwahl |
|---|---|---|
| `HumanController` | Konsoleneingabe | Konsoleneingabe |
| `RandomController` | zufällig | zufällig |
| `BigMoneyController` | spielt keine Aktionen | ≥ 8 Münzen Province, 6–7 Gold, 3–5 Silver, sonst nichts; ist der Stapel der gewünschten Karte leer, kauft er die nächstbilligere dieser drei (Province → Gold → Silver) |
| `EvolutionaryController` | feste Heuristik (Abschnitt 7.1) | Genom (Abschnitt 7.1) |

**Determinismus.**

- `Game` nutzt einen eigenen `random.Random(seed)` für alle Mischvorgänge.
- `tournament` spielt jeden Seed zweimal mit getauschter Sitzreihenfolge; beide Spiele verwenden denselben Spiel-Seed.
- Der EA zieht alle Zufallsentscheidungen (Startpopulation, Seeds je Generation, Selektion, Crossover, Mutation) aus einem einzigen `random.Random(1)`.
- Die Testseeds stammen aus einem eigenen `random.Random(999)`, getrennt vom Zufallsstrom des EA.
- Die Ergebnisse hängen nicht von `PYTHONHASHSEED` ab (empirisch geprüft, Abschnitt 10).

**Testbarkeit.** `Game` akzeptiert vorkonfigurierte Spieler, Spielerzustände und Vorratsstapel; Tests können einzelne Kartenwirkungen ohne vollständiges Spiel prüfen.

---

## 5 Ziel 1: Unit-Tests

**Testfälle** (`tests/cards_test.py`):

| Test | Fälle | Prüft |
|---|---:|---|
| `test_card_play_changes_own_state` | 26 | Für jede Karte nach `PlayerState.play`: Karte im Spielbereich, Handgröße = +Karten, Aktionen, Münzen, Käufe, VP (außer Gardens, siehe `test_gardens`). Aktions- und Geldkarten dürfen keinen `ValueError` auslösen; bei Punkt- und Fluchkarten wird ein `ValueError` toleriert, aber nicht verlangt. Parametrisiert über alle 17 Karten, 9 davon doppelt. |
| `test_merchant_silver_bonus` | 3 | Das erste Silver bringt +1 Münze je Merchant im Spielbereich, weitere Silver nicht. |
| `test_witch` | 1 | Der Gegner erhält einen Curse; Moat auf seiner Hand verhindert den zweiten. |
| `test_council_room` | 1 | Der Spieler zieht 4 Karten, der Gegner 1. |
| `test_gardens` | 1 | VP = Anzahl Gardens × ⌊Deckgröße / 10⌋, auch über 10 Karten hinaus. |

**Abdeckung je Karte:**

| Karte | parametrisierter Test | spezieller Test |
|---|:---:|---|
| Copper, Gold, Duchy, Province, Village, Smithy, Market, Laboratory, Festival | ✓ | – |
| Silver | ✓ | `test_merchant_silver_bonus` |
| Estate | ✓ | `test_gardens` (Startdeck) |
| Curse | ✓ | `test_witch` |
| Merchant | ✓ | `test_merchant_silver_bonus` |
| Witch | ✓ | `test_witch` |
| Moat | ✓ | `test_witch` (Reaktion) |
| Council Room | ✓ | `test_council_room` |
| Gardens | ✓ | `test_gardens` |

**Ergebnis:** 32 von 32 Tests bestanden (pytest 9.2.0, Python 3.15.2). Statische Typprüfung: pyright 1.1.414 im Modus `strict` (`pyrightconfig.json`), 0 Fehler; pyright ist nicht in `requirements.txt` enthalten und wird separat installiert.

---

## 6 Ziel 2: Durchsatz

**Methode:**

- `measure_games_per_second(seed_count=500)`: BM gegen BM, 500 Seeds × 2 Sitzreihenfolgen = 1.000 Spiele, gemessen mit `time.perf_counter`.
- Zusätzlich die Laufzeit der 10.000 Testspiele (gefundenes Genom gegen BM) im Gesamtlauf.
- Ein Prozess, keine Parallelisierung.

| Paarung | Spiele | Spiele/s |
|---|---:|---:|
| BM vs BM | 1.000 | 365,6 |
| gefundenes Genom vs BM | 10.000 | 326,5 |

Messumgebung: Python 3.15.2, Windows 11 (Build 26300), Intel Core i5-12400F.

Die langsamere Paarung liegt um den Faktor 3,3 über dem Ziel. Der gesamte Lauf aus Abschnitt 10 spielt 141.000 Spiele; ein Gesamtlauf auf demselben Rechner dauerte 7 min 43 s, im Mittel über alle Paarungen 305 Spiele/s.

**Plausibilitätsprüfung:** BM gegen BM ergibt exakt 50,0 %. Beide Strategien sind deterministisch und jeder Seed wird mit getauschten Sitzen gespielt; das zweite Spiel ist das Spiegelbild des ersten.

---

## 7 Ziel 3: Strategiesuche und Evaluation

### 7.1 Strategierepräsentation

Eine Kaufregel `BuyRule(card, max_coins, max_copies, max_provinces_left)` feuert, wenn alle vier Bedingungen gelten:

1. `card` ist kaufbar (Münzen ≥ Kosten, Stapel nicht leer),
2. Münzen < `max_coins`,
3. eigene Kopien von `card` < `max_copies`,
4. Provinzen im Vorrat ≤ `max_provinces_left`.

Ein Genom ist eine geordnete Regelliste. Die erste feuernde Regel bestimmt den Kauf; feuert keine, kauft der Spieler nichts. Bei mehreren Käufen im Zug wird die Liste je Kauf neu ausgewertet.

Die Aktionswahl wird nicht evolviert. Der `EvolutionaryController` spielt die Aktionskarte mit dem größten Schlüssel (nicht-terminal, Anzahl +Aktionen, Angriff, +Karten, +Münzen).

### 7.2 Evolutionärer Algorithmus

| Parameter | Wert |
|---|---|
| Populationsgröße | 20 |
| Generationen | 25 |
| Fitness | mittlerer VP-Anteil gegen BM über 50 Seeds × 2 Sitzreihenfolgen = 100 Spiele |
| Seeds | je Generation 50 neue, für alle Genome einer Generation dieselben |
| Elitismus | die 2 besten Genome unverändert übernehmen |
| Selektion | Turnierselektion, k = 3 |
| Crossover | Ein-Punkt: Präfix von Elternteil A (≥ 1 Regel) + Suffix von Elternteil B, höchstens 12 Regeln |
| Mutation | genau ein Operator je Kind, gleichverteilt aus den zulässigen (siehe unten) |
| Startpopulation | BM-Genom + 19 Zufallsgenome mit 3–8 Regeln |
| Zufallsstartwert | `random.Random(1)` |

**VP-Anteil** eines Spiels mit eigenen Punkten *a* und gegnerischen Punkten *b*:
VP-Anteil = 0,5 + (*a* − *b*) / (2 · (|*a*| + |*b*|)), bei *a* = *b* = 0 gilt 0,5.
Für nicht negative Punkte entspricht das *a* / (*a* + *b*). Anders als die Gewinnrate unterscheidet der VP-Anteil knappe von deutlichen Niederlagen und liefert dem EA damit ein feineres Signal.

**Zufallsregel:** Karte gleichverteilt aus den 16 kaufbaren Karten (alle außer Curse); `max_coins` ∈ [Kosten + 1, 16], `max_copies` ∈ [1, 12], `max_provinces_left` ∈ [0, 8].

**Mutationsoperatoren:**

| Operator | zulässig, wenn |
|---|---|
| eine Schwelle einer zufälligen Regel um ±1 ändern, begrenzt auf [0, 16], [0, 12] bzw. [0, 8] | immer |
| Zufallsregel an zufälliger Position einfügen | < 12 Regeln |
| zwei Regeln tauschen | ≥ 2 Regeln |
| eine Regel löschen | ≥ 2 Regeln |

**Startpopulation mit BM-Genom:** Das BM-Genom besteht aus den Regeln Province, Gold, Silver mit maximalen Schwellen (`max_coins` 16, `max_copies` 12, `max_provinces_left` 8) und spielt bis auf zwei Kantenfälle wie der `BigMoneyController`: Bei ≥ 16 Münzen kauft es nichts, und ab 12 eigenen Kopien kauft es kein weiteres Silver bzw. Gold; BM kauft in beiden Fällen weiter. In den Generationen 0–2 erreicht es auf den Spielen der jeweiligen Generation genau den VP-Anteil 0,5. Aus rein zufälligen Startgenomen fand der EA in früheren Läufen keine gegen BM gewinnende Strategie.

**Ergebnisauswahl:** Das beste Genom der letzten Generation (nach deren Fitness) ist das Ergebnis des Laufs.

### 7.3 Evaluationsprotokoll

- 5.000 Testseeds aus `random.Random(999)`, getrennt vom Zufallsstrom des EA.
- Je Seed zwei Spiele mit getauschter Sitzreihenfolge, also 10.000 Spiele.
- Gewinnrate = (Siege + ½ · Unentschieden) / Spiele; ein erreichtes Zuglimit zählt als Unentschieden.
- 95-%-Konfidenzintervall nach Wald: *p* ± 1,96 · √(*p*(1 − *p*) / *n*).

### 7.4 Verlauf der Evolution

Fitness je Generation (VP-Anteil auf den 100 Spielen der jeweiligen Generation; Quelle `data/evolution.csv`):

| Gen. | bestes | Mittel | | Gen. | bestes | Mittel |
|---:|---:|---:|---|---:|---:|---:|
| 0 | 0,500 | 0,122 | | 13 | 0,538 | 0,479 |
| 1 | 0,500 | 0,181 | | 14 | 0,545 | 0,429 |
| 2 | 0,500 | 0,227 | | 15 | 0,543 | 0,469 |
| 3 | 0,511 | 0,314 | | 16 | 0,546 | 0,354 |
| 4 | 0,515 | 0,386 | | 17 | 0,542 | 0,389 |
| 5 | 0,511 | 0,378 | | 18 | 0,542 | 0,433 |
| 6 | 0,511 | 0,381 | | 19 | 0,549 | 0,417 |
| 7 | 0,518 | 0,454 | | 20 | 0,552 | 0,448 |
| 8 | 0,514 | 0,460 | | 21 | 0,554 | 0,462 |
| 9 | 0,518 | 0,410 | | 22 | 0,548 | 0,461 |
| 10 | 0,532 | 0,490 | | 23 | 0,558 | 0,509 |
| 11 | 0,529 | 0,386 | | 24 | 0,554 | 0,468 |
| 12 | 0,541 | 0,420 | | | | |

Beobachtungen am jeweils besten Genom:

| Generation | Änderung |
|---:|---|
| 0–2 | das BM-Genom ist bestes Genom (0,500) |
| 3 | erste Duchy-Regel (`DUCHY:8:5:4`), hinter der Gold-Regel, greift also nur bei genau 5 Münzen |
| 9 | erste Gardens-Regel (`GARDENS:7:8:2`) |
| 12 | Duchy-Regel steht vor der Gold-Regel und greift damit bei 5–7 Münzen; Fitness steigt von 0,529 auf 0,541 |
| 21 | Moat-Regel (`MOAT:3:8:8`) am Listenende |

Die mittlere Fitness bleibt deutlich unter der besten (Generation 4–24: 0,35–0,51), weil jede Generation 18 neue Kinder erzeugt und viele davon Kernregeln durch Mutation oder Crossover verlieren. Das Ergebnisgenom erreicht in Generation 24 einen VP-Anteil von 0,554 und auf den 10.000 Testspielen 0,552; die leichte Überschätzung folgt aus der Auswahl anhand von nur 100 Spielen.

### 7.5 Ergebnis

Gefundenes Genom gegen BM, 10.000 Testspiele (Quelle `data/evaluation_games.csv`):

| Kennzahl | Wert |
|---|---|
| Siege / Niederlagen / Unentschieden | 8.241 / 1.428 / 331 |
| Zuglimit erreicht | 0 |
| **Gewinnrate (Unentschieden = ½)** | **84,07 %** |
| 95-%-Konfidenzintervall | 83,35–84,78 % |
| Anteil Siege (Unentschieden nicht mitgezählt) | 82,41 % |
| Gewinnrate als Startspieler / als zweiter Spieler | 88,05 % / 80,08 % |
| mittlerer VP-Anteil | 0,552 |
| Ø VP gefundene Strategie / BM | 35,95 / 29,29 |
| Ø Spieldauer | 18,1 Runden (min. 13, max. 28) |

Ziel 3 (≥ 55 %) ist erreicht; die untere Grenze des Konfidenzintervalls liegt 28,3 Prozentpunkte über der Schwelle.

---

## 8 Ziel 4: Beste Strategie als Regelliste

### 8.1 Gefundenes Genom (Rohform)

```
0: buy PROVINCE if coins < 16, copies < 12, provinces left <= 8
1: buy DUCHY if coins < 8, copies < 5, provinces left <= 5
2: buy GARDENS if coins < 7, copies < 8, provinces left <= 2
3: buy GOLD if coins < 16, copies < 12, provinces left <= 8
4: buy GARDENS if coins < 7, copies < 8, provinces left <= 2
5: buy PROVINCE if coins < 16, copies < 12, provinces left <= 8
6: buy SILVER if coins < 15, copies < 12, provinces left <= 8
7: buy GOLD if coins < 16, copies < 12, provinces left <= 8
8: buy GOLD if coins < 16, copies < 12, provinces left <= 8
9: buy GOLD if coins < 16, copies < 12, provinces left <= 8
10: buy MOAT if coins < 3, copies < 8, provinces left <= 8
```

### 8.2 Bereinigung

`evaluation.remove_unreachable` entfernt Regeln, die in `EvolutionaryController.choose_buy` nie feuern können:

- die Karte kostet mindestens `max_coins` (bezahlbar und Münzen < `max_coins` schließen sich aus);
- `max_copies` ist 0;
- eine frühere, beibehaltene Regel für dieselbe Karte hat in allen drei Schwellen mindestens gleich hohe Werte und feuert deshalb in jeder Situation zuerst, in der die spätere feuern würde.

Beim gefundenen Genom entfallen die Regeln 4 (Gardens), 5 (Province) sowie 7, 8 und 9 (Gold); alle fünf sind exakte Kopien früherer Regeln.

**Prüfung:** Das bereinigte Genom erzeugt in allen 10.000 Testspielen dieselben Datensätze wie das gefundene (VP und Zugzahl beider Spieler, Ergebnis); `data/evolver_output.txt` enthält dazu die Zeile `simplified genome plays identical games: True`.

### 8.3 Bereinigte Regelliste

Die Regeln werden von oben nach unten geprüft; die erste passende entscheidet den Kauf.

| # | Karte | Münzen | eigene Kopien vor dem Kauf | Provinzen im Vorrat |
|---:|---|---|---|---|
| 1 | Province | 8–15 | < 12 | beliebig |
| 2 | Duchy | 5–7 | < 5 | ≤ 5 |
| 3 | Gardens | 4–6 | < 8 | ≤ 2 |
| 4 | Gold | 6–15 | < 12 | beliebig |
| 5 | Silver | 3–14 | < 12 | beliebig |
| 6 | Moat | 2 | < 8 | beliebig |
| – | nichts kaufen | sonst | | |

Die Untergrenze der Münzspalte ergibt sich aus den Kartenkosten, die Obergrenze aus `max_coins` − 1.

**Gleichwertige Entscheidungstabelle nach Münzen** (solange die Kopiengrenzen nicht erreicht sind; zum Vergleich BM):

| Münzen | gefundene Strategie | BM |
|---|---|---|
| 0–1 | nichts | nichts |
| 2 | Moat | nichts |
| 3 | Silver | Silver |
| 4 | Gardens, wenn ≤ 2 Provinzen übrig; sonst Silver | Silver |
| 5 | Duchy, wenn ≤ 5 Provinzen übrig; sonst Silver | Silver |
| 6–7 | Duchy, wenn ≤ 5 Provinzen übrig; sonst Gold | Gold |
| 8–15 | Province | Province |
| ≥ 16 | nichts | Province |

Gardens greift bei 5–6 Münzen nur, wenn bereits 5 Duchies im Deck sind, weil die Duchy-Regel vorher prüft. Bei ≥ 16 Münzen feuert keine Regel (Schwelle `coins < 16`); wie oft dieser Fall in den Testspielen auftritt, erfassen die Rohdaten nicht.

### 8.4 Ablation

Jede Regel des bereinigten Genoms wird einzeln entfernt und das Restgenom auf denselben 10.000 Testspielen bewertet (Quelle `data/ablation.csv`):

| entfernte Regel | Gewinnrate | Δ | Siege / Niederl. / Unent. |
|---|---:|---:|---|
| – (vollständig) | 84,07 % | – | 8.241 / 1.428 / 331 |
| 1 Province | 0,00 % | −84,07 Pp | 0 / 10.000 / 0 |
| 2 Duchy | 71,24 % | −12,83 Pp | 6.436 / 2.189 / 1.375 |
| 3 Gardens | 81,48 % | −2,59 Pp | 7.929 / 1.633 / 438 |
| 4 Gold | 47,25 % | −36,82 Pp | 4.421 / 4.972 / 607 |
| 5 Silver | 0,44 % | −83,63 Pp | 41 / 9.954 / 5 |
| 6 Moat | 80,30 % | −3,77 Pp | 7.839 / 1.779 / 382 |

Province, Silver und Gold bilden den BM-Kern. Ohne die Gold-Regel fängt die Silver-Regel (`coins < 15`) auch 6–7 Münzen ab, die Strategie kauft dann Silver statt Gold. Unter den drei Ergänzungen trägt Duchy am meisten bei, danach Moat und Gardens; jede der sechs Regeln verbessert das Ergebnis.

---

## 9 Diskussion und Grenzen

### 9.1 Warum die Strategie gegen BM gewinnt

- BM kauft als Punktkarten nur Provinzen, und die gefundene Strategie verteilt keine Curses. BMs Endstand ist deshalb immer 3 + 6 · (gekaufte Provinzen) VP; in den Testspielen kommen nur die Werte 15, 21, 27, 33, 39 und 45 vor.
- Teilen sich zwei Spieler ohne weitere Punktkarten die 8 Provinzen 4 : 4, steht es 27 : 27 und die Zugzahl entscheidet.
- Die gefundene Strategie kauft im Endspiel Duchies (5–7 Münzen) und Gardens (4 Münzen) statt Geld. *Interpretation:* Geld, das kurz vor Spielende gekauft wird, kommt selten noch zum Einsatz; die Punkte zählen sicher.
- Belege aus den Rohdaten: 23,7 % der Siege fallen mit höchstens 3 VP Vorsprung aus (einschließlich Punktegleichstand mit Sieg über die Zugzahl). In 739 Spielen mit Punktegleichstand entschied die Zugzahl 379-mal für und 29-mal gegen die gefundene Strategie, 331 endeten unentschieden. Ohne Duchy-Regel steigt die Zahl der Unentschieden von 331 auf 1.375 (Abschnitt 8.4).

### 9.2 Fitness und Gewinnrate

Ein VP-Anteil von 0,552 entspricht hier einer Gewinnrate von 84,1 %: Viele Partien werden mit wenigen VP entschieden. Der VP-Anteil ist ein glattes, aber stark gestauchtes Signal; kleine Fitnessunterschiede können große Unterschiede in der Gewinnrate bedeuten. Mit 100 Spielen je Bewertung ist die Fitness verrauscht, was sich in der Überschätzung 0,554 → 0,552 zeigt (Abschnitt 7.4).

### 9.3 Grenzen

- **Ein EA-Lauf:** Ergebnisse stammen aus einem Lauf mit Startwert 1; die Streuung über mehrere Läufe ist nicht untersucht.
- **Ein Gegner:** Die Strategie ist auf einfaches BM optimiert und nutzt dessen Lücke (keine Duchies) aus. Gegen andere Gegner ist sie nicht geprüft.
- **Repräsentation:** Bedingungen nur über eigene Münzen, eigene Kopien und verbleibende Provinzen; keine Sicht auf den Gegner, die Zugnummer oder die übrige Deckzusammensetzung (nur die Kopienzahl der jeweiligen Karte). Die Aktionswahl ist fest vorgegeben.
- **Angriffs- und Engine-Strategien:** 27 der 500 Bewertungen (25 Generationen × 20 Genome) betrafen Genome mit Witch-Regel (Generationen 0–3, 8, 9, 19). Keines davon war bestes Genom seiner Generation, keines erreichte die letzte Generation. Ob das an Repräsentation, Fitness oder Suchbudget liegt, ist offen.
- **Kantenfall:** Bei ≥ 16 Münzen kauft die Strategie nichts (Abschnitt 8.3).
- **Regelabweichungen:** Gardens-Stapel und Zuglimit (Abschnitt 3.3).

### 9.4 Ausblick

- mehrere EA-Läufe mit verschiedenen Startwerten; Auswahl des Endkandidaten auf einem eigenen Validierungsset statt auf der Fitness der letzten Generation;
- Gegnerpool (BM-Varianten, frühere Genome) statt nur BM;
- zusätzliche Bedingungen in den Kaufregeln (Zugnummer, Punktestand des Gegners, Anteil Geldkarten im Deck);
- evolvierte statt fester Aktionswahl.

---

## 10 Reproduktion und Vorführung

**Einrichtung** (Python ≥ 3.15):

```bash
python3.15 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Befehle:**

| Zweck | Befehl | Laufzeit (Referenz) | Erwartete Ausgabe |
|---|---|---|---|
| Unit-Tests | `python -m pytest` | < 1 s | `32 passed` |
| Gesamtlauf | `python -u evolver.py \| tee data/evolver_output.txt` | 7 min 43 s | alle Dateien in `data/`; `win rate vs BM: 0.841 (95 % CI 0.833-0.848)` |
| Vorführung | `python demo.py --seed 7` | wenige Sekunden | ein Spiel mit Konsolenausgabe, danach 1.000 Spiele mit Gewinnrate und Spiele/s |
| Konsolenspiel | `python human_game_demo.py --seed 42` | – | interaktives Spiel zweier menschlicher Spieler |

Der Gesamtlauf führt nacheinander aus: EA (50.000 Spiele), Evaluation des gefundenen Genoms (10.000), Bereinigung und Prüfung der Spielgleichheit (10.000), Ablation (70.000 inklusive Referenzlauf), Durchsatzmessung BM vs BM (1.000), Export nach `data/`.

**Reproduzierbarkeit:** Zwei Gesamtläufe, einer ohne gesetzten `PYTHONHASHSEED` (also mit zufälligem Hash-Seed) und einer mit `PYTHONHASHSEED=12345`, erzeugten byte-identische Dateien `evolution.csv`, `best_genome.json`, `evaluation_games.csv` und `ablation.csv`. Nur `throughput.csv` und die Durchsatzzeile in `evolver_output.txt` unterscheiden sich, weil sie Laufzeiten enthalten.

**Vorführung bei der Abnahme** (Vorschlag):

1. `python -m pytest -v` → alle Karten getestet (Ziel 1).
2. `python demo.py --seed 7` → ein vollständiges Spiel der gefundenen Strategie gegen BM mit allen Zügen; danach 1.000 neue Spiele mit Sitzplatzwechsel inklusive Gewinnrate und Spiele/s (Ziele 2 und 3).
3. Regelliste aus Abschnitt 8.3 und Ablation aus Abschnitt 8.4 (Ziel 4).

---

## 11 Begriffe

| Begriff | Bedeutung |
|---|---|
| Ablation | Entfernen je eines Bestandteils (hier: einer Kaufregel) bei sonst identischen Bedingungen, um seinen Beitrag zu messen |
| BM (Big Money) | Referenzstrategie: kauft nur Geld und Provinzen, spielt keine Aktionen |
| EA | evolutionärer Algorithmus: Population von Lösungen, verbessert durch Selektion, Crossover und Mutation |
| Elitismus | die besten Lösungen einer Generation werden unverändert übernommen |
| Genom | priorisierte Liste von Kaufregeln (`BuyRule`) |
| Konfidenzintervall | Intervall, das bei wiederholter Durchführung in 95 % der Fälle den wahren Wert enthält (hier Normalapproximation nach Wald) |
| Pp | Prozentpunkte |
| Seed | Startwert eines Zufallszahlengenerators; gleicher Seed ergibt gleiche Spielverläufe |
| Sitzplatzwechsel | jeder Seed wird zweimal gespielt, einmal mit jeder Strategie als Startspieler |
| terminal | Aktionskarte ohne +Aktion: verbraucht eine Aktion, ohne neue zu geben |
| VP | Siegpunkte (victory points) |
| VP-Anteil | Anteil der eigenen VP an der Summe beider Spieler (Formel in Abschnitt 7.2) |

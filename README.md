# THE SPACE
### Was er weiß, bevor er sich bewegt

**1.189 Computer auf der ganzen Welt haben unabhängig voneinander, ohne zentrale Steuerung, dasselbe Ergebnis geliefert. Neun Stunden lang. Keine Abweichung.**

## Neu · 4. Dezember 2026

**Zwei Wege, ein Treffpunkt: N = 36.** Aus der Form (ganzzahlige Frequenzen nur bei den Teilern 2, 3, 4, 6) und aus der Zahl (2√2 → 6 → 36) folgt dieselbe 36. Ein Blatt, jeder kann nachrechnen: [`blaetter/Basisblatt.pdf`](blaetter/Basisblatt.pdf)

**Winkel und Frequenz aus einem Knotenhalt w:** cos ϑ = (w − 2)/(w + 3), ω² = 10/(w + 3). Bei w = 1/3 die Säule 3 (120°), bei w = 1 der Winkel 104,4775121859299238787710347991°, bei w = 2 die Säule 2 (90°). Rechnung, Grafiken und Simulation, Deutsch und Englisch: [`blaetter/Knotenhalt.pdf`](blaetter/Knotenhalt.pdf). Vorab eingetragen: `siegel/PREDICTION_BRENNEN.txt`, `siegel/PREDICTION_KNOTENHALT_STUFEN.txt`, `siegel/PREDICTION_KORRIDOR.txt`.

---

## Das Ergebnis

Ein Winkel: 104,4775°. Genau der Winkel, in dem die zwei Wasserstoffatome im Wassermolekül zum Sauerstoffatom stehen. Dieser Winkel kommt hier nicht aus einer Messung am Molekül, sondern allein aus einer Zahl: 36. Er folgt zwingend aus ihr, ohne dass irgendetwas von außen hinzugenommen wird — keine Lichtgeschwindigkeit, keine Gravitationskonstante, keine gemessenen Werte.

## Wie das geht

36 Punkte im Kreis. Jeder Punkt spricht nur mit seinem direkten Nachbarn — keiner gibt den Takt vor, keiner hat die Übersicht. Rechnet man durch, was bei so einer Anordnung zwingend herauskommt, landet man bei genau diesem Winkel. 36 ist dabei keine beliebige Zahl: Es ist die kleinste Anordnung dieser Art, bei der alles vollständig aufgeht, ohne Rest.

## Live nachprüfen

**[md-v-space.zeta1-09.workers.dev](https://md-v-space.zeta1-09.workers.dev)** — Live-Seite, jeder kann den Versuch selbst noch einmal starten.
**[md-v-ring-live.zeta1-09.workers.dev](https://md-v-ring-live.zeta1-09.workers.dev)** — Live-Berechnungsplattform mit wählbaren Läufen.

Keine Black Box: Rohdaten offen, Code offen, jeder prüft selbst nach.

## Was am 27./28. November 2026 lief (Lauf ket3-20261127-18)

| | |
|---|---|
| Rechner weltweit | 1.189, zufällig zugeteilt |
| Systemgröße | 1.413.721 Knoten |
| Laufzeit | 9 Stunden, 38 Minuten, 48 Sekunden |
| Start | öffentliche Zufallsquelle (drand), überprüfbar, für alle 1.189 gleich |
| Abweichung | 0, über die gesamte Laufzeit |
| Spektrum gemessen | 166.549.805.469,6718 |
| Spektrum vorhergesagt | 166.550.588.820 |
| relative Abweichung | 0,0000047 |
| Gegenprobe | vier Rechner (Miami, Singapur, New York, Prag) prüften unabhängig die ganze Kette 36→1225→41616→1413721 nach — gleiches Ergebnis, vier Kontinente |

## Was es bedeutet

Dieselbe Anordnung — Punkte, die nur mit ihrem Nachbarn sprechen, ohne zentralen Takt — lässt sich in echte Rechenzentren einbauen. Dort gibt heute ein zentraler Taktgeber den Rhythmus für die Stromversorgung jeder einzelnen Serverplatine vor. Ersetzt man ihn durch diese nachbarschaftliche Steuerung, sinkt die Belastung an den stärksten Stellen — und genau diese Spitzenbelastung bestimmt heute, wie groß Kühlung und Stromversorgung überhaupt gebaut werden müssen. Gerechnet für ein Rechenzentrum mit 100 Megawatt: rund 4 Megawatt weniger Bedarf, etwa 4,2 Millionen Euro im Jahr, längere Lebensdauer der Bauteile, weniger Elektroschrott.

Angemeldet als Patent beim Deutschen Patent- und Markenamt, Aktenzeichen 10 2026 001 752.1.

---

## Weltlauf auf Cloudflare (9.11.2026)

Ordner `weltlauf/`: Code (`worker.js`, `page.txt`), Vorhersage (`PREDICTION_WELTLAUF.txt`, vorab eingetragen) und `ergebnis/` mit Rohdaten und PDF-Bericht der Seite selbst.
Ergebnis: 47 von 47 Prüfungen bestanden, 6 Läufe, 31 Rechenzentren, 52 600 Anfragen.
Nachprüfen: Rohdaten JSON laden, je Knoten `hist` (Schritt 0 bis Ende) nehmen, jeden Schritt mit der Regel nachrechnen und die Prüfwerte aus `weltlauf/seal.json` vergleichen. Eigener Lauf: `worker.js` und `page.txt` als Cloudflare-Worker mit Durable Object `RingNode` einspielen und die Seite öffnen.

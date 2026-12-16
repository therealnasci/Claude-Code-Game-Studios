# Game Brief: Cotrari: un roguelike di Scopa

<!-- Scritto all'importazione del prototipo Godot 0.13 (16/12/2026), dalle decisioni
prese con l'utente durante i prototipi 0.1–0.13. Documento di design completo:
https://claude.ai/artifact/6gH47cdBxR5f3RhbXeiikt -->

## In your words
"vorrei creare un gioco rouge like per steam basato sul gioco di carte di scopa con meccanioche simili a baratro"

- Nome radicato in Siderno, Locri, Gerace: "Cotrari" (= ragazzi in dialetto).
- Ambientazione: Siderno, Gioiosa Marina e San Giovanni di Gerace (Santuario Maria SS. delle Grazie, viozze, fontanella dell'arco, fontana di Santa Lucia, tre fontane, casa rosa, la curva, municipio, anfiteatro).
- Stile: pixel art da palmare anni 2000 fusa con l'atmosfera del Sud Italia di inizio '900, "old country". Asset tutti originali.
- Tono serio, sacro, drammatico ed epico, non caricaturale, soprattutto per le figure religiose.
- Potenziamenti delle carte in dialetto: Mangia fidjolu, Manu pesanti, Pisciaturi, Amaruju, Disonestu.
- Regole: una mossa per turno per tutti; la Fontana può fondere due carte.

**Pitch:** Un roguelike di carte in cui ogni presa a Scopa è un colpo, e risali le viozze di San Giovanni di Gerace fino al Santuario.

**Genre:** roguelike deckbuilder di carte (Scopa con carte napoletane)

**Controls:** mouse: clic su una carta, poi "Prendi" o "Cala sul tavolo"; rotellina o tasto destro per cambiare presa nell'anteprima.

**Question:** Fare prese a Scopa come colpi (Fiches x Molt) con un mazzo personale da potenziare regge una run intera?

**Hooks:** la Scopa vera come sistema di combattimento; scopa = colpo critico; semi con effetti; paese calabrese reale, sacro e solenne.

## Look and references
- Look: pixel art stile palmare anni 2000, personaggi seri e tozzi (36x60) con contorno scuro, fondali del paese al tramonto e di notte, menu con la Madonna solenne, raggiera e 12 stelle; finestre blu da gioco di ruolo classico. Carte per ora in stile affresco di chiesa del Sud.
- References: solo come ispirazione di genere, nessun nome o contenuto di altri giochi.
- View: 2D · Camera: fissa, schermata a 1280x800.

## First minute
Menu con la Madonna, scegli il personaggio (Cotraru, Gioielliere, Nonna, Massaru, Forestieru), entri nella mappa delle viozze e scegli la prima Sfida. Peschi 3 carte, passi il mouse e vedi presa e danno; fai una presa e il nemico perde vita. Svuoti il tavolo: SCOPA, colpo critico.

## Challenge
Dalla prima sfida il nemico mostra la prossima mossa (attacco, ruba, difesa) e ti toglie vita. Nei piani alti i nemici sono più forti (+15% vita per piano). In cima il boss, il Campanaro del Santuario (250 vita). Se la tua vita arriva a zero la run finisce.

## Core loop
- Sfida: prese = danno, scopa = critico, semi con effetti.
- Vinci: scegli 1 carta su 3 per il mazzo, guadagni soldi.
- Mappa: Bottega, Fontana (cura, potenzia o fondi carte), Eventi nei luoghi del paese.
- Sali di piano fino al boss.

## Goal & fail state
- Vinci battendo il boss al Santuario in cima alla mappa (7 piani).
- Perdi quando la tua vita arriva a zero.

## Features
- [x] Sfida a turni con regole di Scopa, Fiches x Molt e scopa critica
- [x] Mazzo personale da 20 carte e 5 personaggi con mazzi diversi
- [x] 5 potenziamenti in dialetto
- [x] Mappa a 7 piani con Sfida, Evento, Bottega, Fontana e boss
- [x] Menu e personaggi in pixel art
- [ ] Carte in pixel art
- [ ] Animazioni e suoni

## Your systems
- Sfida (combattimento a Scopa) · in the slice
- Personaggi e mazzi iniziali · in the slice
- Potenziamenti delle carte · in the slice
- Mappa delle viozze · in the slice
- Bottega, Fontana ed Eventi · in the slice
- Boss del Santuario · in the slice
- Carte in pixel art · later
- Animazioni · later

## Keep
- Il tono serio e sacro della Madonna e dei personaggi *(you said)*
- La chiesa di notte con quel livello di dettaglio *(you said)*
- I 5 potenziamenti in dialetto e le loro regole *(you said)*

## Avoid
- Niente tono caricaturale o "fantoccio" *(you said)*
- Niente mare in tempesta nel logo *(you said)*
- Nessun asset preso da ROM o da altri giochi

## Out of scope
- Multiplayer
- Versioni console e mobile (per ora)

## Build order
1. Sfida contro un nemico: prese, danno e scopa critica (fatto nel prototipo).
2. Run completa: mappa, ricompense e boss (fatto).
3. Grafica pixel delle carte, animazioni e suoni.
4. Bilanciamento e contenuti per Steam.

---
**Kill condition:** se dopo due giri di bilanciamento le sfide restano noiose o troppo facili.

**Who it's for / what they feel:** chi ama la Scopa e i roguelike di carte; sentirsi a casa, nel paese, in una sfida solenne.

**Games you love / don't:** *(da chiedere)*

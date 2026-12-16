# Art Bible: Cotrari: un roguelike di Scopa

> **Status**: Draft (in revisione nella PR)
> **Owned By**: art-director
> **Last Updated**: 2026-12-16
> **Art Director Sign-Off (AD-ART-BIBLE)**: SKIPPED 2026-12-16 — solo mode

Scritto con `/art-bible` a densità `terse` (`rigor: minimal`). Fonti: `design/game-brief.md`,
le decisioni prese con l'utente nei prototipi 0.1–0.13 e gli asset già in `assets/`.
Ogni regola qui è un vincolo: serve a scartare opzioni, non a elencarle.

## 1. Visual Identity Statement

**Regola in una riga:** *un paese calabrese del primo Novecento visto come un ex voto
in pixel: povero di colori, ricco di luce, sempre serio.*

- **Il sacro è solenne, mai buffo.** Pilastro: tono serio, sacro, drammatico ed epico.
  Test: se una figura religiosa o un luogo di culto può sembrare ironico o "fantoccio",
  si sceglie la versione frontale, immobile, simmetrica, con luce d'oro.
- **Luoghi veri, asset originali.** Pilastro: "risali le viozze di San Giovanni di Gerace
  fino al Santuario". Test: se un dettaglio è inventato o preso dal paese reale, vince
  quello reale (fontana, arco, casa rosa, curva) ridisegnato da zero; mai pixel presi da
  ROM, foto ricalcate o altri giochi.
- **Il pixel da palmare serve la leggibilità delle carte.** Pilastro: "ogni presa a Scopa
  è un colpo". Test: se un fondale o un effetto compete con le carte sul tavolo, si
  abbassa il fondale (meno contrasto, meno dettagli), non la carta.

## 2. Mood & Atmosphere

| Stato | Emozione | Luce | Aggettivi | Energia | Elemento che porta il mood |
|---|---|---|---|---|---|
| Menu | devozione, attesa | notte, blu freddo; unica fonte calda la raggiera d'oro | solenne, silenzioso, sacro | contemplativa | la Madonna con raggiera e 12 stelle |
| Mappa delle viozze | cammino, salita | tramonto caldo in basso, cielo che si raffredda verso il Santuario | raccolto, polveroso, antico | misurata | la viozza che sale e si stringe |
| Sfida | tensione da tavolo | luce calda di lampione/tramonto sul fondale; tavolo verde scuro neutro | teso, concreto, terroso | misurata, picchi sulla scopa | il panno verde e le carte chiare sopra |
| Scopa (colpo critico) | trionfo breve | lampo d'oro, contrasto massimo per un istante | improvviso, epico | frenetica (sotto 1 s) | oro che attraversa il tavolo |
| Fontana / Bottega / Evento | sosta, respiro | luce d'acqua o d'interno, più chiara della Sfida | fresco, quieto, domestico | calma | l'acqua della fontana, la bottega in penombra |
| Boss al Santuario | prova finale | notte piena, campane, oro e rosso cupo | drammatico, sacro, grave | crescente | il campanile e il Campanaro controluce |
| Sconfitta | lutto | desaturato, quasi monocromo bruno | spento, muto | ferma | candela che si spegne / velo nero |
| Vittoria | grazia ricevuta | alba, oro chiaro | luminoso, grato | aperta | il Santuario all'alba |

Regola: due stati vicini non condividono mai la stessa temperatura di luce principale.

## 3. Shape Language

- **Personaggi:** corpi tozzi e verticali (sprite 36x60), spalle quadrate, testa grande;
  silhouette leggibile a 1x. Un tratto distintivo per archetipo, sempre nel profilo:
  coppola (Cotraru), fazzoletto (Nonna), cappello a tesa e bastone (Massaru), maglia a
  righe e berretto (pescatore), valigia o cappotto lungo (Forestieru).
- **Ambiente:** geometria muraria — rettangoli di pietra e intonaco, archi a tutto sesto,
  scale e viozze diagonali. Niente curve morbide "cartoon": il curvo è riservato agli
  archi e alle cupole (cioè al sacro).
- **Sacro = simmetria e raggi.** Figure religiose sempre frontali e simmetriche; raggiere,
  aureole e stelle sono le uniche forme radiali del gioco.
- **UI:** cornici rettangolari con angoli appena smussati, bordo doppio (come finestre da
  gioco di ruolo classico e cornici di ex voto). Le carte hanno la cima ad arco
  (nicchia d'affresco): è la forma "eroe" sul tavolo.
- **Eroe vs sfondo:** carte e personaggi hanno contorno scuro; i fondali no.

## 4. Color System

Palette base (già in `src/script/grafica.gd`):

| Colore | Hex | Ruolo |
|---|---|---|
| Calce | `#EFE3C8` | fondo carte, pergamena, testo su scuro |
| Inchiostro | `#3A2A1E` | contorni, testo su chiaro |
| Lapislazzuli | `#2F4F7F` | finestre UI, manto della Madonna, Spade |
| Terra rossa | `#8E3B2E` | vita, pericolo, Coppe |
| Oro | `#C9A13B` | sacro, soldi, scopa, selezione |
| Oliva scuro | `#3B4A2E` | panno del tavolo |
| Legno | `#4E3322` | cornici, mobili, bordi tappeto |

- **Semantica:** oro = grazia e ricompensa (sacro, soldi, scopa); terra rossa = sangue e
  danno (vita, attacco nemico); blu = cielo e Madonna (finestre di dialogo, scelte);
  verde oliva = tavolo, neutro. Semi: Denari ocra `#8C5E10`, Coppe rosso, Spade blu,
  Bastoni verde `#4F6B2E`.
- **Luoghi:** Siderno e Gioiosa Marina = caldi, sabbia e mare al tramonto; viozze di San
  Giovanni = ocra e pietra; Santuario = blu notte + oro. Si sale = si raffredda e si
  scurisce, fino all'oro del Santuario.
- **UI vs mondo:** l'UI usa solo calce, inchiostro, lapislazzuli, oro, legno; non usa i
  colori del cielo dei fondali.
- **Daltonismo:** Coppe (rosso) e Bastoni (verde) si confondono, e Denari/Coppe con
  deuteranopia → il seme si legge sempre anche dal **simbolo** e dal numero in angolo,
  mai dal solo colore. Barra vita rossa su fondo scuro → sempre con numero "70 / 70".
  Intento nemico (attacca/ruba/difende) → icona + parola, non solo colore.

## 5. Character Design Direction

- **Giocatore:** cinque archetipi di paese (Cotraru, Gioielliere, Nonna, Massaru,
  Forestieru), gente comune, vestiti da lavoro anni '10–'20, colori spenti.
- **Distinguere a colpo d'occhio:** giocatore sempre a sinistra e rivolto a destra;
  nemici a destra rivolti a sinistra. I boss sono più alti (fino a 72 px) e hanno un
  accessorio sacro o del mestiere (corda della campana, chiavi).
- **Posa ed espressione:** stante, peso sui piedi, braccia lungo il corpo o su un
  attrezzo; bocca chiusa, sopracciglia dritte. Niente smorfie, niente proporzioni chibi.
- **Dettaglio:** a 36x60 restano solo silhouette, copricapo, 2–3 masse di colore e la
  barba/capelli. Il resto va nel ritratto 240x360 (scelta personaggio, dialoghi).

## 6. Environment Design Language

- **Architettura:** case in pietra e intonaco a calce, tetti in coppi, balconi in ferro
  battuto, archi, scalinate, fontane in pietra (Santa Lucia 1887, tre fontane 1907,
  fontanella dell'arco), la casa rosa, la curva, il municipio, l'anfiteatro, il Santuario
  Maria SS. delle Grazie con statua, angeli e raggiera.
- **Texture:** pixel art a palette limitata (circa 32–80 colori per fondale), dithering
  solo per cielo e ombre ampie; nessun gradiente liscio, nessun effetto "pittura digitale".
- **Densità:** fondali di Sfida sobri (il tavolo è il centro); luoghi di Evento più
  ricchi; menu e Santuario i più dettagliati (come la chiesa di notte, livello da
  mantenere).
- **Racconto senza testo:** panni stesi, sedie fuori dalla porta, ex voto, lampioni
  accesi, santini sui muri. Niente scritte moderne, auto o insegne contemporanee.

## 7. UI/HUD Visual Direction

**Vista arte**
- HUD a schermo (non diegetico), dentro cornici "finestra blu" o "tappeto verde con
  bordo legno"; carte e tavolo sono l'unica parte quasi diegetica.
- Tipografia: Cinzel (titoli, nomi, menu) — epigrafica, solenne; testo corrente in un
  font senza grazie chiaro. Gerarchia: titolo 32+, nomi 22, corpo 16, minimo 14 px.
- Icone: pixel art piatta con contorno scuro, stessa palette dell'UI.
- Animazioni UI: brevi e pesanti (carta che si alza di 14 px, colpo che scuote 0,2 s);
  la scopa è l'unico momento "grande".

**Vista UX**
- Durante la Sfida le informazioni chiave (vita, prossima mossa nemica, presa e danno
  in anteprima) devono essere le cose più visibili: la cornice ornata non le copre mai.
- Accessibilità: niente informazione affidata al solo colore (vedi sezione 4); testo
  minimo 14 px a 1280x800; nessun lampeggio ripetuto (il lampo della scopa è singolo).
- Conflitto da tenere d'occhio: Cinzel tutto maiuscolo è poco leggibile nei testi
  lunghi → usarlo solo per titoli e parole singole. Nessun conflitto aperto oggi.

## 8. Asset Standards

**Vista arte**
- Formati: PNG per pixel art e ritratti; SVG solo per carte "classiche"; font TTF con
  licenza OFL.
- Nomi: minuscolo, underscore, italiano: `[categoria]/[nome]_[variante].png`
  (es. `sprite/nonna.png`, `fondali/chiesa_notte.png`, `carte/coppe_7.svg`).
- Dimensioni native: sprite 36x60 (boss fino a 48x72), ritratti 240x360, fondali
  320x200 o 256x160, logo pixel 240x190. Si disegna a dimensione nativa e si ingrandisce
  in Godot per multipli interi.
- Generatori in `tools/grafica/`: ogni asset generato si rifà rilanciando lo script.

**Vista tecnica (Godot 4, Compatibility, 1280x800, stretch `canvas_items`)**
- Pixel art importata con filtro **Nearest** e senza mipmap; scala solo per interi
  (2x, 4x) per evitare pixel deformi.
- Nessun budget di memoria texture né di draw call è fissato in `project.yaml`: con
  questi formati il gioco è molto sotto i limiti di un PC.
- Conflitto: i ritratti attuali (240x360, ~9000 colori) e le carte affresco (PNG
  grandi) non sono pixel art a palette limitata. Ideale: rifarli in pixel art. Oggi:
  restano come segnaposto, segnato nel brief ("Carte in pixel art: later").

## 9. Reference Direction

Solo ispirazione di tecnica, nessun nome o contenuto da copiare.

- **Pixel art da palmare anni 2000 (giochi di ruolo classici):** prendere contorni scuri, palette
  di 16–32 colori per sprite, finestre di dialogo blu a bordo doppio. Evitare: personaggi
  chibi e colori saturi da cartone.
- **Ex voto dipinti e santini del Sud Italia:** prendere frontalità, raggiere d'oro,
  composizione simmetrica delle figure sacre. Evitare: kitsch, brillantini, colori fluo.
- **Affreschi delle chiese calabresi:** prendere la calce consumata, l'ocra, la terra
  rossa e il lapislazzuli; la nicchia ad arco delle carte. Evitare: copia di opere
  specifiche.
- **Fotografia del Sud di inizio Novecento (cartoline, foto di emigrazione):**
  prendere abiti, posture ferme, mestieri, luce dura del mezzogiorno. Evitare: seppia
  totale (il gioco resta a colori).
- **Le carte napoletane tradizionali:** prendere semi, figure (Fante, Cavallo, Re) e
  leggibilità dei numeri. Evitare: riprodurre un mazzo commerciale esistente.

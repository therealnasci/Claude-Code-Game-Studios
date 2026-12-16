extends Control
## =====================================================================
##  CLASSICA: un round di Scopa classica contro il computer
##  (la versione 0.2 del prototipo, raggiungibile dal menu).
##  Gestisce un round di Scopa tra te e il computer:
##  distribuisce le carte, aspetta le tue mosse, fa giocare l'avversario,
##  conta i punti e mostra il riepilogo finale.
##
##  Come si gioca nel prototipo:
##   1. Clicca una carta della tua mano.
##   2. Compaiono dei pulsanti: scegli quale presa fare,
##      oppure "Scarta" per calarla sul tavolo senza prendere.
##   3. Ogni presa vale (Fiches) × (Molt). Arriva all'obiettivo!
## =====================================================================

# --- Impostazioni del round (prova a cambiarle!) -----------------------
const OBIETTIVO := 1500          # punti da fare per vincere il round
const SCARTI_PER_ROUND := 3      # quante volte puoi calare senza prendere
const PAUSA_AVVERSARIO := 0.8    # secondi di "riflessione" del computer

# --- Collegamenti ai nodi della scena (il simbolo % cerca per nome) ----
@onready var info: Label = %Info
@onready var mano_avversario_box: HBoxContainer = %ManoAvversario
@onready var tavolo_box: HFlowContainer = %Tavolo
@onready var mano_giocatore_box: HBoxContainer = %ManoGiocatore
@onready var opzioni_box: HFlowContainer = %Opzioni
@onready var registro: RichTextLabel = %Registro
@onready var fine_round: ColorRect = %FineRound
@onready var riepilogo: RichTextLabel = %Riepilogo
@onready var bottone_nuovo: Button = %BottoneNuovo

# --- Stato della partita ------------------------------------------------
var mazzo: Array = []
var tavolo: Array = []
var mano_g: Array = []        # mano del giocatore (tu)
var mano_a: Array = []        # mano dell'avversario
var prese_g: Array = []       # carte che hai preso
var prese_a: Array = []       # carte prese dall'avversario
var scope_g := 0
var scope_a := 0
var punti := 0                # i tuoi punti Fiches × Molt accumulati
var scarti_rimasti := SCARTI_PER_ROUND
var ultimo_a_prendere := ""   # "g" o "a": chi ha fatto l'ultima presa
var tocca_a_te := true
var carta_selezionata: Carta = null
var nodi_tavolo := {}         # carta del tavolo -> il suo disegno sullo schermo


func _ready() -> void:
	bottone_nuovo.pressed.connect(nuovo_round)
	# Diamo al pulsante "Nuovo round" lo stesso stile degli altri pulsanti.
	Grafica.stile_bottone(bottone_nuovo, 22)
	# Pulsante per tornare al menu principale.
	var menu := Grafica.crea_bottone("Torna al menu", 18)
	menu.pressed.connect(func(): get_tree().change_scene_to_file("res://src/scene/titolo.tscn"))
	bottone_nuovo.add_sibling(menu)
	nuovo_round()


# =====================================================================
#  FLUSSO DEL ROUND
# =====================================================================

func nuovo_round() -> void:
	fine_round.visible = false
	registro.clear()
	mazzo = Carta.crea_mazzo()
	tavolo.clear()
	mano_g.clear()
	mano_a.clear()
	prese_g.clear()
	prese_a.clear()
	scope_g = 0
	scope_a = 0
	punti = 0
	scarti_rimasti = SCARTI_PER_ROUND
	ultimo_a_prendere = ""
	carta_selezionata = null

	# 4 carte scoperte sul tavolo, poi 3 a testa.
	for i in 4:
		tavolo.append(mazzo.pop_back())
	distribuisci()
	scrivi("[b]Nuovo round![/b] Obiettivo: [color=#9A6508]%d[/color] punti." % OBIETTIVO)
	tocca_a_te = true
	aggiorna_schermo()


## Dà 3 carte a testa prendendole dal mazzo.
func distribuisci() -> void:
	for i in 3:
		mano_g.append(mazzo.pop_back())
		mano_a.append(mazzo.pop_back())


## Esegue una mossa per chi gioca ("g" = tu, "a" = avversario).
## `presa` vuota significa: la carta viene calata sul tavolo.
func esegui_mossa(chi: String, carta: Carta, presa: Array) -> void:
	var mano: Array = mano_g if chi == "g" else mano_a
	mano.erase(carta)
	var nome_chi := "Tu" if chi == "g" else "Avversario"

	if presa.is_empty():
		tavolo.append(carta)
		scrivi("%s: cala [b]%s[/b]." % [nome_chi, carta.nome()])
	else:
		for c in presa:
			tavolo.erase(c)
		var prese: Array = prese_g if chi == "g" else prese_a
		prese.append_array(presa)
		prese.append(carta)
		ultimo_a_prendere = chi

		# È Scopa se il tavolo resta vuoto, tranne all'ultima giocata del round.
		var ultima_giocata := mazzo.is_empty() and mano_g.is_empty() and mano_a.is_empty()
		var e_scopa := tavolo.is_empty() and not ultima_giocata
		var nomi_presi: Array = []
		for c in presa:
			nomi_presi.append(c.nome())
		scrivi("%s: [b]%s[/b] prende %s." % [nome_chi, carta.nome(), ", ".join(nomi_presi)])

		if chi == "g":
			var p := Regole.punteggio_presa(carta, presa, e_scopa)
			for riga in p["righe"]:
				scrivi("   " + riga)
			scrivi("   = [color=#1F5FA8]%d fiches[/color] × [color=#B8262B]%d molt[/color] = [color=#9A6508][b]%d punti[/b][/color]" % [p["fiches"], p["molt"], p["totale"]])
			punti += p["totale"]
			if e_scopa:
				scope_g += 1
		elif e_scopa:
			scope_a += 1
			scrivi("   [color=#B8262B]L'avversario fa SCOPA![/color]")

	carta_selezionata = null
	controlla_fine_mano()


## Quando entrambe le mani sono vuote: ridistribuisce o chiude il round.
func controlla_fine_mano() -> void:
	if not (mano_g.is_empty() and mano_a.is_empty()):
		passa_turno()
		return
	if not mazzo.is_empty():
		distribuisci()
		scrivi("[i]Nuova distribuzione: %d carte rimaste nel mazzo.[/i]" % mazzo.size())
		passa_turno()
		return
	termina_round()


func passa_turno() -> void:
	tocca_a_te = not tocca_a_te
	aggiorna_schermo()
	if not tocca_a_te:
		turno_avversario()


func turno_avversario() -> void:
	# "await" aspetta qualche istante, così vedi cosa succede.
	await get_tree().create_timer(PAUSA_AVVERSARIO).timeout
	var mossa := Avversario.scegli_mossa(mano_a, tavolo)
	esegui_mossa("a", mossa["carta"], mossa["presa"])


func termina_round() -> void:
	# Le carte rimaste sul tavolo vanno a chi ha preso per ultimo (senza Scopa).
	if not tavolo.is_empty():
		var a_chi: Array = prese_g if ultimo_a_prendere == "g" else prese_a
		a_chi.append_array(tavolo)
		scrivi("Le ultime carte del tavolo vanno a %s." % ("te" if ultimo_a_prendere == "g" else "l'avversario"))
		tavolo.clear()
	aggiorna_schermo()

	# Punti classici della Scopa: ognuno aggiunge Molt al tuo totale.
	var classici := Regole.punti_classici(prese_g, prese_a, scope_g, scope_a)
	var cl_g: Dictionary = classici[0]
	var cl_a: Dictionary = classici[1]
	var tot_cl_g := Regole.totale_classici(cl_g)
	var tot_cl_a := Regole.totale_classici(cl_a)
	var molt_finale := 1 + tot_cl_g * Regole.MOLT_PER_PUNTO_CLASSICO
	var totale := punti * molt_finale
	var vinto := totale >= OBIETTIVO

	var t := "[center][font_size=30][b]%s[/b][/font_size][/center]\n\n" % ("ROUND VINTO!" if vinto else "Round perso...")
	t += "Punti delle prese: [color=#9A6508]%d[/color]\n\n" % punti
	t += "[b]Punti classici[/b]   (tu / avversario)\n"
	for voce in ["Carte", "Denari", "Settebello", "Primiera", "Scope"]:
		t += "  %s: %d / %d\n" % [voce, cl_g[voce], cl_a[voce]]
	t += "  Carte prese: %d / %d   Primiera: %d / %d\n" % [prese_g.size(), prese_a.size(), Regole.primiera(prese_g), Regole.primiera(prese_a)]
	t += "  [b]Totale: %d / %d[/b]\n\n" % [tot_cl_g, tot_cl_a]
	t += "Molt finale: 1 + %d = [color=#B8262B]×%d[/color]\n" % [tot_cl_g, molt_finale]
	t += "[font_size=24]Totale: %d × %d = [color=#9A6508][b]%d[/b][/color]  (obiettivo %d)[/font_size]" % [punti, molt_finale, totale, OBIETTIVO]
	riepilogo.text = t
	fine_round.visible = true


# =====================================================================
#  INTERFACCIA: disegno delle carte e pulsanti
# =====================================================================

func aggiorna_schermo() -> void:
	info.text = "Obiettivo: %d   |   Punti: %d   |   Scarti: %d   |   Mazzo: %d   |   %s" % [
		OBIETTIVO, punti, scarti_rimasti, mazzo.size(),
		"Tocca a te" if tocca_a_te else "Tocca all'avversario..."]

	_svuota(mano_avversario_box)
	for c in mano_a:
		mano_avversario_box.add_child(Grafica.crea_carta_coperta())

	_svuota(tavolo_box)
	nodi_tavolo.clear()
	for c in tavolo:
		var nodo := Grafica.crea_carta(c, false, false)
		nodi_tavolo[c] = nodo
		tavolo_box.add_child(nodo)

	_svuota(mano_giocatore_box)
	for c in mano_g:
		var carta := Grafica.crea_carta(c, c == carta_selezionata, true, tocca_a_te)
		carta.get_child(0).pressed.connect(_on_carta_cliccata.bind(c))
		mano_giocatore_box.add_child(carta)

	aggiorna_opzioni()


## Mostra i pulsanti delle mosse possibili per la carta selezionata.
func aggiorna_opzioni() -> void:
	_svuota(opzioni_box)
	if carta_selezionata == null or not tocca_a_te:
		return
	var prese := Regole.trova_prese(carta_selezionata, tavolo)
	for presa in prese:
		var nomi: Array = []
		for c in presa:
			nomi.append("%d %s" % [c.valore, c.seme])   # nome corto: "8 Spade"
		var b := Grafica.crea_bottone("Prendi " + " + ".join(nomi))
		b.pressed.connect(esegui_mossa.bind("g", carta_selezionata, presa))
		# Passando col mouse sul pulsante, le carte da prendere si illuminano.
		b.mouse_entered.connect(_evidenzia.bind(presa, true))
		b.mouse_exited.connect(_evidenzia.bind(presa, false))
		opzioni_box.add_child(b)

	var b_cala := Grafica.crea_bottone("")
	if prese.is_empty():
		# Nessuna presa possibile: calare è gratis.
		b_cala.text = "Cala sul tavolo"
	else:
		# Potresti prendere ma scegli di non farlo: usa uno scarto.
		b_cala.text = "Scarta (restano %d)" % scarti_rimasti
		b_cala.disabled = scarti_rimasti <= 0
		b_cala.pressed.connect(_scarta.bind(carta_selezionata))
	if prese.is_empty():
		b_cala.pressed.connect(esegui_mossa.bind("g", carta_selezionata, []))
	opzioni_box.add_child(b_cala)


## Cala una carta senza prendere anche se potresti: costa uno scarto.
func _scarta(c: Carta) -> void:
	if scarti_rimasti <= 0:
		return
	scarti_rimasti -= 1
	esegui_mossa("g", c, [])


func _evidenzia(presa: Array, accesa: bool) -> void:
	for c in presa:
		if nodi_tavolo.has(c):
			Grafica.evidenzia_carta(nodi_tavolo[c], accesa)


func _on_carta_cliccata(c: Carta) -> void:
	carta_selezionata = null if carta_selezionata == c else c
	aggiorna_schermo()


func _svuota(nodo: Node) -> void:
	for figlio in nodo.get_children():
		figlio.queue_free()


func scrivi(testo: String) -> void:
	registro.append_text(testo + "\n")

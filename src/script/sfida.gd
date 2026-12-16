extends Control
## =====================================================================
##  SFIDA: il combattimento a Scopa contro un personaggio del paese
##
##  Come funziona:
##   - Sul tavolo ci sono sempre almeno 4 carte (prese da un mazzo
##     comune da 40). All'inizio del tuo turno peschi 3 carte dal TUO mazzo.
##   - Giochi UNA carta per turno (le carte "Mangia fidjolu" ti danno una mossa in più).
##   - Ogni presa fa DANNO all'avversario: Fiches × Molt.
##     Se svuoti il tavolo è SCOPA: colpo critico!
##   - Puoi anche calare una carta senza prendere (i Bastoni danno Parata).
##   - Poi tocca all'avversario: la sua prossima mossa è scritta sopra
##     di lui ("intenzione"), così puoi prepararti.
## =====================================================================

const CARTE_SUL_TAVOLO := 4
const PAUSA := 0.7               # secondi tra le azioni dell'avversario

# --- Nodi dell'interfaccia (creati in _ready) ---------------------------
var nome_nemico: Label
var barra_nemico_box: HBoxContainer
var intenzione_label: Label
var fumetto: Label
var ritratto: TextureRect
var tu_sprite: TextureRect
var fondale_scena: TextureRect
var tavolo_box: HFlowContainer
var mano_box: HBoxContainer
var opzioni_box: HFlowContainer
var stato_label: Label
var barra_vita_box: HBoxContainer
var bottone_fine: Button
var registro: RichTextLabel

# --- Stato della sfida ---------------------------------------------------
var nemico: Dictionary
var vita_nemico := 0
var vita_max_nemico := 0
var difesa_nemico := 0
var indice_intenzione := 0
var pesca: Array = []            # il tuo mazzo da cui peschi
var scarti: Array = []           # le tue carte già usate
var mano: Array = []
var tavolo: Array = []
var mazzo_tavolo: Array = []     # mazzo comune che riempie il tavolo
var parata := 0                  # assorbe i danni del prossimo attacco
var giocate_rimaste := 0
var turno_tuo := false
var finita := false
var carta_selezionata: Carta = null
var nodi_tavolo := {}
var ultimo_calcolo := [0, 0]     # fiches e molt dell'ultimo calcolo
# Anteprima: passando il mouse su una carta della mano si accende la presa
# e si vede il danno. Con la rotellina (o il tasto destro) cambi presa.
var carta_sotto_mouse: Carta = null
var indice_anteprima := 0
var anteprima_label: Label


func _ready() -> void:
	_costruisci_interfaccia()
	nemico = Partita.nemico
	vita_max_nemico = nemico["vita"]
	vita_nemico = vita_max_nemico
	ritratto.texture = Grafica.sprite(nemico["ritratto"])
	tu_sprite.texture = Grafica.sprite(Partita.personaggio.get("id", "cotraru"))
	var boss: bool = nemico.get("boss", false) or nemico["ritratto"] == "campanaro"
	fondale_scena.texture = load("res://assets/fondali/%s.png" % ("chiesa_notte" if boss else "piazzetta"))
	nome_nemico.text = nemico["nome"]
	fumetto.text = "\"%s\"" % nemico["saluto"]

	pesca = Partita.mazzo.duplicate()
	pesca.shuffle()
	mazzo_tavolo = Carta.crea_mazzo()
	scrivi("[b]Sfida contro %s![/b]" % nemico["nome"])
	inizio_turno()


# =====================================================================
#  TURNI
# =====================================================================

func inizio_turno() -> void:
	parata = 0
	riempi_tavolo()
	mano.clear()
	for i in Partita.carte_in_mano:
		pesca_carta()
	giocate_rimaste = Partita.giocate_per_turno
	turno_tuo = true
	carta_selezionata = null
	aggiorna()


## Mette carte dal mazzo comune finché sul tavolo ce ne sono almeno 4.
func riempi_tavolo(quante := -1) -> void:
	var obiettivo := CARTE_SUL_TAVOLO if quante < 0 else tavolo.size() + quante
	while tavolo.size() < obiettivo:
		if mazzo_tavolo.is_empty():
			mazzo_tavolo = Carta.crea_mazzo()
		tavolo.append(mazzo_tavolo.pop_back())


## Pesca una carta dal tuo mazzo; se è finito, rimescola gli scarti.
func pesca_carta() -> void:
	if pesca.is_empty():
		if scarti.is_empty():
			return
		pesca = scarti.duplicate()
		scarti.clear()
		pesca.shuffle()
		scrivi("[i]Rimescoli i tuoi scarti.[/i]")
	mano.append(pesca.pop_back())


## Le tue carte tornano negli scarti; quelle del mazzo comune spariscono.
func _metti_via(c: Carta) -> void:
	if c in Partita.mazzo:
		scarti.append(c)


func gioca(carta: Carta, presa: Array) -> void:
	if not turno_tuo or finita:
		return
	mano.erase(carta)
	giocate_rimaste -= 1
	carta_selezionata = null

	if presa.is_empty():
		# Calata: la carta resta sul tavolo.
		tavolo.append(carta)
		scrivi("Cali [b]%s[/b]." % carta.nome())
		var p := 0
		if carta.seme == "Bastoni":
			p += carta.valore
		if p > 0:
			parata += p
			scrivi("   [color=#1F5FA8]+%d Parata[/color]" % p)
	else:
		for c in presa:
			tavolo.erase(c)
			_metti_via(c)
		_metti_via(carta)
		var e_scopa := tavolo.is_empty()
		var nomi: Array = []
		for c in presa:
			nomi.append(c.nome())
		scrivi("[b]%s[/b] prende %s." % [carta.nome(), ", ".join(nomi)])
		var danno := calcola_danno(carta, presa, e_scopa)
		colpisci_nemico(danno)
		applica_effetti_presa(carta)
		if e_scopa:
			fumetto.text = "\"Mannaggia! Na scopa!\""

	if carta.potenziamento == "Amaruju":
		pesca_carta()
		scrivi("   Amaruju: peschi una carta.")
	if carta.potenziamento == "Mangia fidjolu":
		giocate_rimaste += 1
		scrivi("   [color=#4F6B2E]Mangia fidjolu: hai una mossa in più![/color]")

	if vita_nemico <= 0:
		await vittoria()
		return
	aggiorna()
	if giocate_rimaste <= 0 or mano.is_empty():
		await get_tree().create_timer(0.4).timeout
		fine_turno()


## Fiches × Molt della presa, con i bonus di seme e potenziamenti.
func calcola_danno(carta: Carta, presa: Array, e_scopa: bool, registra := true) -> int:
	var p := Regole.punteggio_presa(carta, presa, e_scopa)
	if registra:
		for riga in p["righe"]:
			scrivi("   " + riga)
	var fiches: int = p["fiches"]
	var molt: int = p["molt"]
	if carta.seme == "Spade":
		fiches += 5
		if registra:
			scrivi("   Spade: +5 fiches")
	var danno := fiches * molt
	if carta.potenziamento == "Manu pesanti":
		danno = int(ceil(danno * 1.25))
		if registra:
			scrivi("   Manu pesanti: +1/4 di danno")
	ultimo_calcolo = [fiches, molt]
	if not registra:
		return danno
	scrivi("   = [color=#1F5FA8]%d fiches[/color] × [color=#B8262B]%d molt[/color] = [color=#9A6508][b]%d danni[/b][/color]%s" % [fiches, molt, danno, "  [b]SCOPA![/b]" if e_scopa else ""])
	return danno


func colpisci_nemico(danno: int) -> void:
	if difesa_nemico > 0:
		var assorbito := mini(difesa_nemico, danno)
		difesa_nemico -= assorbito
		danno -= assorbito
		scrivi("   La Difesa ne assorbe %d." % assorbito)
	vita_nemico = maxi(vita_nemico - danno, 0)


func applica_effetti_presa(carta: Carta) -> void:
	if carta.seme == "Coppe":
		Partita.cura(2)
		scrivi("   Coppe: +2 vita")
	if carta.seme == "Denari":
		Partita.soldi += 3
		scrivi("   Denari: +3 soldi")


## Pisciaturi: la carta va sul tavolo e quella del tavolo in mano. Non usa la mossa.
func scambia(carta: Carta, dal_tavolo: Carta) -> void:
	if not turno_tuo or finita:
		return
	mano.erase(carta)
	tavolo.erase(dal_tavolo)
	tavolo.append(carta)
	mano.append(dal_tavolo)
	carta_selezionata = null
	scrivi("Pisciaturi: scambi [b]%s[/b] con [b]%s[/b] del tavolo." % [carta.nome(), dal_tavolo.nome()])
	aggiorna()


## Disonestu: scarti la carta e togli una carta dal tavolo. Non usa la mossa.
func togli_dal_tavolo(carta: Carta, dal_tavolo: Carta) -> void:
	if not turno_tuo or finita:
		return
	mano.erase(carta)
	_metti_via(carta)
	tavolo.erase(dal_tavolo)
	_metti_via(dal_tavolo)
	carta_selezionata = null
	scrivi("Disonestu: scarti [b]%s[/b] e fai sparire [b]%s[/b] dal tavolo." % [carta.nome(), dal_tavolo.nome()])
	aggiorna()
	if mano.is_empty():
		await get_tree().create_timer(0.4).timeout
		fine_turno()


func fine_turno() -> void:
	if not turno_tuo or finita:
		return
	turno_tuo = false
	for c in mano:
		_metti_via(c)
	mano.clear()
	aggiorna()
	await get_tree().create_timer(PAUSA).timeout
	turno_avversario()


func turno_avversario() -> void:
	difesa_nemico = 0
	var i: Dictionary = nemico["intenzioni"][indice_intenzione]
	indice_intenzione = (indice_intenzione + 1) % nemico["intenzioni"].size()
	fumetto.text = "\"%s\"" % nemico["battute"].pick_random()
	var v: int = i.get("valore", 0)
	match i["tipo"]:
		"attacco":
			scrivi("[color=#B8262B]%s attacca: %d danni.[/color]" % [nemico["nome"], v])
			subisci(v)
		"ruba":
			if not tavolo.is_empty():
				var migliore: Carta = tavolo[0]
				for c in tavolo:
					if c.valore > migliore.valore:
						migliore = c
				tavolo.erase(migliore)
				_metti_via(migliore)
				scrivi("[color=#B8262B]%s si prende %s dal tavolo e attacca: %d danni.[/color]" % [nemico["nome"], migliore.nome(), v])
			subisci(v)
		"difesa":
			difesa_nemico = v
			scrivi("%s si difende: %d Difesa." % [nemico["nome"], v])
		"sporca":
			riempi_tavolo(v)
			scrivi("%s cala %d carte sul tavolo." % [nemico["nome"], v])
		"cura":
			vita_nemico = mini(vita_nemico + v, vita_max_nemico)
			scrivi("%s recupera %d vita." % [nemico["nome"], v])
	aggiorna()
	if Partita.vita <= 0:
		finita = true
		scrivi("[b]Hai perso la sfida...[/b]")
		await get_tree().create_timer(1.5).timeout
		Partita.sfida_persa()
		return
	await get_tree().create_timer(PAUSA).timeout
	inizio_turno()


func subisci(danno: int) -> void:
	var assorbito := mini(parata, danno)
	parata -= assorbito
	if assorbito > 0:
		scrivi("   La tua Parata ne assorbe %d." % assorbito)
	Partita.vita = maxi(Partita.vita - (danno - assorbito), 0)


func vittoria() -> void:
	finita = true
	fumetto.text = "\"%s\"" % nemico["sconfitta"]
	scrivi("[b][color=#4C7A2E]Hai vinto la sfida![/color][/b]")
	aggiorna()
	await get_tree().create_timer(2.0).timeout
	Partita.sfida_vinta()


## Testo della prossima mossa dell'avversario.
func testo_intenzione() -> String:
	var i: Dictionary = nemico["intenzioni"][indice_intenzione]
	match i["tipo"]:
		"attacco": return "Prossima mossa: ATTACCA %d" % i["valore"]
		"ruba": return "Prossima mossa: RUBA una carta e attacca %d" % i["valore"]
		"difesa": return "Prossima mossa: si DIFENDE (%d)" % i["valore"]
		"sporca": return "Prossima mossa: SPORCA il tavolo (+%d carte)" % i["valore"]
		"cura": return "Prossima mossa: si CURA (%d)" % i["valore"]
	return ""


# =====================================================================
#  INTERFACCIA
# =====================================================================

func aggiorna() -> void:
	# Avversario
	_svuota(barra_nemico_box)
	barra_nemico_box.add_child(Grafica.barra_vita(vita_nemico, vita_max_nemico, 300))
	if difesa_nemico > 0:
		barra_nemico_box.add_child(Grafica.titolo("Difesa %d" % difesa_nemico, 18))
	intenzione_label.text = "" if finita else testo_intenzione()

	# Tavolo
	_svuota(tavolo_box)
	nodi_tavolo.clear()
	for c in tavolo:
		var nodo := Grafica.crea_carta(c, false, false)
		nodi_tavolo[c] = nodo
		tavolo_box.add_child(nodo)

	# Mano
	_svuota(mano_box)
	for c in mano:
		var nodo := Grafica.crea_carta(c, c == carta_selezionata, true, turno_tuo and not finita)
		var bottone: Control = nodo.get_child(0)
		bottone.pressed.connect(_on_carta_cliccata.bind(c))
		bottone.mouse_entered.connect(_on_mouse_su_carta.bind(c))
		bottone.mouse_exited.connect(_on_mouse_via_carta.bind(c))
		bottone.gui_input.connect(_on_input_carta.bind(c))
		mano_box.add_child(nodo)

	# Tu
	_svuota(barra_vita_box)
	barra_vita_box.add_child(Grafica.titolo("Tu"))
	barra_vita_box.add_child(Grafica.barra_vita(Partita.vita, Partita.vita_max, 220))
	stato_label.text = "Parata: %d   |   Mosse: %d/%d   |   Mazzo: %d   Scarti: %d   |   Soldi: %d" % [
		parata, giocate_rimaste, Partita.giocate_per_turno, pesca.size(), scarti.size(), Partita.soldi]
	bottone_fine.disabled = not turno_tuo or finita
	aggiorna_opzioni()
	if carta_sotto_mouse != null and not (carta_sotto_mouse in mano):
		carta_sotto_mouse = null
	mostra_anteprima()


func aggiorna_opzioni() -> void:
	_svuota(opzioni_box)
	if carta_selezionata == null or not turno_tuo or finita:
		return
	var elenco := Regole.trova_prese(carta_selezionata, tavolo)
	if carta_selezionata == carta_sotto_mouse and elenco.size() > 1:
		var i := posmod(indice_anteprima, elenco.size())
		elenco.insert(0, elenco.pop_at(i))
	for presa in elenco:
		var nomi: Array = []
		for c in presa:
			nomi.append("%d %s" % [c.valore, c.seme])
		var b := Grafica.crea_bottone("Prendi " + " + ".join(nomi))
		b.pressed.connect(gioca.bind(carta_selezionata, presa))
		b.mouse_entered.connect(_evidenzia.bind(presa, true))
		b.mouse_exited.connect(_evidenzia.bind(presa, false))
		opzioni_box.add_child(b)
	if giocate_rimaste > 0:
		var cala := Grafica.crea_bottone("Cala sul tavolo")
		cala.pressed.connect(gioca.bind(carta_selezionata, []))
		opzioni_box.add_child(cala)
	if carta_selezionata.potenziamento in ["Pisciaturi", "Disonestu"]:
		var scambio := carta_selezionata.potenziamento == "Pisciaturi"
		for c in tavolo:
			var testo := ("Scambia con %d %s" if scambio else "Togli %d %s") % [c.valore, c.seme]
			var b := Grafica.crea_bottone(testo)
			if scambio:
				b.pressed.connect(scambia.bind(carta_selezionata, c))
			else:
				b.pressed.connect(togli_dal_tavolo.bind(carta_selezionata, c))
			b.mouse_entered.connect(_evidenzia.bind([c], true))
			b.mouse_exited.connect(_evidenzia.bind([c], false))
			opzioni_box.add_child(b)


func _evidenzia(presa: Array, accesa: bool) -> void:
	for c in presa:
		if nodi_tavolo.has(c):
			Grafica.evidenzia_carta(nodi_tavolo[c], accesa)


func _on_carta_cliccata(c: Carta) -> void:
	carta_selezionata = null if carta_selezionata == c else c
	aggiorna()


func _svuota(nodo: Node) -> void:
	for figlio in nodo.get_children():
		figlio.queue_free()


func scrivi(testo: String) -> void:
	registro.append_text(testo + "\n")


## Costruisce tutti i pannelli della schermata.
func _costruisci_interfaccia() -> void:
	Grafica.metti_sfondo(self)
	var margini := MarginContainer.new()
	margini.set_anchors_preset(Control.PRESET_FULL_RECT)
	for lato in ["left", "right"]:
		margini.add_theme_constant_override("margin_" + lato, 20)
	for lato in ["top", "bottom"]:
		margini.add_theme_constant_override("margin_" + lato, 14)
	add_child(margini)
	var righe := HBoxContainer.new()
	righe.add_theme_constant_override("separation", 20)
	margini.add_child(righe)

	var tappeto := PanelContainer.new()
	tappeto.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tappeto.add_theme_stylebox_override("panel", Grafica.stile_pannello("tappeto"))
	righe.add_child(tappeto)
	var colonna := VBoxContainer.new()
	colonna.add_theme_constant_override("separation", 6)
	tappeto.add_child(colonna)

	# La SCENA: fondale in pixel art, il tuo personaggio a sinistra,
	# l'avversario a destra, con nome, vita e intenzione.
	var scena := Control.new()
	scena.custom_minimum_size = Vector2(0, 178)
	scena.clip_contents = true
	colonna.add_child(scena)
	fondale_scena = TextureRect.new()
	fondale_scena.set_anchors_preset(Control.PRESET_FULL_RECT)
	fondale_scena.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	fondale_scena.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	fondale_scena.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	scena.add_child(fondale_scena)
	var riga_nemico := HBoxContainer.new()
	riga_nemico.set_anchors_preset(Control.PRESET_FULL_RECT)
	riga_nemico.offset_left = 10
	riga_nemico.offset_right = -10
	riga_nemico.add_theme_constant_override("separation", 12)
	scena.add_child(riga_nemico)
	tu_sprite = _sprite_scena(false)
	riga_nemico.add_child(tu_sprite)
	var scheda := PanelContainer.new()
	scheda.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var stile_scheda := StyleBoxFlat.new()
	stile_scheda.bg_color = Color(0.06, 0.07, 0.14, 0.72)
	stile_scheda.set_corner_radius_all(6)
	stile_scheda.set_content_margin_all(8)
	scheda.add_theme_stylebox_override("panel", stile_scheda)
	riga_nemico.add_child(scheda)
	var info := VBoxContainer.new()
	scheda.add_child(info)
	nome_nemico = Grafica.titolo("", 24)
	info.add_child(nome_nemico)
	barra_nemico_box = HBoxContainer.new()
	barra_nemico_box.add_theme_constant_override("separation", 12)
	info.add_child(barra_nemico_box)
	intenzione_label = Grafica.titolo("", 17)
	intenzione_label.add_theme_color_override("font_color", Color("#FF8A80"))
	info.add_child(intenzione_label)
	var nuvola := PanelContainer.new()
	nuvola.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	nuvola.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	nuvola.add_theme_stylebox_override("panel", Grafica.stile_pannello("pergamena"))
	riga_nemico.add_child(nuvola)
	ritratto = _sprite_scena(true)
	riga_nemico.add_child(ritratto)
	fumetto = Label.new()
	fumetto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	fumetto.add_theme_color_override("font_color", Grafica.INCHIOSTRO)
	fumetto.add_theme_font_size_override("font_size", 16)
	nuvola.add_child(fumetto)

	colonna.add_child(Grafica.titolo("Tavolo", 16))
	tavolo_box = HFlowContainer.new()
	tavolo_box.custom_minimum_size = Vector2(0, 165)
	tavolo_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	colonna.add_child(tavolo_box)

	var riga_mano := HBoxContainer.new()
	riga_mano.add_theme_constant_override("separation", 16)
	colonna.add_child(riga_mano)
	riga_mano.add_child(Grafica.titolo("La tua mano:", 16))
	anteprima_label = Grafica.titolo("", 16)
	anteprima_label.add_theme_color_override("font_color", Color("#FFE08A"))
	anteprima_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	anteprima_label.clip_text = true
	riga_mano.add_child(anteprima_label)
	mano_box = HBoxContainer.new()
	mano_box.custom_minimum_size = Vector2(0, 165)
	colonna.add_child(mano_box)
	opzioni_box = HFlowContainer.new()
	opzioni_box.custom_minimum_size = Vector2(0, 42)
	colonna.add_child(opzioni_box)

	# Riga del giocatore.
	var riga_tu := HBoxContainer.new()
	riga_tu.add_theme_constant_override("separation", 14)
	colonna.add_child(riga_tu)
	barra_vita_box = HBoxContainer.new()
	barra_vita_box.add_theme_constant_override("separation", 10)
	riga_tu.add_child(barra_vita_box)
	stato_label = Grafica.titolo("", 15)
	stato_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	riga_tu.add_child(stato_label)
	bottone_fine = Grafica.crea_bottone("Fine turno", 18)
	bottone_fine.pressed.connect(fine_turno)
	riga_tu.add_child(bottone_fine)

	# Registro a destra.
	var pergamena := PanelContainer.new()
	pergamena.custom_minimum_size = Vector2(340, 0)
	pergamena.add_theme_stylebox_override("panel", Grafica.stile_pannello("pergamena"))
	righe.add_child(pergamena)
	registro = RichTextLabel.new()
	registro.bbcode_enabled = true
	registro.scroll_following = true
	registro.add_theme_color_override("default_color", Grafica.INCHIOSTRO)
	registro.add_theme_font_size_override("normal_font_size", 14)
	registro.add_theme_font_size_override("bold_font_size", 14)
	pergamena.add_child(registro)


## Uno sprite grande nella scena (ingrandito 3 volte senza sfocare).
func _sprite_scena(girato: bool) -> TextureRect:
	var t := TextureRect.new()
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	t.custom_minimum_size = Vector2(102, 170)
	t.size_flags_vertical = Control.SIZE_SHRINK_END
	t.flip_h = girato
	return t


# =====================================================================
#  ANTEPRIMA DELLA PRESA (mouse sopra una carta della mano)
# =====================================================================

func _on_mouse_su_carta(c: Carta) -> void:
	if carta_sotto_mouse != c:
		indice_anteprima = 0
	carta_sotto_mouse = c
	mostra_anteprima()


func _on_mouse_via_carta(c: Carta) -> void:
	if carta_sotto_mouse == c:
		carta_sotto_mouse = null
		mostra_anteprima()


## Rotellina o tasto destro sulla carta: passa alla presa successiva.
func _on_input_carta(evento: InputEvent, c: Carta) -> void:
	if not (evento is InputEventMouseButton) or not evento.pressed:
		return
	var passo := 0
	match evento.button_index:
		MOUSE_BUTTON_WHEEL_DOWN, MOUSE_BUTTON_RIGHT:
			passo = 1
		MOUSE_BUTTON_WHEEL_UP:
			passo = -1
	if passo != 0:
		carta_sotto_mouse = c
		indice_anteprima += passo
		mostra_anteprima()
		get_viewport().set_input_as_handled()


## Accende sul tavolo la presa scelta e scrive il danno che farebbe.
func mostra_anteprima() -> void:
	for nodo in nodi_tavolo.values():
		Grafica.evidenzia_carta(nodo, false)
	if anteprima_label == null:
		return
	var c := carta_sotto_mouse
	if c == null or not turno_tuo or finita:
		anteprima_label.text = "passa il mouse su una carta per vedere presa e danno"
		# se c'è una carta selezionata, lascia accese le sue prese al passaggio sui bottoni
		return
	var prese := Regole.trova_prese(c, tavolo)
	if prese.is_empty():
		var testo := "Nessuna presa: la cali sul tavolo"
		if c.seme == "Bastoni":
			testo += " (+%d Parata)" % c.valore
		anteprima_label.text = testo
		return
	indice_anteprima = posmod(indice_anteprima, prese.size())
	var presa: Array = prese[indice_anteprima]
	_evidenzia(presa, true)
	var e_scopa := presa.size() == tavolo.size()
	var danno := calcola_danno(c, presa, e_scopa, false)
	var testo := "Danno: %d  (%d fiches × %d molt)" % [danno, ultimo_calcolo[0], ultimo_calcolo[1]]
	if e_scopa:
		testo += "  SCOPA!"
	if difesa_nemico > 0:
		testo += "  -%d Difesa" % mini(difesa_nemico, danno)
	if prese.size() > 1:
		testo += "   [presa %d/%d: rotellina o tasto destro]" % [indice_anteprima + 1, prese.size()]
	anteprima_label.text = testo

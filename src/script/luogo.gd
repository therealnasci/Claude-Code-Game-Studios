extends Control
## =====================================================================
##  LUOGO: le schermate "tranquille" tra una sfida e l'altra
##  Mostra una cosa diversa a seconda di Partita.luogo:
##   Ricompensa, Bottega, Fontana, Evento, Vittoria, Sconfitta
## =====================================================================

const PREZZO_RIMUOVI := 50
const PREZZO_RIPOSO := 25
const CURA_RIPOSO := 15
const CURA_FONTANA := 0.3        # la fontana cura il 30% della vita massima

var titolo_label: Label
var testo_label: Label
var carte_box: HBoxContainer
var scelte_box: VBoxContainer
var info_label: Label


func _ready() -> void:
	_costruisci_interfaccia()
	match Partita.luogo:
		"Ricompensa": ricompensa()
		"Bottega": bottega()
		"Fontana": fontana()
		"Evento": evento()
		"Vittoria": fine_partita(true)
		"Sconfitta": fine_partita(false)
	aggiorna_info()


# --- RICOMPENSA dopo una sfida vinta ----------------------------------
func ricompensa() -> void:
	var soldi := randi_range(15, 25)
	Partita.soldi += soldi
	titolo_label.text = "Sfida vinta!"
	testo_label.text = "Guadagni %d soldi. Scegli una carta da aggiungere al tuo mazzo (passaci sopra col mouse per leggere cosa fa)." % soldi
	for i in 3:
		var c := Carta.casuale(0.8)
		var colonna := _carta_con_descrizione(c)
		colonna.get_child(0).get_child(0).pressed.connect(func():
			Partita.mazzo.append(c)
			torna_alla_mappa()
		)
		carte_box.add_child(colonna)
	aggiungi_scelta("Salta (non prendere niente)", torna_alla_mappa)


# --- BOTTEGA: compri carte, togli carte, ti riposi --------------------
func bottega() -> void:
	titolo_label.text = "La Bottega"
	testo_label.text = "\"Trasite, trasite! Carte buone, prezzi onesti.\" Clicca una carta per comprarla."
	for i in 3:
		var c := Carta.casuale(1.0)
		var prezzo := randi_range(35, 60)
		var colonna := _carta_con_descrizione(c)
		var nodo: Control = colonna.get_child(0)
		var cartellino := Grafica.titolo("%d soldi" % prezzo, 18)
		cartellino.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		colonna.add_child(cartellino)
		var bottone: TextureButton = nodo.get_child(0)
		bottone.disabled = Partita.soldi < prezzo
		bottone.pressed.connect(func():
			if Partita.soldi < prezzo:
				return
			Partita.soldi -= prezzo
			Partita.mazzo.append(c)
			colonna.queue_free()
			aggiorna_info()
		)
		carte_box.add_child(colonna)
	var togli := aggiungi_scelta("Togli una carta dal mazzo (%d soldi)" % PREZZO_RIMUOVI, func():
		Grafica.mostra_mazzo(self, "Quale carta vuoi togliere?", Partita.mazzo, func(c):
			Partita.soldi -= PREZZO_RIMUOVI
			Partita.mazzo.erase(c)
			aggiorna_info()
			_disabilita_scelte_care()
		)
	)
	togli.set_meta("prezzo", PREZZO_RIMUOVI)
	var riposa := aggiungi_scelta("Siediti e mangia qualcosa: +%d vita (%d soldi)" % [CURA_RIPOSO, PREZZO_RIPOSO], func():
		Partita.soldi -= PREZZO_RIPOSO
		Partita.cura(CURA_RIPOSO)
		aggiorna_info()
		_disabilita_scelte_care()
	)
	riposa.set_meta("prezzo", PREZZO_RIPOSO)
	aggiungi_scelta("Esci dalla bottega", torna_alla_mappa)
	_disabilita_scelte_care()


## Spegne le scelte che costano più dei soldi che hai.
func _disabilita_scelte_care() -> void:
	for b in scelte_box.get_children():
		if b.has_meta("prezzo"):
			b.disabled = Partita.soldi < b.get_meta("prezzo")


# --- FONTANA: riposo oppure potenziamento -----------------------------
func fontana() -> void:
	var cura := int(Partita.vita_max * CURA_FONTANA)
	titolo_label.text = "La fontana"
	testo_label.text = "L'acqua della vecchia fontana di Santa Lucia scorre da più di cent'anni. Puoi fare una sola cosa."
	aggiungi_scelta("Bevi e riposa: +%d vita" % cura, func():
		Partita.cura(cura)
		torna_alla_mappa()
	)
	var fondi := aggiungi_scelta("Fondi due carte: la nuova vale metà dell'una più metà dell'altra", _fondi_carte)
	fondi.disabled = Partita.mazzo.size() < 2
	aggiungi_scelta("Bagna una carta: riceve un potenziamento a caso", func():
		Grafica.mostra_mazzo(self, "Quale carta vuoi bagnare nella fontana?", Partita.mazzo, func(c):
			var pot: String = Carta.POTENZIAMENTI.keys().pick_random()
			c.potenziamento = pot
			_mostra_esito("La carta %s ora è %s: %s" % [str(c.valore) + " di " + c.seme, pot, Carta.POTENZIAMENTI[pot]])
		)
	)


## Fusione in due passi: scegli la prima carta (dà il seme), poi la seconda.
func _fondi_carte() -> void:
	Grafica.mostra_mazzo(self, "Fusione 1/2: scegli la prima carta (la nuova avrà il suo seme)", Partita.mazzo, func(a):
		var altre: Array = Partita.mazzo.duplicate()
		altre.erase(a)
		Grafica.mostra_mazzo(self, "Fusione 2/2: con quale carta fondi il %s?" % a.nome(), altre, func(b):
			var nuova := Carta.fondi(a, b)
			Partita.mazzo.erase(a)
			Partita.mazzo.erase(b)
			Partita.mazzo.append(nuova)
			_mostra_esito("Le acque della fontana fondono %s e %s.\nNasce: %s (metà di %d più metà di %d)." % [a.nome(), b.nome(), nuova.nome(), a.valore, b.valore])
			carte_box.add_child.call_deferred(_carta_con_descrizione(nuova))
		)
	)


# --- EVENTO: una piccola storia con due scelte ------------------------
func evento() -> void:
	var e: Dictionary = Dati.EVENTI.pick_random()
	titolo_label.text = e["titolo"]
	testo_label.text = e["testo"]
	for scelta in e["scelte"]:
		var soldi_richiesti: int = -scelta["effetti"].get("soldi", 0)
		var b := aggiungi_scelta(scelta["testo"], func(): _applica_evento(scelta["effetti"]))
		b.disabled = soldi_richiesti > Partita.soldi


func _applica_evento(effetti: Dictionary) -> void:
	var esito: Array = []
	if effetti.has("vita_max"):
		Partita.vita_max += effetti["vita_max"]
		esito.append("Vita massima %+d." % effetti["vita_max"])
	if effetti.has("vita"):
		if effetti["vita"] >= 0:
			Partita.cura(effetti["vita"])
		else:
			Partita.vita = maxi(Partita.vita + effetti["vita"], 1)
		esito.append("Vita %+d." % effetti["vita"])
	if effetti.has("soldi"):
		Partita.soldi = maxi(Partita.soldi + effetti["soldi"], 0)
		esito.append("Soldi %+d." % effetti["soldi"])
	if effetti.get("carta", false):
		var c := Carta.casuale(1.0)
		Partita.mazzo.append(c)
		esito.append("Ricevi la carta %s." % c.nome())
	if effetti.get("potenzia", false):
		var c: Carta = Partita.mazzo.pick_random()
		c.potenziamento = Carta.POTENZIAMENTI.keys().pick_random()
		esito.append("La tua carta %s è stata potenziata." % c.nome())
	if esito.is_empty():
		esito.append("Prosegui per la tua strada.")
	_mostra_esito(" ".join(esito))


# --- FINE PARTITA -------------------------------------------------------
func fine_partita(vinta: bool) -> void:
	if vinta:
		titolo_label.text = "Hai vinto!"
		testo_label.text = "Il Campanaro suona le campane a festa: tutto il paese sa che il miglior giocatore di scopa delle viozze sei tu."
	else:
		titolo_label.text = "Partita finita"
		testo_label.text = "Per oggi basta carte, cotrarù. Domani si ricomincia dalle viozze. Sei arrivato al piano %d di %d." % [Partita.piano_attuale + 1, Partita.PIANI + 1]
	aggiungi_scelta("Rigioca con lo stesso personaggio", Partita.nuova_partita.bind(Partita.personaggio))
	aggiungi_scelta("Cambia personaggio", Partita.scegli_personaggio)
	aggiungi_scelta("Torna al menu", func(): Partita.vai("res://src/scene/titolo.tscn"))


# --- Utilità -----------------------------------------------------------
## Una carta con sotto scritto cosa fa (seme e potenziamento).
func _carta_con_descrizione(c: Carta) -> VBoxContainer:
	var colonna := VBoxContainer.new()
	var carta := Grafica.crea_carta(c)
	carta.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	colonna.add_child(carta)
	var testo := Label.new()
	testo.text = Carta.EFFETTI_SEMI[c.seme]
	if c.potenziamento != "":
		testo.text = "%s: %s\n%s" % [c.potenziamento, Carta.POTENZIAMENTI[c.potenziamento], testo.text]
	testo.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	testo.custom_minimum_size = Vector2(170, 0)
	testo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	testo.add_theme_font_size_override("font_size", 13)
	testo.add_theme_color_override("font_color", Grafica.CREMA)
	colonna.add_child(testo)
	return colonna


func _mostra_esito(testo: String) -> void:
	for figlio in scelte_box.get_children():
		figlio.queue_free()
	for figlio in carte_box.get_children():
		figlio.queue_free()
	testo_label.text = testo
	aggiorna_info()
	aggiungi_scelta("Continua", torna_alla_mappa)


func aggiungi_scelta(testo: String, azione: Callable) -> Button:
	var b := Grafica.crea_bottone(testo, 18)
	b.pressed.connect(azione)
	scelte_box.add_child(b)
	return b


func aggiorna_info() -> void:
	info_label.text = "Vita: %d / %d     Soldi: %d     Carte nel mazzo: %d" % [Partita.vita, Partita.vita_max, Partita.soldi, Partita.mazzo.size()]


func torna_alla_mappa() -> void:
	Partita.vai("res://src/scene/mappa.tscn")


func _costruisci_interfaccia() -> void:
	Grafica.metti_sfondo(self)
	var centro := CenterContainer.new()
	centro.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(centro)
	var pannello := PanelContainer.new()
	pannello.custom_minimum_size = Vector2(760, 0)
	var stile := Grafica.stile_pannello("tappeto")
	stile.content_margin_left = 40
	stile.content_margin_right = 40
	stile.content_margin_top = 28
	stile.content_margin_bottom = 28
	pannello.add_theme_stylebox_override("panel", stile)
	centro.add_child(pannello)
	var colonna := VBoxContainer.new()
	colonna.add_theme_constant_override("separation", 14)
	pannello.add_child(colonna)

	info_label = Grafica.titolo("", 16)
	colonna.add_child(info_label)
	titolo_label = Grafica.titolo("", 36)
	colonna.add_child(titolo_label)
	var nuvola := PanelContainer.new()
	nuvola.add_theme_stylebox_override("panel", Grafica.stile_pannello("pergamena"))
	colonna.add_child(nuvola)
	testo_label = Label.new()
	testo_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	testo_label.custom_minimum_size = Vector2(660, 0)
	testo_label.add_theme_color_override("font_color", Grafica.INCHIOSTRO)
	testo_label.add_theme_font_size_override("font_size", 18)
	nuvola.add_child(testo_label)
	carte_box = HBoxContainer.new()
	carte_box.alignment = BoxContainer.ALIGNMENT_CENTER
	carte_box.add_theme_constant_override("separation", 24)
	colonna.add_child(carte_box)
	scelte_box = VBoxContainer.new()
	scelte_box.add_theme_constant_override("separation", 8)
	colonna.add_child(scelte_box)

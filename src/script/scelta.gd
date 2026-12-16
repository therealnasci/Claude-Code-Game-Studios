extends Control
## =====================================================================
##  SCELTA DEL PERSONAGGIO
##  Ogni personaggio ha un mazzo iniziale diverso (vedi PERSONAGGI in
##  src/script/dati.gd: lì puoi cambiare vita, soldi e tipo di mazzo).
## =====================================================================


func _ready() -> void:
	Grafica.metti_sfondo(self)
	var margini := MarginContainer.new()
	margini.set_anchors_preset(Control.PRESET_FULL_RECT)
	for lato in ["left", "right"]:
		margini.add_theme_constant_override("margin_" + lato, 24)
	for lato in ["top", "bottom"]:
		margini.add_theme_constant_override("margin_" + lato, 40)
	add_child(margini)
	var pannello := PanelContainer.new()
	pannello.add_theme_stylebox_override("panel", Grafica.stile_pannello("tappeto"))
	margini.add_child(pannello)
	var colonna := VBoxContainer.new()
	colonna.add_theme_constant_override("separation", 14)
	pannello.add_child(colonna)

	var t := Grafica.titolo("Chi sei, cotrarù?", 34)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	colonna.add_child(t)

	var riga := HBoxContainer.new()
	riga.alignment = BoxContainer.ALIGNMENT_CENTER
	riga.add_theme_constant_override("separation", 14)
	riga.size_flags_vertical = Control.SIZE_EXPAND_FILL
	colonna.add_child(riga)
	for p in Dati.PERSONAGGI:
		riga.add_child(_scheda(p))

	var indietro := Grafica.crea_bottone("Torna al menu")
	indietro.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	indietro.pressed.connect(func(): Partita.vai("res://src/scene/titolo.tscn"))
	colonna.add_child(indietro)


## La scheda di un personaggio: ritratto, nome, descrizione, pulsanti.
func _scheda(p: Dictionary) -> Control:
	var scheda := PanelContainer.new()
	scheda.custom_minimum_size = Vector2(220, 0)
	scheda.add_theme_stylebox_override("panel", Grafica.stile_pannello("pergamena"))
	var colonna := VBoxContainer.new()
	colonna.add_theme_constant_override("separation", 8)
	scheda.add_child(colonna)

	var r := Grafica.ritratto(p["id"], 130)
	r.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	colonna.add_child(r)
	var nome := Label.new()
	nome.text = p["nome"]
	nome.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	nome.add_theme_font_size_override("font_size", 22)
	nome.add_theme_color_override("font_color", Grafica.ROSSO)
	colonna.add_child(nome)
	var descr := Label.new()
	descr.text = p["descrizione"]
	descr.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	descr.custom_minimum_size = Vector2(190, 0)
	descr.size_flags_vertical = Control.SIZE_EXPAND_FILL
	descr.add_theme_font_size_override("font_size", 14)
	descr.add_theme_color_override("font_color", Grafica.INCHIOSTRO)
	colonna.add_child(descr)
	var stat := Label.new()
	stat.text = "Vita %d   Soldi %d\nPesca %d carte, ne gioca %d" % [p["vita"], p["soldi"], p["mano"], p["giocate"]]
	stat.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	stat.add_theme_font_size_override("font_size", 14)
	stat.add_theme_color_override("font_color", Grafica.BLU)
	colonna.add_child(stat)

	var mostra := Grafica.crea_bottone("Vedi il mazzo", 15)
	mostra.pressed.connect(func():
		var titolo := "Il mazzo di %s" % p["nome"]
		if p["mazzo"] == "casuale":
			titolo += " (un esempio: cambia ogni partita)"
		Grafica.mostra_mazzo(self, titolo, Carta.mazzo_per(p["mazzo"]))
	)
	colonna.add_child(mostra)
	var scegli := Grafica.crea_bottone("Gioca con lui" if p["id"] != "nonna" else "Gioca con lei", 17)
	scegli.pressed.connect(Partita.nuova_partita.bind(p))
	colonna.add_child(scegli)
	return scheda

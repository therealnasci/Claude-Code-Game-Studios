extends Control
## =====================================================================
##  MAPPA: le viozze di San Giovanni
##  Mostra i luoghi piano per piano (dal basso verso l'alto).
##  Puoi entrare solo nei luoghi collegati a quello dove sei.
## =====================================================================

const DISTANZA_PIANI := 72       # pixel tra un piano e l'altro
const DISTANZA_COLONNE := 230
const DIMENSIONE_NODO := Vector2(150, 44)

# Come si chiama e che colore ha ogni tipo di luogo.
const ASPETTO := {
	"Sfida": {"testo": "Sfida", "colore": Color("#B8262B")},
	"Evento": {"testo": "Evento ?", "colore": Color("#4C7A2E")},
	"Bottega": {"testo": "Bottega", "colore": Color("#B07A0C")},
	"Fontana": {"testo": "Fontana", "colore": Color("#1F5FA8")},
	"Santuario": {"testo": "SANTUARIO (boss)", "colore": Color("#6A1B9A")},
}

var area: Control                # dove si disegnano luoghi e strade
var posizioni := {}              # Vector2i(piano, colonna) -> centro del luogo


func _ready() -> void:
	Grafica.metti_sfondo(self)

	var margini := MarginContainer.new()
	margini.set_anchors_preset(Control.PRESET_FULL_RECT)
	for lato in ["left", "right", "top", "bottom"]:
		margini.add_theme_constant_override("margin_" + lato, 20)
	add_child(margini)
	var pannello := PanelContainer.new()
	pannello.add_theme_stylebox_override("panel", Grafica.stile_pannello("tappeto"))
	margini.add_child(pannello)
	var colonna := VBoxContainer.new()
	pannello.add_child(colonna)

	# Barra in alto: vita, soldi, mazzo.
	var barra := HBoxContainer.new()
	barra.add_theme_constant_override("separation", 20)
	colonna.add_child(barra)
	barra.add_child(Grafica.titolo("Le viozze di San Giovanni", 26))
	var spazio := Control.new()
	spazio.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	barra.add_child(spazio)
	barra.add_child(Grafica.titolo("Vita"))
	barra.add_child(Grafica.barra_vita(Partita.vita, Partita.vita_max, 180))
	barra.add_child(Grafica.titolo("Soldi: %d" % Partita.soldi))
	var vedi := Grafica.crea_bottone("Il tuo mazzo (%d)" % Partita.mazzo.size())
	vedi.pressed.connect(func(): Grafica.mostra_mazzo(self, "Il tuo mazzo", Partita.mazzo))
	barra.add_child(vedi)

	var aiuto := Grafica.titolo("Scegli dove andare: i luoghi accesi sono quelli raggiungibili. In cima ti aspetta il Santuario.", 16)
	colonna.add_child(aiuto)

	area = Control.new()
	area.size_flags_vertical = Control.SIZE_EXPAND_FILL
	area.draw.connect(_disegna_strade)
	area.resized.connect(_posiziona_luoghi)
	colonna.add_child(area)


## Crea i pulsanti dei luoghi nella posizione giusta.
func _posiziona_luoghi() -> void:
	for figlio in area.get_children():
		figlio.queue_free()
	posizioni.clear()
	var centro_x := area.size.x / 2.0
	var base_y := area.size.y - DIMENSIONE_NODO.y
	for piano in Partita.mappa.size():
		for col in Partita.COLONNE:
			var nodo: Dictionary = Partita.mappa[piano][col]
			if nodo.is_empty():
				continue
			var centro := Vector2(centro_x + (col - 1) * DISTANZA_COLONNE, base_y - piano * DISTANZA_PIANI)
			posizioni[Vector2i(piano, col)] = centro
			area.add_child(_crea_luogo(nodo, piano, col, centro))
	area.queue_redraw()


func _crea_luogo(nodo: Dictionary, piano: int, col: int, centro: Vector2) -> Button:
	var aspetto: Dictionary = ASPETTO[nodo["tipo"]]
	var b := Grafica.crea_bottone(aspetto["testo"], 17)
	b.size = DIMENSIONE_NODO
	b.position = centro - DIMENSIONE_NODO / 2.0
	var puoi_andare := Partita.raggiungibile(piano, col)
	var sei_qui := piano == Partita.piano_attuale and col == Partita.colonna_attuale
	b.disabled = not puoi_andare
	# Bordo del colore del luogo; più spesso se ci puoi andare.
	for stato in ["normal", "hover", "disabled"]:
		var st: StyleBoxFlat = b.get_theme_stylebox(stato).duplicate()
		st.border_color = aspetto["colore"]
		st.set_border_width_all(5 if puoi_andare else 3)
		if stato == "disabled":
			st.bg_color = Color(0.75, 0.72, 0.65) if not nodo["visitato"] else Color(0.55, 0.5, 0.45)
		if sei_qui:
			st.bg_color = Color("#F2C94C")
		b.add_theme_stylebox_override(stato, st)
	b.add_theme_color_override("font_color", aspetto["colore"].darkened(0.3))
	b.add_theme_color_override("font_disabled_color", Color(0.25, 0.2, 0.15, 0.8))
	if puoi_andare:
		b.pressed.connect(Partita.entra.bind(piano, col))
	return b


## Disegna le strade (linee) tra i luoghi collegati.
func _disegna_strade() -> void:
	for chiave in posizioni:
		var piano: int = chiave.x
		var col: int = chiave.y
		var nodo: Dictionary = Partita.mappa[piano][col]
		for verso in nodo["collegamenti"]:
			var arrivo := Vector2i(piano + 1, verso)
			if not posizioni.has(arrivo):
				continue
			var percorsa: bool = nodo["visitato"] and Partita.mappa[piano + 1][verso]["visitato"]
			var colore: Color = Color("#F2C94C") if percorsa else Color(0.96, 0.92, 0.82, 0.45)
			area.draw_line(posizioni[chiave], posizioni[arrivo], colore, 5.0 if percorsa else 3.0, true)

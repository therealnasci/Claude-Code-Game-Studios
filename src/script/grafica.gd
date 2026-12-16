class_name Grafica
extends RefCounted
## =====================================================================
##  GRAFICA
##  Funzioni comuni per disegnare carte, pulsanti e pannelli,
##  usate da tutte le schermate. Così lo stile è uguale ovunque.
## =====================================================================

const LARGHEZZA_CARTA := 100
const ALTEZZA_CARTA := 150
const ALZATA := 14               # di quanto si solleva la carta selezionata

# STILE delle carte: "affresco" (chiesa del Sud) oppure "maiolica" (la 0.2).
const STILE := "affresco"

const PIASTRELLA := preload("res://assets/piastrella.svg")
const MURO := preload("res://assets/muro.png")

# Colori principali (palette "affresco": calce, ocra, terra rossa, lapislazzuli).
const CREMA := Color("#EFE3C8")
const INCHIOSTRO := Color("#3A2A1E")
const BLU := Color("#2F4F7F")
const ROSSO := Color("#8E3B2E")
const ORO := Color("#C9A13B")
const VERDE_TAPPETO := Color("#3B4A2E")   # verde oliva scuro
const LEGNO := Color("#4E3322")

# Colore di ogni seme (numeri sulle carte e testi).
const COLORI_SEMI := {
	"Denari": Color("#8C5E10"),
	"Coppe": Color("#8E3B2E"),
	"Spade": Color("#2F4F7F"),
	"Bastoni": Color("#4F6B2E"),
}


## L'immagine di una carta nello stile scelto.
static func texture_carta(c: Carta) -> Texture2D:
	if STILE == "affresco":
		return load("res://assets/carte_affresco/%s_%d.png" % [c.seme.to_lower(), c.valore])
	return load("res://assets/carte/%s_%d.svg" % [c.seme.to_lower(), c.valore])


static func texture_dorso() -> Texture2D:
	if STILE == "affresco":
		return load("res://assets/carte_affresco/dorso.png")
	return load("res://assets/carte/dorso.svg")


## Disegna una carta: l'immagine (cartella assets/carte) più i numeri negli angoli.
## Restituisce un "contenitore"; il pulsante vero è il suo primo figlio
## (contenitore.get_child(0)), a cui collegare il segnale "pressed".
static func crea_carta(c: Carta, selezionata := false, cliccabile := true, attiva := true) -> Control:
	var contenitore := Control.new()
	contenitore.custom_minimum_size = Vector2(LARGHEZZA_CARTA, ALTEZZA_CARTA + ALZATA)

	var b := TextureButton.new()
	b.texture_normal = texture_carta(c)
	b.ignore_texture_size = true
	b.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
	b.size = Vector2(LARGHEZZA_CARTA, ALTEZZA_CARTA)
	b.tooltip_text = c.descrizione()
	b.position.y = 0 if selezionata else ALZATA
	if selezionata:
		b.modulate = Color(1.0, 1.0, 0.8)
	contenitore.add_child(b)

	# Numero negli angoli, col colore del seme.
	var colore: Color = COLORI_SEMI[c.seme]
	b.add_child(etichetta(str(c.valore), colore, 22, Vector2(9, 4)))
	b.add_child(etichetta(str(c.valore), colore, 22, Vector2(LARGHEZZA_CARTA - 36, ALTEZZA_CARTA - 34)))
	# Sulle figure anche il nome in alto: "Fante", "Cavallo", "Re".
	if c.valore >= 8:
		var nome := etichetta(Carta.NOMI[c.valore].to_upper(), INCHIOSTRO, 12, Vector2(0, 7))
		nome.size.x = LARGHEZZA_CARTA
		nome.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.add_child(nome)
	# Potenziamento: un nastro colorato in basso.
	if c.potenziamento != "":
		var nastro := PanelContainer.new()
		var st := StyleBoxFlat.new()
		st.bg_color = ROSSO
		st.border_color = ORO
		st.set_border_width_all(2)
		st.set_corner_radius_all(4)
		nastro.add_theme_stylebox_override("panel", st)
		nastro.position = Vector2(6, ALTEZZA_CARTA - 58)
		nastro.size = Vector2(LARGHEZZA_CARTA - 12, 20)
		nastro.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var t := etichetta(c.potenziamento, CREMA, 12, Vector2.ZERO)
		t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		t.remove_theme_color_override("font_outline_color")
		t.add_theme_constant_override("outline_size", 0)
		nastro.add_child(t)
		b.add_child(nastro)

	if cliccabile:
		b.disabled = not attiva
		if b.disabled:
			b.modulate = Color(0.75, 0.75, 0.75)
		# Effetto "sollevo la carta" quando ci passi sopra col mouse.
		b.mouse_entered.connect(func():
			if not b.disabled:
				b.position.y = 0
		)
		b.mouse_exited.connect(func():
			b.position.y = 0 if selezionata else ALZATA
		)
	else:
		b.mouse_filter = Control.MOUSE_FILTER_PASS
		b.focus_mode = Control.FOCUS_NONE
	return contenitore


## Accende o spegne una carta (per mostrare quali verranno prese).
static func evidenzia_carta(contenitore: Control, accesa: bool) -> void:
	if not is_instance_valid(contenitore):
		return
	var b: Control = contenitore.get_child(0)
	b.modulate = Color(1.25, 1.25, 0.7) if accesa else Color.WHITE
	b.position.y = 0 if accesa else ALZATA


static func etichetta(testo: String, colore: Color, grandezza: int, posizione := Vector2.ZERO) -> Label:
	var l := Label.new()
	l.text = testo
	l.position = posizione
	l.add_theme_color_override("font_color", colore)
	l.add_theme_color_override("font_outline_color", CREMA)
	l.add_theme_constant_override("outline_size", 4)
	l.add_theme_font_size_override("font_size", grandezza)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


## Una scritta chiara con contorno scuro, leggibile sul tappeto verde.
static func titolo(testo: String, grandezza := 20) -> Label:
	var l := Label.new()
	l.text = testo
	l.add_theme_color_override("font_color", Color(0.98, 0.86, 0.45))
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", 6)
	l.add_theme_font_size_override("font_size", grandezza)
	return l


## Il dorso di una carta coperta.
static func crea_carta_coperta(larghezza := 58) -> TextureRect:
	var t := TextureRect.new()
	t.texture = texture_dorso()
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(larghezza, larghezza * 1.5)
	return t


## Un pulsante in stile "maiolica": crema con bordo blu.
static func crea_bottone(testo: String, grandezza := 17) -> Button:
	var b := Button.new()
	b.text = testo
	stile_bottone(b, grandezza)
	return b


static func stile_bottone(b: Button, grandezza := 17) -> void:
	b.add_theme_font_size_override("font_size", grandezza)
	for stato in ["normal", "hover", "pressed", "disabled", "focus"]:
		var st := StyleBoxFlat.new()
		st.bg_color = CREMA if stato != "hover" else Color("#E2C873")
		if stato == "disabled":
			st.bg_color = Color(0.6, 0.6, 0.55)
		if stato == "focus":
			st.draw_center = false
		st.border_color = ROSSO
		st.set_border_width_all(3)
		st.set_corner_radius_all(8)
		st.content_margin_left = 14
		st.content_margin_right = 14
		st.content_margin_top = 6
		st.content_margin_bottom = 6
		b.add_theme_stylebox_override(stato, st)
	for colore in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_disabled_color"]:
		b.add_theme_color_override(colore, INCHIOSTRO)


## Stile di un pannello: "tappeto" (verde con bordo di legno) o "pergamena".
static func stile_pannello(tipo := "tappeto") -> StyleBoxFlat:
	var st := StyleBoxFlat.new()
	if tipo == "tappeto":
		st.bg_color = VERDE_TAPPETO
		st.border_color = LEGNO
		st.set_border_width_all(12)
		st.set_corner_radius_all(22)
	else:
		st.bg_color = CREMA
		st.border_color = BLU if tipo == "pergamena" else ORO
		st.set_border_width_all(4 if tipo == "pergamena" else 6)
		st.set_corner_radius_all(14)
	st.content_margin_left = 20
	st.content_margin_right = 20
	st.content_margin_top = 14
	st.content_margin_bottom = 14
	st.shadow_color = Color(0, 0, 0, 0.45)
	st.shadow_size = 10
	return st


## Aggiunge a `radice` lo sfondo (va chiamato per primo):
## il muro affrescato, oppure le piastrelle in stile maiolica.
static func metti_sfondo(radice: Control, fondale := "piazzetta") -> void:
	var sfondo := TextureRect.new()
	if fondale != "":
		# Fondali in pixel art (cartella assets/fondali), ingranditi senza sfocare.
		sfondo.texture = load("res://assets/fondali/%s.png" % fondale)
		sfondo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		sfondo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		sfondo.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	elif STILE == "affresco":
		sfondo.texture = MURO
		sfondo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		sfondo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	else:
		sfondo.texture = PIASTRELLA
		sfondo.stretch_mode = TextureRect.STRETCH_TILE
		sfondo.modulate = Color(0.85, 0.85, 0.85)
	sfondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	radice.add_child(sfondo)


## Il ritratto di un personaggio (cartella assets/ritratti).
static func ritratto(id: String, larghezza := 76) -> TextureRect:
	var t := TextureRect.new()
	t.texture = sprite(id)
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(larghezza, larghezza * 1.5)
	return t


## Lo sprite in pixel art di un personaggio (cartella assets/sprite);
## se manca, usa il vecchio ritratto ad affresco.
static func sprite(id: String) -> Texture2D:
	var percorso := "res://assets/sprite/%s.png" % id
	if ResourceLoader.exists(percorso):
		return load(percorso)
	return load("res://assets/ritratti/%s.png" % id)


## Una barra della vita (rossa) con il testo "vita / massimo".
static func barra_vita(vita: int, massimo: int, larghezza := 260) -> ProgressBar:
	var p := ProgressBar.new()
	p.custom_minimum_size = Vector2(larghezza, 26)
	p.max_value = massimo
	p.value = vita
	p.show_percentage = false
	var fondo := StyleBoxFlat.new()
	fondo.bg_color = Color(0.2, 0.05, 0.05)
	fondo.set_corner_radius_all(6)
	fondo.border_color = INCHIOSTRO
	fondo.set_border_width_all(2)
	var pieno := StyleBoxFlat.new()
	pieno.bg_color = ROSSO
	pieno.set_corner_radius_all(6)
	p.add_theme_stylebox_override("background", fondo)
	p.add_theme_stylebox_override("fill", pieno)
	var t := etichetta("%d / %d" % [vita, massimo], Color.WHITE, 15)
	t.add_theme_color_override("font_outline_color", Color.BLACK)
	t.set_anchors_preset(Control.PRESET_FULL_RECT)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	p.add_child(t)
	return p


## Mostra sopra a tutto un riquadro con le carte di `carte`.
## Se `al_click` è valido, cliccando una carta si chiama al_click(carta)
## e il riquadro si chiude. Altrimenti c'è solo il pulsante "Chiudi".
static func mostra_mazzo(radice: Control, titolo_testo: String, carte: Array, al_click := Callable()) -> Control:
	var velo := ColorRect.new()
	velo.color = Color(0, 0, 0, 0.75)
	velo.set_anchors_preset(Control.PRESET_FULL_RECT)
	radice.add_child(velo)

	var margini := MarginContainer.new()
	margini.set_anchors_preset(Control.PRESET_FULL_RECT)
	for lato in ["left", "right", "top", "bottom"]:
		margini.add_theme_constant_override("margin_" + lato, 50)
	velo.add_child(margini)

	var pannello := PanelContainer.new()
	pannello.add_theme_stylebox_override("panel", stile_pannello("tappeto"))
	margini.add_child(pannello)
	var colonna := VBoxContainer.new()
	colonna.add_theme_constant_override("separation", 10)
	pannello.add_child(colonna)
	colonna.add_child(titolo(titolo_testo, 24))

	var scorri := ScrollContainer.new()
	scorri.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scorri.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	colonna.add_child(scorri)
	var griglia := HFlowContainer.new()
	griglia.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scorri.add_child(griglia)

	# Carte ordinate per seme e valore, così si trovano subito.
	var ordinate := carte.duplicate()
	ordinate.sort_custom(func(a, b): return [a.seme, a.valore] < [b.seme, b.valore])
	for c in ordinate:
		var nodo := crea_carta(c, false, al_click.is_valid())
		if al_click.is_valid():
			nodo.get_child(0).pressed.connect(func():
				velo.queue_free()
				al_click.call(c)
			)
		griglia.add_child(nodo)

	var chiudi := crea_bottone("Annulla" if al_click.is_valid() else "Chiudi")
	chiudi.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	chiudi.pressed.connect(velo.queue_free)
	colonna.add_child(chiudi)
	return velo

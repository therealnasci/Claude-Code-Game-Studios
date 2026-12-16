extends Control
## =====================================================================
##  TITOLO: il menu principale (pixel art)
##  Sfondo: la chiesa di notte (assets/fondali/chiesa_notte.png), scurita
##  Logo: assets/logo_pixel.png (si rigenera con tools/grafica/gen_logo_pixel.py)
##  Menu: una finestra blu da gioco di ruolo classico, con la manina.
## =====================================================================

var FONT_MENU: Font = load("res://assets/font/Cinzel-SemiBold.ttf")
const BIANCO := Color("#F4F0FF")
const ORO := Color("#FFE078")
var voci: Array = []


func _ready() -> void:
	var sfondo := TextureRect.new()
	sfondo.texture = load("res://assets/fondali/chiesa_notte.png")
	sfondo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sfondo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	sfondo.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	sfondo.modulate = Color(0.45, 0.45, 0.55)
	sfondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(sfondo)

	# Logo con la Madonna: in alto al centro, ingrandito 4 volte senza sfocare.
	var logo := TextureRect.new()
	logo.texture = load("res://assets/logo_pixel.png")
	logo.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	logo.size = Vector2(960, 760)
	logo.position = Vector2(160, -10)
	add_child(logo)

	# Finestra blu del menu, in basso al centro (copre le nuvole ai piedi).
	var basso := CenterContainer.new()
	basso.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	basso.offset_top = -130
	basso.offset_bottom = -8
	add_child(basso)
	var finestra := PanelContainer.new()
	var stile := StyleBoxFlat.new()
	stile.bg_color = Color("#1E2C78")
	stile.border_color = Color("#E8E8F8")
	stile.set_border_width_all(4)
	stile.set_corner_radius_all(6)
	stile.shadow_color = Color(0, 0, 0, 0.5)
	stile.shadow_size = 6
	stile.content_margin_left = 30
	stile.content_margin_right = 40
	stile.content_margin_top = 6
	stile.content_margin_bottom = 6
	finestra.add_theme_stylebox_override("panel", stile)
	basso.add_child(finestra)
	var lista := VBoxContainer.new()
	lista.add_theme_constant_override("separation", 2)
	finestra.add_child(lista)

	var nuova := _voce(lista, "Nuova partita")
	nuova.pressed.connect(Partita.scegli_personaggio)
	var classica := _voce(lista, "Scopa classica")
	classica.pressed.connect(func(): get_tree().change_scene_to_file("res://src/scene/classica.tscn"))
	var esci := _voce(lista, "Esci")
	esci.pressed.connect(get_tree().quit)
	nuova.grab_focus.call_deferred()


## Una voce del menu: testo bianco; la voce scelta diventa oro con la manina ▶.
func _voce(lista: VBoxContainer, testo: String) -> Button:
	var b := Button.new()
	b.text = "   " + testo
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.flat = true
	b.focus_mode = Control.FOCUS_ALL
	b.add_theme_font_override("font", FONT_MENU)
	b.add_theme_font_size_override("font_size", 24)
	b.add_theme_color_override("font_color", BIANCO)
	b.add_theme_color_override("font_hover_color", ORO)
	b.add_theme_color_override("font_focus_color", ORO)
	b.add_theme_color_override("font_pressed_color", ORO.darkened(0.2))
	b.add_theme_color_override("font_outline_color", Color("#0A0E2A"))
	b.add_theme_constant_override("outline_size", 6)
	var vuoto := StyleBoxEmpty.new()
	for stato in ["normal", "hover", "pressed", "focus"]:
		b.add_theme_stylebox_override(stato, vuoto)
	b.focus_entered.connect(_segna.bind(b))
	b.mouse_entered.connect(b.grab_focus)
	lista.add_child(b)
	voci.append(b)
	return b


func _segna(scelta: Button) -> void:
	for b in voci:
		var t: String = b.text.substr(3)
		b.text = ("▶  " if b == scelta else "   ") + t

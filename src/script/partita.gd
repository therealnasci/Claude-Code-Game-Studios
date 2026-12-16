extends Node
## =====================================================================
##  PARTITA (sempre attiva: è un "Autoload")
##  Ricorda tutto quello che deve sopravvivere tra una schermata e
##  l'altra: vita, soldi, il tuo mazzo, la mappa e dove ti trovi.
##  Da qualsiasi script si usa scrivendo Partita.vita, Partita.mazzo...
## =====================================================================

const VITA_INIZIALE := 70
const PIANI := 7                 # piani normali della mappa, poi il boss
const COLONNE := 3
# Probabilità dei luoghi sulla mappa (dal piano 1 in su).
const PESI_LUOGHI := {"Sfida": 50, "Evento": 20, "Bottega": 15, "Fontana": 15}

var personaggio: Dictionary = {}  # il personaggio scelto (vedi Dati.PERSONAGGI)
var giocate_per_turno := 2
var carte_in_mano := 3
var vita := VITA_INIZIALE
var vita_max := VITA_INIZIALE
var soldi := 0
var mazzo: Array = []            # le tue carte (oggetti Carta)
var mappa: Array = []            # mappa[piano][colonna] = dizionario del luogo
var piano_attuale := -1          # -1 = non sei ancora partito
var colonna_attuale := -1
var nemico: Dictionary = {}      # l'avversario della sfida in corso
var luogo := ""                  # che schermata mostrare in luogo.tscn


## Apre la schermata per scegliere il personaggio.
func scegli_personaggio() -> void:
	vai("res://src/scene/scelta.tscn")


func nuova_partita(p: Dictionary = {}) -> void:
	randomize()
	if p.is_empty():
		p = personaggio if not personaggio.is_empty() else Dati.PERSONAGGI[0]
	personaggio = p
	vita = p["vita"]
	vita_max = p["vita"]
	soldi = p["soldi"]
	giocate_per_turno = p["giocate"]
	carte_in_mano = p["mano"]
	mazzo = Carta.mazzo_per(p["mazzo"])
	piano_attuale = -1
	colonna_attuale = -1
	genera_mappa()
	vai("res://src/scene/mappa.tscn")


## Crea la mappa: PIANI file da 3 luoghi, più il Santuario in cima.
## Ogni luogo è collegato a 1-3 luoghi del piano sopra.
func genera_mappa() -> void:
	mappa.clear()
	for piano in PIANI:
		var fila: Array = []
		for col in COLONNE:
			var tipo := _tipo_casuale()
			if piano == 0:
				tipo = "Sfida"                 # si comincia sempre con una sfida
			elif piano == PIANI - 1:
				tipo = "Fontana"               # riposo prima del boss
			fila.append({"tipo": tipo, "collegamenti": [], "visitato": false})
		mappa.append(fila)
	# Collegamenti verso il piano sopra: sempre dritto, a volte in diagonale.
	#  (se una strada va a destra, quella accanto non va a sinistra: niente incroci)
	for piano in PIANI - 1:
		var verso_destra := false
		for col in COLONNE:
			var c: Array = [col]
			if col > 0 and not verso_destra and randf() < 0.5:
				c.append(col - 1)
			verso_destra = col < COLONNE - 1 and randf() < 0.5
			if verso_destra:
				c.append(col + 1)
			mappa[piano][col]["collegamenti"] = c
	# Tutti i luoghi dell'ultimo piano portano al boss (colonna 1).
	for col in COLONNE:
		mappa[PIANI - 1][col]["collegamenti"] = [1]
	var boss := {"tipo": "Santuario", "collegamenti": [], "visitato": false}
	mappa.append([{}, boss, {}])


func _tipo_casuale() -> String:
	var totale := 0
	for k in PESI_LUOGHI:
		totale += PESI_LUOGHI[k]
	var r := randi_range(1, totale)
	for k in PESI_LUOGHI:
		r -= PESI_LUOGHI[k]
		if r <= 0:
			return k
	return "Sfida"


## Vero se dal punto in cui sei puoi andare nel luogo (piano, colonna).
func raggiungibile(piano: int, col: int) -> bool:
	if piano != piano_attuale + 1:
		return false
	if mappa[piano][col].is_empty():
		return false
	if piano_attuale == -1:
		return true
	return col in mappa[piano_attuale][colonna_attuale]["collegamenti"]


## Entra in un luogo della mappa e apre la schermata giusta.
func entra(piano: int, col: int) -> void:
	piano_attuale = piano
	colonna_attuale = col
	var nodo: Dictionary = mappa[piano][col]
	nodo["visitato"] = true
	match nodo["tipo"]:
		"Sfida":
			nemico = _prepara_nemico(Dati.NEMICI.pick_random(), piano)
			vai("res://src/scene/sfida.tscn")
		"Santuario":
			nemico = _prepara_nemico(Dati.BOSS, 0)
			nemico["boss"] = true
			vai("res://src/scene/sfida.tscn")
		_:
			luogo = nodo["tipo"]
			vai("res://src/scene/luogo.tscn")


## Copia i dati del nemico e lo rende più forte nei piani alti.
func _prepara_nemico(dati: Dictionary, piano: int) -> Dictionary:
	var n := dati.duplicate(true)
	var forza := 1.0 + 0.15 * piano
	n["vita"] = int(n["vita"] * forza)
	for i in n["intenzioni"]:
		if i["tipo"] in ["attacco", "ruba", "difesa"]:
			i["valore"] = int(round(i["valore"] * (1.0 + 0.1 * piano)))
	return n


func sfida_vinta() -> void:
	luogo = "Vittoria" if nemico.get("boss", false) else "Ricompensa"
	vai("res://src/scene/luogo.tscn")


func sfida_persa() -> void:
	luogo = "Sconfitta"
	vai("res://src/scene/luogo.tscn")


func cura(quanto: int) -> void:
	vita = clampi(vita + quanto, 0, vita_max)


func vai(scena: String) -> void:
	get_tree().change_scene_to_file.call_deferred(scena)

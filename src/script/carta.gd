class_name Carta
extends RefCounted
## =====================================================================
##  CARTA
##  Rappresenta UNA carta del mazzo napoletano: valore, seme e (nella
##  modalità deckbuilder) un eventuale potenziamento.
##  È solo "dati": il disegno lo fa grafica.gd.
## =====================================================================

# I quattro semi del mazzo napoletano.
const SEMI := ["Denari", "Coppe", "Spade", "Bastoni"]

# Nomi delle carte speciali (le altre si chiamano col numero).
const NOMI := {1: "Asso", 8: "Fante", 9: "Cavallo", 10: "Re"}

# Valori della primiera: per ogni seme conta la carta migliore.
const VALORI_PRIMIERA := {7: 21, 6: 18, 1: 16, 5: 15, 4: 14, 3: 13, 2: 12, 8: 10, 9: 10, 10: 10}

# Effetto passivo di ogni seme nella modalità deckbuilder.
const EFFETTI_SEMI := {
	"Spade": "Se prendi con una Spada: +5 fiches.",
	"Bastoni": "Se cali un Bastone senza prendere: ottieni Parata pari al suo valore.",
	"Coppe": "Se prendi con una Coppa: recuperi 2 vita.",
	"Denari": "Se prendi con un Denaro: +3 soldi.",
}

# Potenziamenti: nome -> descrizione. Gli effetti sono applicati in sfida.gd.
const POTENZIAMENTI := {
	"Mangia fidjolu": "Quando la giochi fai una mossa in più in questo turno.",
	"Manu pesanti": "La presa fa 1/4 di danno in più.",
	"Pisciaturi": "Scambiala con una carta del tavolo (non usa la mossa).",
	"Amaruju": "Quando la giochi peschi una carta in più.",
	"Disonestu": "Scartala per togliere una carta dal tavolo (non usa la mossa).",
}

var valore: int      # da 1 (Asso) a 10 (Re)
var seme: String     # "Denari", "Coppe", "Spade" o "Bastoni"
var potenziamento := ""  # vuoto = carta normale


func _init(v: int, s: String, pot := "") -> void:
	valore = v
	seme = s
	potenziamento = pot


## Il nome leggibile, per esempio "7 di Denari" o "Re (10) di Coppe".
func nome() -> String:
	var n := str(valore)
	if NOMI.has(valore):
		n = "%s (%d)" % [NOMI[valore], valore]
	var testo := "%s di %s" % [n, seme]
	if potenziamento != "":
		testo += " (%s)" % potenziamento
	return testo


## Descrizione completa (appare passando il mouse sulla carta).
func descrizione() -> String:
	var t := nome()
	t += "\n" + EFFETTI_SEMI[seme]
	if potenziamento != "":
		t += "\n%s: %s" % [potenziamento, POTENZIAMENTI[potenziamento]]
	return t


## Vero se questa carta è il Settebello (il 7 di Denari).
func e_settebello() -> bool:
	return valore == 7 and seme == "Denari"


## Quanti punti vale questa carta per la primiera.
func punti_primiera() -> int:
	return VALORI_PRIMIERA[valore]


## Una copia indipendente della carta.
func copia() -> Carta:
	return Carta.new(valore, seme, potenziamento)


## Crea un mazzo nuovo di 40 carte, già mescolato.
static func crea_mazzo() -> Array:
	var mazzo: Array = []
	for s in SEMI:
		for v in range(1, 11):
			mazzo.append(Carta.new(v, s))
	mazzo.shuffle()
	return mazzo


## Il mazzo personale con cui inizia ogni partita deckbuilder: 20 carte,
## due per ogni valore da 1 a 10, con semi diversi.
static func mazzo_iniziale() -> Array:
	var mazzo: Array = []
	for v in range(1, 11):
		mazzo.append(Carta.new(v, SEMI[v % 4]))
		mazzo.append(Carta.new(v, SEMI[(v + 2) % 4]))
	return mazzo


## Il mazzo iniziale di un personaggio (vedi PERSONAGGI in dati.gd).
static func mazzo_per(tipo: String) -> Array:
	var mazzo: Array = []
	match tipo:
		"denari":
			for v in range(1, 11):
				mazzo.append(Carta.new(v, "Denari"))
				mazzo.append(Carta.new(v, "Denari"))
		"bassi":
			for v in range(1, 6):
				for s in SEMI:
					# Assi = Mangia fidjolu (mossa in più), 3 = Amaruju (pesca), 5 = Manu pesanti
					mazzo.append(Carta.new(v, s, {1: "Mangia fidjolu", 3: "Amaruju", 5: "Manu pesanti"}.get(v, "")))
		"alti":
			for v in range(6, 11):
				for s in SEMI:
					mazzo.append(Carta.new(v, s))
		"casuale":
			for i in 20:
				mazzo.append(Carta.casuale(0.15))
		_:
			mazzo = mazzo_iniziale()
	return mazzo


## FUSIONE (alla Fontana): la nuova carta vale metà dell'una più metà
## dell'altra (arrotondato in su), prende il seme della prima e tiene un
## potenziamento (quello della prima, se ce l'ha, altrimenti della seconda).
static func fondi(a: Carta, b: Carta) -> Carta:
	var v := clampi(int(ceil(a.valore / 2.0 + b.valore / 2.0)), 1, 10)
	var pot := a.potenziamento if a.potenziamento != "" else b.potenziamento
	return Carta.new(v, a.seme, pot)


## Una carta casuale, con probabilità `prob_pot` di avere un potenziamento.
static func casuale(prob_pot := 0.7) -> Carta:
	var c := Carta.new(randi_range(1, 10), SEMI.pick_random())
	if randf() < prob_pot:
		c.potenziamento = POTENZIAMENTI.keys().pick_random()
	return c

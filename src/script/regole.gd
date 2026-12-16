class_name Regole
extends RefCounted
## =====================================================================
##  REGOLE
##  Tutte le regole della Scopa e del punteggio Fiches × Molt.
##  Sono "funzioni statiche": si usano scrivendo Regole.nome_funzione(...)
##  senza dover creare nulla.
##
##  I NUMERI DEL PUNTEGGIO sono qui sotto, nelle costanti in MAIUSCOLO.
##  Se vuoi bilanciare il gioco, cambia questi numeri e premi Play.
## =====================================================================

# --- Tabella del documento di design: Fiches base e Molt base ---------
const FICHES_PRESA_SINGOLA := 5    # prendi una carta uguale
const MOLT_PRESA_SINGOLA := 1
const FICHES_SOMMA_2 := 10         # prendi 2 carte che sommano
const MOLT_SOMMA_2 := 2
const FICHES_SOMMA_3 := 20         # prendi 3 o più carte che sommano
const MOLT_SOMMA_3 := 3
const BONUS_SETTE_FICHES := 7      # nella presa c'è almeno un Sette
const BONUS_SETTE_MOLT := 1
const BONUS_SETTEBELLO_FICHES := 50  # nella presa c'è il 7 di Denari
const BONUS_SETTEBELLO_MOLT := 4
const BONUS_SCOPA_FICHES := 30     # hai svuotato il tavolo
const SCOPA_MOLTIPLICA := 2        # la Scopa raddoppia il Molt

# Ogni punto classico (carte, denari, settebello, primiera, ogni scopa)
# aggiunge questo valore al Molt finale del round.
const MOLT_PER_PUNTO_CLASSICO := 1


## Trova tutte le prese possibili giocando `carta` su `tavolo`.
## Restituisce una lista di prese; ogni presa è una lista di carte del tavolo.
## Lista vuota = nessuna presa possibile.
##
## Regola classica: se sul tavolo c'è una carta dello stesso valore,
## si DEVE prendere quella (la presa a somma non è permessa).
## Una carta "Matta" può valere anche 1 in più o 1 in meno.
static func trova_prese(carta: Carta, tavolo: Array) -> Array:
	var valori := [carta.valore]
	if carta.potenziamento == "Matta":
		valori = [carta.valore - 1, carta.valore, carta.valore + 1]
	var prese: Array = []
	for v in valori:
		if v >= 1 and v <= 10:
			prese.append_array(_prese_per_valore(v, tavolo))
	return prese


static func _prese_per_valore(valore: int, tavolo: Array) -> Array:
	var prese: Array = []

	# 1) Prese singole: carte di pari valore.
	for c in tavolo:
		if c.valore == valore:
			prese.append([c])
	if not prese.is_empty():
		return prese

	# 2) Prese a somma: proviamo tutte le combinazioni di carte del tavolo.
	#    Usiamo i "bit" di un numero per scegliere quali carte includere.
	var n := tavolo.size()
	for maschera in range(1, 1 << n):
		var combinazione: Array = []
		var somma := 0
		for i in range(n):
			if maschera & (1 << i):
				combinazione.append(tavolo[i])
				somma += tavolo[i].valore
		if combinazione.size() >= 2 and somma == valore:
			prese.append(combinazione)
	return prese


## Calcola il punteggio di una presa del giocatore.
## Restituisce un "dizionario" con fiches, molt, totale e una descrizione.
static func punteggio_presa(giocata: Carta, presa: Array, e_scopa: bool) -> Dictionary:
	var fiches := 0
	var molt := 0
	var righe: Array = []

	# Tipo di presa
	if presa.size() == 1:
		fiches += FICHES_PRESA_SINGOLA
		molt += MOLT_PRESA_SINGOLA
		righe.append("Presa singola: +%d fiches, +%d molt" % [FICHES_PRESA_SINGOLA, MOLT_PRESA_SINGOLA])
	elif presa.size() == 2:
		fiches += FICHES_SOMMA_2
		molt += MOLT_SOMMA_2
		righe.append("Presa a somma (2 carte): +%d fiches, +%d molt" % [FICHES_SOMMA_2, MOLT_SOMMA_2])
	else:
		fiches += FICHES_SOMMA_3
		molt += MOLT_SOMMA_3
		righe.append("Presa a somma (%d carte): +%d fiches, +%d molt" % [presa.size(), FICHES_SOMMA_3, MOLT_SOMMA_3])

	# Valori delle carte: contiamo la carta giocata e quelle prese.
	var tutte: Array = presa.duplicate()
	tutte.append(giocata)
	var somma_valori := 0
	for c in tutte:
		somma_valori += c.valore
	fiches += somma_valori
	righe.append("Valori delle carte: +%d fiches" % somma_valori)

	# Bonus Sette e Settebello
	var c_e_un_sette := false
	var c_e_settebello := false
	for c in tutte:
		if c.valore == 7:
			c_e_un_sette = true
		if c.e_settebello():
			c_e_settebello = true
	if c_e_un_sette:
		fiches += BONUS_SETTE_FICHES
		molt += BONUS_SETTE_MOLT
		righe.append("C'è un Sette: +%d fiches, +%d molt" % [BONUS_SETTE_FICHES, BONUS_SETTE_MOLT])
	if c_e_settebello:
		fiches += BONUS_SETTEBELLO_FICHES
		molt += BONUS_SETTEBELLO_MOLT
		righe.append("SETTEBELLO! +%d fiches, +%d molt" % [BONUS_SETTEBELLO_FICHES, BONUS_SETTEBELLO_MOLT])

	# Scopa: fiches extra e molt raddoppiato (alla fine, così conta di più)
	if e_scopa:
		fiches += BONUS_SCOPA_FICHES
		molt *= SCOPA_MOLTIPLICA
		righe.append("SCOPA! +%d fiches, molt ×%d" % [BONUS_SCOPA_FICHES, SCOPA_MOLTIPLICA])

	return {
		"fiches": fiches,
		"molt": molt,
		"totale": fiches * molt,
		"righe": righe,
	}


## Calcola la primiera di un mucchio di carte prese.
## Serve almeno una carta per ogni seme, altrimenti vale 0.
static func primiera(carte: Array) -> int:
	var migliore := {}
	for c in carte:
		var p: int = c.punti_primiera()
		if p > migliore.get(c.seme, 0):
			migliore[c.seme] = p
	if migliore.size() < 4:
		return 0
	var totale := 0
	for s in migliore:
		totale += migliore[s]
	return totale


## Conta i punti classici della Scopa a fine round.
## Restituisce due dizionari: uno per il giocatore, uno per l'avversario.
## Ogni dizionario contiene le voci vinte (1 punto ciascuna) più le scope.
static func punti_classici(prese_g: Array, prese_a: Array, scope_g: int, scope_a: int) -> Array:
	var g := {"Carte": 0, "Denari": 0, "Settebello": 0, "Primiera": 0, "Scope": scope_g}
	var a := {"Carte": 0, "Denari": 0, "Settebello": 0, "Primiera": 0, "Scope": scope_a}

	# Carte: chi ne ha prese di più (in caso di parità nessuno)
	if prese_g.size() > prese_a.size():
		g["Carte"] = 1
	elif prese_a.size() > prese_g.size():
		a["Carte"] = 1

	# Denari: chi ne ha di più
	var den_g := _conta_seme(prese_g, "Denari")
	var den_a := _conta_seme(prese_a, "Denari")
	if den_g > den_a:
		g["Denari"] = 1
	elif den_a > den_g:
		a["Denari"] = 1

	# Settebello: chi l'ha preso
	for c in prese_g:
		if c.e_settebello():
			g["Settebello"] = 1
	for c in prese_a:
		if c.e_settebello():
			a["Settebello"] = 1

	# Primiera
	var pr_g := primiera(prese_g)
	var pr_a := primiera(prese_a)
	if pr_g > pr_a:
		g["Primiera"] = 1
	elif pr_a > pr_g:
		a["Primiera"] = 1

	return [g, a]


## Somma tutte le voci di un dizionario di punti classici.
static func totale_classici(punti: Dictionary) -> int:
	var t := 0
	for k in punti:
		t += punti[k]
	return t


static func _conta_seme(carte: Array, seme: String) -> int:
	var n := 0
	for c in carte:
		if c.seme == seme:
			n += 1
	return n

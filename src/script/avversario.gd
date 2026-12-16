class_name Avversario
extends RefCounted
## =====================================================================
##  AVVERSARIO (intelligenza artificiale semplice)
##  Decide quale carta giocare. Gioca a Scopa "classica":
##  se può prendere, prende sempre; altrimenti cala la carta meno rischiosa.
##  Non usa gli scarti e non conosce le carte del giocatore.
## =====================================================================


## Sceglie la mossa. Restituisce un dizionario:
##   "carta": la carta da giocare
##   "presa": la lista di carte da prendere (vuota se cala senza prendere)
static func scegli_mossa(mano: Array, tavolo: Array) -> Dictionary:
	var migliore := {}
	var miglior_voto := -INF

	# 1) Cerchiamo la presa che "vale" di più.
	for carta in mano:
		for presa in Regole.trova_prese(carta, tavolo):
			var voto := _valuta_presa(carta, presa, tavolo)
			if voto > miglior_voto:
				miglior_voto = voto
				migliore = {"carta": carta, "presa": presa}
	if not migliore.is_empty():
		return migliore

	# 2) Nessuna presa: caliamo la carta che lascia meno occasioni al giocatore.
	for carta in mano:
		var voto := _valuta_calata(carta, tavolo)
		if voto > miglior_voto:
			miglior_voto = voto
			migliore = {"carta": carta, "presa": []}
	return migliore


## Più è alto il voto, più la presa è buona per l'avversario.
static func _valuta_presa(carta: Carta, presa: Array, tavolo: Array) -> float:
	var voto := 0.0
	var tutte: Array = presa.duplicate()
	tutte.append(carta)
	for c in tutte:
		voto += 1.0                    # ogni carta presa conta (punto "Carte")
		if c.seme == "Denari":
			voto += 1.0                # i Denari valgono doppio
		if c.valore == 7:
			voto += 2.0                # i Sette servono per la primiera
		if c.e_settebello():
			voto += 10.0               # il Settebello è prezioso
	if presa.size() == tavolo.size():
		voto += 20.0                   # Scopa!
	return voto


## Valuta quanto è "sicuro" calare una carta senza prendere.
static func _valuta_calata(carta: Carta, tavolo: Array) -> float:
	var voto := 0.0
	# Somma del tavolo dopo aver calato: se è 10 o meno,
	# il giocatore potrebbe fare Scopa con una sola carta.
	var somma := carta.valore
	for c in tavolo:
		somma += c.valore
	if somma <= 10:
		voto -= 10.0
	# Meglio non regalare Sette e Denari.
	if carta.valore == 7:
		voto -= 5.0
	if carta.seme == "Denari":
		voto -= 2.0
	if carta.e_settebello():
		voto -= 20.0
	# A parità, cala le figure (valgono poco in primiera).
	voto += carta.valore * 0.1
	return voto

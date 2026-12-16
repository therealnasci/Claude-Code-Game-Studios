class_name Dati
extends RefCounted
## =====================================================================
##  DATI: personaggi, boss ed eventi
##  Qui puoi aggiungere nuovi avversari o eventi senza toccare il resto
##  del codice: copia un blocco tra { } e cambia testi e numeri.
##
##  INTENZIONI degli avversari (le fanno in ordine, poi ricominciano):
##   "attacco"  toglie `valore` vita (la tua Parata la assorbe)
##   "ruba"     si prende la carta più alta dal tavolo e attacca di `valore`
##   "difesa"   ottiene `valore` di Difesa che assorbe i tuoi danni
##   "sporca"   cala `valore` carte in più sul tavolo (scopa più difficile)
##   "cura"     recupera `valore` vita
##
##  "ritratto" è il nome di un'immagine della cartella assets/ritratti.
## =====================================================================

## PERSONAGGI giocabili: ognuno ha un mazzo iniziale diverso.
##  "mazzo": "bilanciato" | "casuale" | "denari" | "bassi" (1-5) | "alti" (6-10)
const PERSONAGGI := [
	{
		"id": "cotraru", "nome": "U Cotraru",
		"descrizione": "Il ragazzo delle viozze. Mazzo bilanciato: due carte per ogni valore da 1 a 10.",
		"mazzo": "bilanciato", "vita": 70, "soldi": 20, "giocate": 1, "mano": 3,
	},
	{
		"id": "gioielliere", "nome": "U Gioielliere",
		"descrizione": "Solo carte di Denari: ogni presa porta soldi e il Settebello è doppio. Meno vita, più soldi.",
		"mazzo": "denari", "vita": 60, "soldi": 50, "giocate": 1, "mano": 3,
	},
	{
		"id": "nonna", "nome": "A Nonna",
		"descrizione": "(Difficile) Solo carte da 1 a 5, ma ne pesca 5 per turno e conosce i trucchi: Assi Mangia fidjolu, Tre Amaruju, Cinque Manu pesanti.",
		"mazzo": "bassi", "vita": 80, "soldi": 20, "giocate": 1, "mano": 5,
	},
	{
		"id": "massaro", "nome": "U Massaru",
		"descrizione": "Solo carte da 6 a 10: prese a somma grosse e danni alti, ma poche prese singole.",
		"mazzo": "alti", "vita": 70, "soldi": 20, "giocate": 1, "mano": 3,
	},
	{
		"id": "forestiero", "nome": "U Forestieru",
		"descrizione": "Arriva dal mare con 20 carte a caso, qualcuna già potenziata. Ogni partita è diversa.",
		"mazzo": "casuale", "vita": 70, "soldi": 30, "giocate": 1, "mano": 3,
	},
]

const NEMICI := [
	{
		"nome": "Zi' Ntoni del bar",
		"vita": 75,
		"ritratto": "ntoni",
		"intenzioni": [
			{"tipo": "attacco", "valore": 8},
			{"tipo": "attacco", "valore": 8},
			{"tipo": "difesa", "valore": 12},
		],
		"saluto": "Cotrarì, al bar a scopa comando io da quarant'anni!",
		"battute": ["Chista è a carta giusta...", "Statti attentu!", "E mo vidimu."],
		"sconfitta": "Va bene, va bene... domani rivincita, e offro io il caffè.",
	},
	{
		"nome": "Comare Rosina",
		"vita": 70,
		"ritratto": "rosina",
		"intenzioni": [
			{"tipo": "ruba", "valore": 5},
			{"tipo": "attacco", "valore": 9},
			{"tipo": "sporca", "valore": 2},
		],
		"saluto": "Figghiu meu, ti viju sciupatu. Facimu na partita?",
		"battute": ["Chista ma pigghiu io!", "Ah, a giuventù...", "Nenti, nenti."],
		"sconfitta": "Bravu! Passa da casa che ti dugnu i biscotti.",
	},
	{
		"nome": "Il pescatore di Gioiosa",
		"vita": 85,
		"ritratto": "pescatore",
		"intenzioni": [
			{"tipo": "attacco", "valore": 12},
			{"tipo": "difesa", "valore": 10},
			{"tipo": "attacco", "valore": 7},
		],
		"saluto": "Il mare oggi è calmo. Le carte no.",
		"battute": ["A rete è calata.", "Pazienza, come a pescare.", "Ecco l'onda!"],
		"sconfitta": "Hai la mano buona. Torna al porto quando vuoi.",
	},
	{
		"nome": "U Ragioniere",
		"vita": 80,
		"ritratto": "ragioniere",
		"intenzioni": [
			{"tipo": "difesa", "valore": 14},
			{"tipo": "attacco", "valore": 10},
			{"tipo": "ruba", "valore": 6},
		],
		"saluto": "Ho fatto i conti: perdi tu. Al centesimo.",
		"battute": ["Riporto uno...", "I numeri non mentono.", "Partita doppia."],
		"sconfitta": "Impossibile. Devo aver sbagliato una virgola.",
	},
]

const BOSS := {
	"nome": "Il Campanaro del Santuario",
	"vita": 250,
	"ritratto": "campanaro",
	"intenzioni": [
		{"tipo": "attacco", "valore": 12},
		{"tipo": "sporca", "valore": 3},
		{"tipo": "difesa", "valore": 15},
		{"tipo": "attacco", "valore": 18},
		{"tipo": "cura", "valore": 15},
	],
	"saluto": "Da quassù vedo tutte le viozze. E ho visto come giochi.",
	"battute": ["Din don!", "Le campane suonano per te.", "Mezzogiorno di fuoco."],
	"sconfitta": "Suonerò le campane a festa per te, cotraru.",
}

## Eventi lungo le viozze. Ogni scelta ha degli "effetti":
##   "vita": +/- vita        "vita_max": +/- vita massima
##   "soldi": +/- soldi      "carta": aggiunge una carta casuale potenziata
##   "potenzia": dà un potenziamento a una carta a caso del mazzo
const EVENTI := [
	{
		"titolo": "La fontanella dell'Arco",
		"testo": "L'acqua fresca scorre sotto l'arco di pietra. Qualcuno ha lasciato delle monetine sul bordo.",
		"scelte": [
			{"testo": "Bevi un sorso (+8 vita)", "effetti": {"vita": 8}},
			{"testo": "Lancia una moneta e esprimi un desiderio (-10 soldi, potenzi una carta)", "effetti": {"soldi": -10, "potenzia": true}},
		],
	},
	{
		"titolo": "La casa rosa con i gerani",
		"testo": "Una nonna annaffia i gerani dal balcone. \"Cotrarì, mi dai una mano a portare su l'acqua?\"",
		"scelte": [
			{"testo": "Aiutala (ricevi una carta)", "effetti": {"carta": true}},
			{"testo": "Accetta i biscotti che ti offre (+12 vita)", "effetti": {"vita": 12}},
		],
	},
	{
		"titolo": "La curva",
		"testo": "La famosa curva scende ripida verso valle. Giù in fondo senti delle voci che giocano a carte.",
		"scelte": [
			{"testo": "Corri giù di volata (-8 vita, +40 soldi)", "effetti": {"vita": -8, "soldi": 40}},
			{"testo": "Prendi la strada lunga (non succede niente)", "effetti": {}},
		],
	},
	{
		"titolo": "L'anfiteatro",
		"testo": "Sui gradoni dell'anfiteatro un gruppo di ragazzi si sfida a scopa e ti invita a sederti.",
		"scelte": [
			{"testo": "Gioca con loro (+5 vita massima)", "effetti": {"vita_max": 5, "vita": 5}},
			{"testo": "Scommetti (-15 soldi, ricevi una carta)", "effetti": {"soldi": -15, "carta": true}},
		],
	},
]

extends Node
## Game data (species, abilities, cards, decks, characters) and the save file.

const SP := {
	"hum": {"n": "Humanos", "c": Color("#e9b44c"), "d": Color("#5a3e0c")},
	"vae": {"n": "Vael", "c": Color("#5fd6f0"), "d": Color("#0f4654")},
	"oss": {"n": "Ossari", "c": Color("#f08a2c"), "d": Color("#552806")},
	"mur": {"n": "Murk", "c": Color("#6fd06a"), "d": Color("#174a20")},
	"pyr": {"n": "Pyrr", "c": Color("#ff5a3c"), "d": Color("#581006")},
	"nhu": {"n": "Nhul", "c": Color("#b685ff"), "d": Color("#2e175e")},
}
const ORDER := ["hum", "vae", "oss", "mur", "pyr", "nhu"]

## Keywords (docs/DESIGN.md section 4). t: short text on the card, with {1}/{2} for parameters; relic: works
## only while the card is a Relíquia; d: full explanation shown when a card is inspected.
const KW := {
	"furtiva": {"n": "Furtiva", "t": "Não é caçada", "d": "Esta carta não pode ser caçada."},
	"camuflagem": {"n": "Camuflagem", "t": "{1} não caça", "d": "A espécie {1} não consegue caçar esta carta."},
	"predador": {"n": "Predador", "t": "Caça a oposta", "d": "Também caça a espécie oposta (a neutra)."},
	"contracaca": {"n": "Contra-caça", "t": "Caçada? Leva junto", "d": "Se for caçada, a carta que a caçou também sai."},
	"iniciativa": {"n": "Iniciativa", "t": "1ª jogada +{1}", "d": "Ganha +{1} se for a primeira carta da rodada."},
	"emboscada": {"n": "Emboscada", "t": "Última +{1}", "d": "Ganha +{1} se for a última carta da rodada."},
	"disfarce": {"n": "Disfarce", "t": "Entra escondida", "d": "Entra virada pra baixo e só aparece antes da caça."},
	"veneno": {"n": "Veneno", "t": "Maior rival −{1}", "d": "O rival com o maior número perde {1}."},
	"aura": {"n": "Aura", "t": "Rivais −{1}", "d": "Todos os rivais perdem {1}."},
	"eclipse": {"n": "Eclipse", "t": "Menor vence", "d": "Nesta rodada vence o MENOR número."},
	"espelho": {"n": "Espelho", "t": "Copia o maior", "d": "Copia o maior número da mesa."},
	"eco": {"n": "Eco", "t": "Perdeu? Volta", "d": "Se perder, volta pra sua mão."},
	"renascer": {"n": "Renascer", "t": "Perdeu? Baralho", "d": "Se perder, volta pro fundo do seu baralho em vez de ir pro rival."},
	"saque": {"n": "Saque", "t": "Venceu? Compra {1}", "d": "Se vencer, compre {1} carta(s)."},
	"roubo": {"n": "Roubo", "t": "Venceu? Rouba 1", "d": "Se vencer, rouba 1 ponto do rival que está na frente."},
	"derrubar": {"n": "Derrubar", "t": "Venceu? Derruba", "d": "Se vencer, vira 1 Relíquia rival pra baixo."},
	"enxame": {"n": "Enxame", "t": "+{1} por Relíquia", "d": "+{1} para cada Relíquia da mesma espécie no seu campo."},
	"furia": {"n": "Fúria", "t": "Atrás? +{1}", "d": "+{1} se você estiver atrás no placar."},
	"sacrificio": {"n": "Sacrifício", "t": "Descarta: +{1}", "d": "Ao jogar, descarta a pior carta da sua mão e ganha +{1}."},
	"despertar": {"n": "Despertar", "t": "+{1} cristais: +{2}", "d": "Ao jogar, se sobrarem {1} cristais, paga e ganha +{2}."},
	"tributo": {"n": "Tributo", "t": "Relíquia: +{1}", "d": "Ao jogar, pode devolver uma Relíquia sua ao baralho e ganhar +{1}."},
	"vinculo": {"n": "Vínculo", "t": "{1} na mesa: +{2}", "d": "+{2} se houver outra carta {1} na mesa."},
	"silencio": {"n": "Silêncio", "t": "Anula as outras", "d": "Anula as palavras-chave de todas as outras cartas da mesa."},
	"escudo": {"n": "Escudo", "t": "Vence empates", "d": "Se empatar no número, vence."},
	"visao": {"n": "Visão", "t": "Vê a mão rival", "d": "Ao jogar, você vê a mão de um rival."},
	"ressonancia": {"n": "Ressonância", "t": "Vórtice +{1}", "d": "+{1} extra por carta da mesma espécie no Vórtice."},
	"tregua": {"n": "Trégua", "t": "Ninguém caça", "d": "Nesta rodada ninguém caça."},
	"guardiao": {"n": "Guardião", "t": "{1} protegidos", "d": "Relíquia: suas cartas {1} não podem ser caçadas.", "relic": true},
	"bencao": {"n": "Bênção", "t": "Seus {1} +{2}", "d": "Relíquia: suas cartas {1} ganham +{2}.", "relic": true},
	"fortuna": {"n": "Fortuna", "t": "Venceu? Compra 1", "d": "Relíquia: quando você vencer, compre 1.", "relic": true},
	"tempo": {"n": "Tempo", "t": "+1 cristal", "d": "Relíquia: você ganha 1 cristal a mais por rodada.", "relic": true},
	"vigia": {"n": "Vigia", "t": "Joga por último", "d": "Relíquia: você sempre joga depois de todos.", "relic": true},
	"protege": {"n": "Refúgio", "t": "Caçada? Fica", "d": "Se sua carta for caçada, ela fica."},
	"forca": {"n": "Reforço", "t": "+{1}", "d": "Sua carta ganha +{1}."},
	"anula_reliquias": {"n": "Tempestade", "t": "Sem Relíquias", "d": "Nesta rodada as Relíquias não funcionam."},
	"ponto_extra": {"n": "Aposta", "t": "Venceu? +1 ponto", "d": "Se vencer, ganha 1 ponto extra."},
	"local_saque": {"n": "Cais", "t": "Vencedor compra 1", "d": "Local: quem vencer cada rodada compra 1."},
	"local_veneno": {"n": "Pântano", "t": "Veneno +2", "d": "Local: todo Veneno e Aura tiram 2 a mais."},
	"local_forca": {"n": "Vulcão", "t": "Custo 4+: +2", "d": "Local: cartas de custo 4 ou mais ganham +2."},
}
const TYPES := {"ser": "Ser", "tatica": "Tática", "artefato": "Artefato", "local": "Local"}

var CARDS: Array = []
var by_id := {}


## Characters you meet in the cantina: species they play, preferred archetypes and skill (1-10).
const NPCS := {
	"mara": {"n": "Mara", "s": "hum", "deck": ["hum", "mur"], "arq": ["mercadores", "ladroes"], "skill": 8, "skin": "#c08060", "cloth": "#7a2a3a", "acc": "scarf"},
	"kessa": {"n": "Kessa", "s": "vae", "deck": ["vae", "pyr"], "arq": ["prisma", "furia"], "skill": 5, "skin": "#9ff0ff", "cloth": "#3a5a8a", "acc": "halo"},
	"gulo": {"n": "Gulo", "s": "mur", "deck": ["mur", "nhu"], "arq": ["ladroes", "veneno"], "skill": 6, "skin": "#3f8f4a", "cloth": "#6a3a1c", "acc": "tophat"},
	"tokra": {"n": "Tok-Ra", "s": "oss", "deck": ["oss", "mur"], "arq": ["enxame", "mineradores"], "skill": 6, "skin": "#b07030", "cloth": "#4a3a2a", "acc": "goggles"},
	"ignis": {"n": "Ignis", "s": "pyr", "deck": ["pyr", "nhu"], "arq": ["furia", "eclipse"], "skill": 7, "skin": "#1a1214", "cloth": "#8a1a10", "acc": "cape"},
	"velamina": {"n": "Velâmina", "s": "nhu", "deck": ["nhu", "mur"], "arq": ["ilusao", "silencio"], "skill": 8, "skin": "#c8a0ff", "cloth": "#2a1a4a", "acc": "crown"},
}
## Your starter deck: Humanos and Vael, Guard and Prism.
const STARTER := {"deck": ["hum", "vae"], "arq": ["guarda", "capitaes", "prisma"]}

var save := {"wins": 0, "losses": 0, "beaten": [], "music": 0.8, "sfx": 1.0, "sens": 1.0, "seen_intro": false, "amber": 300}
const SAVE_PATH := "user://vortice_save.json"
var main: Node
var sfx: Node
var hud: Node

var world

func _ready() -> void:
	load_cards()
	load_save()
	world = preload("res://scripts/world.gd").new()
	world.setup(save.get("world"))
	save.world = world.data

## The hunting circle: every species hunts the next two in ORDER.
func hunts_list(a: String) -> Array:
	var i: int = ORDER.find(a)
	return [ORDER[(i + 1) % 6], ORDER[(i + 2) % 6]]

func hunted_by(a: String) -> Array:
	var i: int = ORDER.find(a)
	return [ORDER[(i + 4) % 6], ORDER[(i + 5) % 6]]

func dominates(a: String, b: String) -> bool:
	var i: int = ORDER.find(a)
	return b == ORDER[(i + 1) % 6] or b == ORDER[(i + 2) % 6]

func load_cards() -> void:
	CARDS = []
	by_id = {}
	for path in ["res://data/cards/porto_ambar.json"]:
		var f = FileAccess.open(path, FileAccess.READ)
		if f == null:
			continue
		var arr = JSON.parse_string(f.get_as_text())
		for c in arr:
			c.f = int(c.f)
			c.c = int(c.c)
			CARDS.append(c)
			by_id[c.id] = c

## Short text of a card's keyword, with its parameters filled in (species ids become names).
func kw_text(k: String, long := false) -> String:
	var parts: PackedStringArray = k.split(":")
	var d: Dictionary = KW.get(parts[0], {"n": parts[0], "t": "", "d": ""})
	var t: String = d.d if long else d.t
	for i in range(1, parts.size()):
		var v = parts[i]
		if SP.has(v):
			v = SP[v].n
		t = t.replace("{%d}" % i, v)
	return t

func kw_name(k: String) -> String:
	return KW.get(k.split(":")[0], {"n": k}).n

func deck_of(species: Array, arq: Array = [], seed := 0) -> Array:
	return preload("res://scripts/rules.gd").build_deck(species, arq, 30, seed)

## The deck you play with: your saved deck if you built one, else the starter.
func player_deck() -> Array:
	var d: Array = save.get("deck", [])
	if d.size() == 30 and d.all(func(x): return by_id.has(x)):
		return d.duplicate()
	return deck_of(STARTER.deck, STARTER.arq, 7)

# ---------------------------------------------------------------- collection and Âmbar
const PRICES := {"padrao": 100, "especie": 130}
const REWARD_WIN := 120
const REWARD_LOSS := 40

## Your cards: id -> how many copies you own. A new game starts with the starter deck only.
func collection() -> Dictionary:
	if not save.has("collection"):
		# your current deck (the starter, or one you already built) becomes your first collection
		var col = {}
		for id in player_deck():
			col[id] = col.get(id, 0) + 1
		save.collection = col
	return save.collection

func owned(id: String) -> int:
	return int(collection().get(id, 0))

func add_card(id: String) -> bool:
	var col = collection()
	var fresh = not col.has(id)
	col[id] = int(col.get(id, 0)) + 1
	return fresh

func amber() -> int:
	return int(save.get("amber", 300))

func add_amber(v: int) -> void:
	save.amber = amber() + v
	persist()

## A booster: 4 Comuns, 1 Rara, 1 Épica (the Épica becomes a Lendária 1 time in 8).
## kind "especie" keeps to one species (and its support cards are left out).
func open_booster(kind := "padrao", species := "") -> Array:
	var pool = CARDS.filter(func(c): return species == "" or c.get("s", "") == species)
	var by_r = {"C": [], "I": [], "R": [], "L": []}
	for c in pool:
		by_r[c.r].append(c.id)
	var out: Array = []
	for k in 4:
		out.append(by_r.C.pick_random())
	out.append(by_r.I.pick_random())
	if randf() < 0.125 and by_r.L.size() > 0:
		out.append(by_r.L.pick_random())
	else:
		out.append(by_r.R.pick_random())
	return out

const FOIL_CHANCE := 0.06

## A Brilhante copy: the same card, but shining all over (rare to find).
func add_foil(id: String) -> void:
	if not save.has("foil"):
		save.foil = {}
	save.foil[id] = int(save.foil.get(id, 0)) + 1

## The species a deck is built on: the (up to two) species with most Beings in it.
func deck_species(deck: Array) -> Array:
	var n = {}
	for id in deck:
		var c: Dictionary = by_id.get(id, {})
		if c.get("t", "") == "ser":
			n[c.s] = n.get(c.s, 0) + 1
	var sps: Array = n.keys()
	sps.sort_custom(func(a, b): return n[a] > n[b])
	return sps.slice(0, 2)

func load_save() -> void:
	if FileAccess.file_exists(SAVE_PATH):
		var j = JSON.parse_string(FileAccess.open(SAVE_PATH, FileAccess.READ).get_as_text())
		if j is Dictionary:
			save.merge(j, true)

func persist() -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(save))

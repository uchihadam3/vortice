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

## k: "rev" = works when the card is revealed (round icon)
##    "fld" = Relíquia: works while the card lies face up in your field (square icon)
## n: name, t: short text printed on the card, d: full explanation shown when you inspect it
const AB := {
	"ven": {"k": "rev", "n": "Veneno", "t": "Maior rival −3", "d": "Ao revelar: o rival com o maior número perde 3."},
	"ecl": {"k": "rev", "n": "Eclipse", "t": "Menor vence", "d": "Ao revelar: nesta rodada vence o MENOR número."},
	"esp": {"k": "rev", "n": "Espelho", "t": "Copia o maior", "d": "Ao revelar: esta carta copia o maior número da mesa."},
	"eco": {"k": "rev", "n": "Eco", "t": "Perdeu? Volta", "d": "Ao revelar: se perder, esta carta volta para a sua mão."},
	"der": {"k": "rev", "n": "Derrubar", "t": "Venceu? Vira relíquia", "d": "Ao revelar: se vencer, uma Relíquia do rival é virada para baixo e para de funcionar."},
	"esc": {"k": "fld", "n": "Muralha", "t": "Humanos imunes", "sp": "hum", "d": "Relíquia: suas cartas Humanas não podem ser caçadas."},
	"dip": {"k": "fld", "n": "Diplomacia", "t": "Vence empates", "d": "Relíquia: se você empatar no número, você vence."},
	"pri": {"k": "fld", "n": "Prisma", "t": "Seus Vael +2", "sp": "vae", "d": "Relíquia: suas cartas Vael ganham +2."},
	"col": {"k": "fld", "n": "Colmeia", "t": "Seus Ossari +2", "sp": "oss", "d": "Relíquia: suas cartas Ossari ganham +2."},
	"brj": {"k": "fld", "n": "Brejo", "t": "Seus Murk +2", "sp": "mur", "d": "Relíquia: suas cartas Murk ganham +2."},
	"for": {"k": "fld", "n": "Forja", "t": "Seus Pyrr +2", "sp": "pyr", "d": "Relíquia: suas cartas Pyrr ganham +2."},
	"lad": {"k": "fld", "n": "Ladrão", "t": "Perdeu? Compra 1", "d": "Relíquia: quando você perde uma rodada, compra 1 carta a mais."},
	"aur": {"k": "fld", "n": "Vidência", "t": "Vê 1 carta rival", "d": "Relíquia: antes de você escolher, a carta de um rival é mostrada para você."},
}

## Every card has its own art recipe so no two illustrations look alike.
## look: skin, cloth, acc (accessory), prop, scale | pose: [animation, time] | cam: framing | bg: scene | key: light colour
const CARDS := [
	{"id": "doran", "s": "hum", "n": "Capitão Doran", "f": 7, "a": "esc", "r": "I", "skin": "#c58c62", "cloth": "#2c4a6e", "acc": "cap", "prop": "shield", "pose": ["Sword_Idle", 0.3], "cam": "mid", "bg": "dock", "key": "#ffd9a0"},
	{"id": "lina", "s": "hum", "n": "Lina, Aprendiz", "f": 3, "a": "eco", "r": "C", "skin": "#e8b896", "cloth": "#c0563a", "acc": "scarf", "prop": "card", "pose": ["Idle_Talking", 1.0], "cam": "close", "bg": "city", "key": "#ffb070"},
	{"id": "sora", "s": "hum", "n": "Diplomata Sora", "f": 4, "a": "dip", "r": "R", "skin": "#8a5a3a", "cloth": "#e8e0d0", "acc": "cape", "prop": "scroll", "pose": ["Interact", 0.8], "cam": "mid", "bg": "market", "key": "#fff0d0"},
	{"id": "kade", "s": "hum", "n": "Mercenário Kade", "f": 6, "a": "", "r": "C", "skin": "#d2a07a", "cloth": "#3a3a30", "acc": "goggles", "prop": "blade", "pose": ["Punch_Cross", 0.35], "cam": "low", "bg": "neon", "key": "#ff4fb0"},
	{"id": "recruta_hum", "s": "hum", "n": "Recruta Humano", "f": 4, "a": "", "r": "C", "skin": "#b5835e", "cloth": "#6a7a3a", "acc": "helmet", "prop": "lantern", "pose": ["Idle_Torch", 0.6], "cam": "full", "bg": "fogdock", "key": "#ffe0a0"},
	{"id": "oraculo", "s": "vae", "n": "Oráculo de Prisma", "f": 9, "a": "", "r": "R", "skin": "#9ff0ff", "cloth": "#d8fbff", "acc": "halo", "prop": "orb", "pose": ["Spell_Simple_Idle", 1.0], "cam": "low", "bg": "prism", "key": "#c0f8ff"},
	{"id": "sirena", "s": "vae", "n": "Sirena Vael", "f": 5, "a": "esp", "r": "I", "skin": "#7fd8ff", "cloth": "#ff9ad8", "acc": "cape", "prop": "", "pose": ["Dance", 0.5], "cam": "full", "bg": "crystal", "key": "#ffc0f0"},
	{"id": "arquiteto", "s": "vae", "n": "Arquiteto de Luz", "f": 4, "a": "pri", "r": "R", "skin": "#bfe8ff", "cloth": "#4a6a9a", "acc": "backpack", "prop": "staff", "pose": ["Pistol_Aim_Up", 0.1], "cam": "mid", "bg": "beams", "key": "#a0d8ff"},
	{"id": "eco_cristal", "s": "vae", "n": "Eco Cristalino", "f": 2, "a": "ecl", "r": "C", "skin": "#5fc6e8", "cloth": "#1a3a5a", "acc": "", "prop": "gem", "pose": ["Crouch_Idle", 1.0], "cam": "high", "bg": "cave", "key": "#60e0ff", "scale": 0.72},
	{"id": "recruta_vae", "s": "vae", "n": "Recruta Vael", "f": 4, "a": "", "r": "C", "skin": "#8fd0e0", "cloth": "#2a4a5a", "acc": "armor", "prop": "shield", "pose": ["Walk_Formal", 0.4], "cam": "full", "bg": "icefield", "key": "#e0f8ff"},
	{"id": "kherra", "s": "oss", "n": "Rainha Kherra", "f": 10, "a": "", "r": "L", "skin": "#c9822e", "cloth": "#7a2a10", "acc": "crown", "prop": "staff", "pose": ["Idle_Talking", 0.4], "cam": "low", "bg": "throne", "key": "#ffd070", "scale": 1.2},
	{"id": "tok", "s": "oss", "n": "Operária Tok", "f": 2, "a": "col", "r": "C", "skin": "#a0602a", "cloth": "#4a3a2a", "acc": "backpack", "prop": "gem", "pose": ["PickUp_Table", 0.4], "cam": "mid", "bg": "mine", "key": "#ffb050"},
	{"id": "kzik", "s": "oss", "n": "Soldado Kz'ik", "f": 5, "a": "", "r": "C", "skin": "#6e3a14", "cloth": "#2a1a0a", "acc": "armor", "prop": "blade", "pose": ["Sword_Attack", 0.45], "cam": "full", "bg": "hive", "key": "#ff9a40"},
	{"id": "escavadora", "s": "oss", "n": "Escavadora", "f": 3, "a": "der", "r": "I", "skin": "#8a5a2a", "cloth": "#3a4a3a", "acc": "goggles", "prop": "pick", "pose": ["Fixing_Kneeling", 2.0], "cam": "mid", "bg": "tunnel", "key": "#ffd090"},
	{"id": "recruta_oss", "s": "oss", "n": "Recruta Ossari", "f": 4, "a": "", "r": "C", "skin": "#b07030", "cloth": "#5a4020", "acc": "helmet", "prop": "lantern", "pose": ["Sprint", 0.3], "cam": "full", "bg": "rail", "key": "#ffc060"},
	{"id": "bruxa", "s": "mur", "n": "Bruxa do Brejo", "f": 5, "a": "ven", "r": "I", "skin": "#4a9a52", "cloth": "#3a1a4a", "acc": "hood", "prop": "orb", "pose": ["Spell_Simple_Shoot", 0.25], "cam": "mid", "bg": "swamp", "key": "#a0ff60"},
	{"id": "gulo", "s": "mur", "n": "Gulo, o Mercador", "f": 4, "a": "lad", "r": "I", "skin": "#3f8f4a", "cloth": "#6a3a1c", "acc": "tophat", "prop": "gem", "pose": ["Idle_Talking", 1.4], "cam": "close", "bg": "market2", "key": "#ffd080"},
	{"id": "trapaceiro", "s": "mur", "n": "Sapo Trapaceiro", "f": 3, "a": "eco", "r": "C", "skin": "#6fd06a", "cloth": "#d0a020", "acc": "scarf", "prop": "card", "pose": ["Jump", 1.0], "cam": "low", "bg": "fireflies", "key": "#e0ff80"},
	{"id": "barao", "s": "mur", "n": "Barão do Lodo", "f": 7, "a": "brj", "r": "R", "skin": "#2e6a3a", "cloth": "#4a1a2a", "acc": "cape", "prop": "staff", "pose": ["Sitting_Talking", 1.0], "cam": "mid", "bg": "bog_throne", "key": "#c0ff90"},
	{"id": "recruta_mur", "s": "mur", "n": "Recruta Murk", "f": 4, "a": "", "r": "C", "skin": "#5aa060", "cloth": "#3a4a5a", "acc": "helmet", "prop": "shield", "pose": ["Push", 1.0], "cam": "full", "bg": "rain", "key": "#b0d0ff"},
	{"id": "ignar", "s": "pyr", "n": "Ignar, o Forjador", "f": 8, "a": "for", "r": "R", "skin": "#1a1214", "cloth": "#6a4020", "acc": "armor", "prop": "hammer", "pose": ["Sword_Attack", 0.5], "cam": "mid", "bg": "forge", "key": "#ffa040"},
	{"id": "brasa", "s": "pyr", "n": "Brasa Apagada", "f": 1, "a": "ecl", "r": "C", "skin": "#3a3438", "cloth": "#2a2a30", "acc": "hood", "prop": "lantern", "pose": ["Crouch_Idle", 0.5], "cam": "close", "bg": "ash", "key": "#ff7040", "scale": 0.75},
	{"id": "duelista", "s": "pyr", "n": "Duelista de Magma", "f": 6, "a": "", "r": "I", "skin": "#221416", "cloth": "#8a1a10", "acc": "cape", "prop": "blade", "pose": ["Jump_Start", 0.6], "cam": "low", "bg": "lava", "key": "#ff6020"},
	{"id": "vulcanica", "s": "pyr", "n": "Vulcânica", "f": 4, "a": "ven", "r": "I", "skin": "#2a1010", "cloth": "#ff8a20", "acc": "halo", "prop": "orb", "pose": ["Spell_Simple_Shoot", 0.3], "cam": "mid", "bg": "eruption", "key": "#ff4010"},
	{"id": "recruta_pyr", "s": "pyr", "n": "Recruta Pyrr", "f": 4, "a": "", "r": "C", "skin": "#2a1a18", "cloth": "#5a5a60", "acc": "helmet", "prop": "shield", "pose": ["Idle", 1.0], "cam": "full", "bg": "basalt", "key": "#ff9060"},
	{"id": "medusa", "s": "nhu", "n": "Medusa do Vazio", "f": 3, "a": "ecl", "r": "R", "skin": "#b685ff", "cloth": "#5a2bb8", "acc": "", "prop": "", "pose": ["Swim_Idle", 1.0], "cam": "full", "bg": "void", "key": "#d0a0ff"},
	{"id": "vidente", "s": "nhu", "n": "Vidente Nhul", "f": 6, "a": "aur", "r": "R", "skin": "#d0a0ff", "cloth": "#e9b44c", "acc": "halo", "prop": "orb", "pose": ["Spell_Simple_Idle", 1.2], "cam": "close", "bg": "nebula", "key": "#ffd0ff"},
	{"id": "sonhador", "s": "nhu", "n": "Sonhador", "f": 4, "a": "esp", "r": "I", "skin": "#8f6cff", "cloth": "#2a6a8a", "acc": "scarf", "prop": "card", "pose": ["Sitting_Idle", 0.8], "cam": "mid", "bg": "dream", "key": "#a0c0ff"},
	{"id": "leviata", "s": "nhu", "n": "Leviatã Nhul", "f": 9, "a": "", "r": "L", "skin": "#5a2bb8", "cloth": "#1a0a3a", "acc": "crown", "prop": "staff", "pose": ["Pistol_Aim_Up", 0.1], "cam": "low", "bg": "abyss", "key": "#9060ff", "scale": 1.3},
	{"id": "recruta_nhu", "s": "nhu", "n": "Recruta Nhul", "f": 4, "a": "", "r": "C", "skin": "#a07ae0", "cloth": "#3a3a5a", "acc": "helmet", "prop": "lantern", "pose": ["Walk", 0.5], "cam": "full", "bg": "grid", "key": "#c0a0ff"},
]

var by_id := {}

## Characters you meet in the cantina; each plays a two-species deck.
const NPCS := {
	"mara": {"n": "Mara", "s": "hum", "deck": ["hum", "oss"], "skin": "#c08060", "cloth": "#7a2a3a", "acc": "scarf"},
	"kessa": {"n": "Kessa", "s": "vae", "deck": ["vae", "pyr"], "skin": "#9ff0ff", "cloth": "#3a5a8a", "acc": "halo"},
	"gulo": {"n": "Gulo", "s": "mur", "deck": ["mur", "nhu"], "skin": "#3f8f4a", "cloth": "#6a3a1c", "acc": "tophat"},
	"tokra": {"n": "Tok-Ra", "s": "oss", "deck": ["oss", "mur"], "skin": "#b07030", "cloth": "#4a3a2a", "acc": "goggles"},
	"ignis": {"n": "Ignis", "s": "pyr", "deck": ["pyr", "nhu"], "skin": "#1a1214", "cloth": "#8a1a10", "acc": "cape"},
	"velamina": {"n": "Velâmina", "s": "nhu", "deck": ["nhu", "mur"], "skin": "#c8a0ff", "cloth": "#2a1a4a", "acc": "crown"},
}

var save := {"wins": 0, "losses": 0, "beaten": [], "music": 0.8, "sfx": 1.0, "sens": 1.0, "seen_intro": false}
const SAVE_PATH := "user://vortice_save.json"
var main: Node
var sfx: Node
var hud: Node

func _ready() -> void:
	for c in CARDS:
		by_id[c.id] = c
	load_save()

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

func deck_of(species: Array) -> Array:
	var out := []
	for s in species:
		for c in CARDS:
			if c.s == s:
				out.append(c.id)
				out.append(c.id)
	return out

func load_save() -> void:
	if FileAccess.file_exists(SAVE_PATH):
		var j = JSON.parse_string(FileAccess.open(SAVE_PATH, FileAccess.READ).get_as_text())
		if j is Dictionary:
			save.merge(j, true)

func persist() -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(save))

extends RefCounted
## The living world of Auren's card circuit: about 120 players with names, decks, skill and an Elo rating.
## Every day they duel each other off screen, ratings move, losing players change their decks, and the
## Gazeta do Vórtice reports it. The world already existed before you arrived: it starts in year 24, with
## Selene Varr as world champion and a history of past champions.

const TIERS := [[1700, "Vórtice", "#ff8de0"], [1500, "Cristal", "#7fdcff"], [1300, "Ouro", "#f0c35a"], [1100, "Prata", "#d8e0f0"], [0, "Bronze", "#c88a5a"]]
const CITIES := ["Porto Âmbar", "Cristália", "Colmeia de Kherra", "Brejo Profundo", "Caldeira", "Observatório do Vazio", "Nexo"]
const HOME := {"hum": "Porto Âmbar", "vae": "Cristália", "oss": "Colmeia de Kherra", "mur": "Brejo Profundo", "pyr": "Caldeira", "nhu": "Observatório do Vazio"}
const ARQS := {"hum": ["guarda", "mercadores", "capitaes"], "vae": ["espelhos", "prisma", "visao"], "oss": ["enxame", "sacrificio", "mineradores"],
	"mur": ["veneno", "ladroes", "ecos"], "pyr": ["furia", "forja", "demolicao"], "nhu": ["eclipse", "ilusao", "silencio"]}
const ARQ_NAME := {"guarda": "Guarda", "mercadores": "Mercadores", "capitaes": "Capitães", "espelhos": "Espelhos", "prisma": "Prisma",
	"visao": "Visão", "enxame": "Enxame", "sacrificio": "Sacrifício", "mineradores": "Mineradores", "veneno": "Veneno", "ladroes": "Ladrões",
	"ecos": "Ecos", "furia": "Fúria", "forja": "Forja", "demolicao": "Demolição", "eclipse": "Eclipse", "ilusao": "Ilusão", "silencio": "Silêncio"}
# names by people: first syllables + endings, so every NPC gets a name that sounds like its species
const SYL := {
	"hum": [["Ra", "Lu", "Te", "Ma", "Jo", "Ca", "Bel", "Ni", "Ol", "Vi", "Da", "Fe"], ["fael", "cas", "ana", "rina", "ão", "milo", "esa", "nor", "via", "ton", "lia", "bio"]],
	"vae": [["Ae", "Ly", "Sy", "Ce", "Ilo", "Vae", "Ery", "Qua", "Tha", "Zi"], ["ris", "lune", "thel", "vra", "nia", "sael", "ryn", "quel", "ssa", "dre"]],
	"oss": [["K'", "Zz", "Tik", "Rr", "Ka", "Xi", "Tor", "Bz", "Chi", "Ix"], ["ix", "ara", "-7", "uk", "zza", "ree", "-3", "kka", "tch", "oz"]],
	"mur": [["Gro", "Blu", "Pa", "Flo", "Ruk", "Mo", "Bo", "Gli", "Tad", "Sli"], ["bo", "rrp", "dinha", "go", "mbo", "tch", "ruxo", "pp", "del", "ma"]],
	"pyr": [["Ash", "Kra", "Vul", "Bra", "Cin", "Pyr", "Sco", "Ember", "Tar", "Mag"], ["en", "kos", "dra", "ss", "der", "ion", "rch", "is", "go", "ma"]],
	"nhu": [["Nyx", "Vel", "Omu", "Ssa", "Lum", "Ere", "Qyl", "Mae", "Yth", "Oor"], ["'ah", "ira", "lun", "'tha", "ena", "bis", "ral", "oon", "'el", "ia"]],
}
# famous players that already exist: the top of the ranking and the people you meet
const FAMOUS := [
	{"id": "selene", "n": "Selene Varr", "sp": ["vae", "nhu"], "arq": ["eclipse", "espelhos"], "skill": 10, "r": 1920, "city": "Nexo", "pro": true},
	{"id": "kaelos", "n": "Kaelos", "sp": ["pyr"], "arq": ["furia", "demolicao"], "skill": 10, "r": 1860, "city": "Caldeira", "pro": true},
	{"id": "mirra", "n": "Mirra Tide", "sp": ["mur"], "arq": ["ladroes", "ecos"], "skill": 9, "r": 1810, "city": "Brejo Profundo", "pro": true},
	{"id": "thrax", "n": "Thrax-9", "sp": ["oss"], "arq": ["enxame", "mineradores"], "skill": 9, "r": 1780, "city": "Colmeia de Kherra", "pro": true},
	{"id": "yuna", "n": "Yuna Hart", "sp": ["hum"], "arq": ["capitaes", "guarda"], "skill": 9, "r": 1760, "city": "Nexo", "pro": true},
	{"id": "quill", "n": "Oráculo Quill", "sp": ["vae"], "arq": ["visao", "prisma"], "skill": 9, "r": 1720, "city": "Cristália", "pro": true},
	{"id": "barao", "n": "Barão do Lodo", "sp": ["mur"], "arq": ["veneno", "ladroes"], "skill": 8, "r": 1690, "city": "Brejo Profundo", "pro": true},
	{"id": "ignis", "n": "Ignis", "sp": ["pyr", "nhu"], "arq": ["furia", "eclipse"], "skill": 7, "r": 1520, "city": "Porto Âmbar", "pro": true},
	{"id": "velamina", "n": "Velâmina", "sp": ["nhu", "mur"], "arq": ["ilusao", "silencio"], "skill": 8, "r": 1500, "city": "Porto Âmbar", "pro": true},
	{"id": "mara", "n": "Mara", "sp": ["hum", "mur"], "arq": ["mercadores", "ladroes"], "skill": 8, "r": 1450, "city": "Porto Âmbar", "pro": false},
	{"id": "kessa", "n": "Kessa", "sp": ["vae", "pyr"], "arq": ["prisma", "furia"], "skill": 5, "r": 1080, "city": "Porto Âmbar", "pro": false},
	{"id": "gulo", "n": "Gulo", "sp": ["mur", "nhu"], "arq": ["ladroes", "veneno"], "skill": 6, "r": 1160, "city": "Porto Âmbar", "pro": false},
	{"id": "tokra", "n": "Tok-Ra", "sp": ["oss", "mur"], "arq": ["enxame", "mineradores"], "skill": 6, "r": 1190, "city": "Porto Âmbar", "pro": false},
	{"id": "doran", "n": "Capitão Doran", "sp": ["hum", "vae"], "arq": ["guarda", "prisma"], "skill": 9, "r": 1640, "city": "Porto Âmbar", "pro": false},
]
const CHAMPIONS := [[1, "Seraphel", "Vael · Espelhos"], [3, "Grux, o Mercador", "Murk · Ladrões"], [7, "Rainha Kherra", "Ossari · Enxame"],
	[8, "Rainha Kherra", "Ossari · Enxame"], [9, "Rainha Kherra", "Ossari · Enxame"], [12, "Ignar", "Pyrr · Forja"], [15, "Aurelion Voss", "Humanos · Capitães"],
	[18, "Nyx'thal", "Nhul · Silêncio"], [22, "Capitão Doran", "Humanos · Guarda"], [24, "Selene Varr", "Vael e Nhul · Eclipse de Cristal"]]

var data := {}   # saved in G.save.world

func setup(saved) -> void:
	if saved is Dictionary and saved.has("players"):
		data = saved
		return
	var rng = RandomNumberGenerator.new()
	rng.seed = 2024
	var players: Array = []
	for f in FAMOUS:
		var p = f.duplicate(true)
		p.w = 0
		p.l = 0
		p.titles = []
		players.append(p)
	var used = {}
	for f in FAMOUS:
		used[f.n] = true
	while players.size() < 120:
		var s: String = G.ORDER[rng.randi() % 6]
		var syl: Array = SYL[s]
		var name: String = syl[0][rng.randi() % syl[0].size()] + syl[1][rng.randi() % syl[1].size()]
		if used.has(name):
			continue
		used[name] = true
		var sp: Array = [s]
		if rng.randf() < 0.5:
			var s2: String = G.ORDER[rng.randi() % 6]
			if s2 != s:
				sp.append(s2)
		var arqs: Array = ARQS[s].duplicate()
		arqs.shuffle()
		var skill = clampi(int(rng.randfn(5.0, 1.8)), 1, 9)
		var pro = skill >= 8 and rng.randf() < 0.6
		var city: String = HOME[s] if rng.randf() < 0.7 else CITIES[rng.randi() % CITIES.size()]
		if players.size() < 40:
			city = "Porto Âmbar"
		players.append({"id": "npc%d" % players.size(), "n": name, "sp": sp, "arq": arqs.slice(0, 2), "skill": skill,
			"r": int(900 + skill * 70 + rng.randf_range(-60, 60)) + (150 if pro else 0), "city": city, "pro": pro, "w": 0, "l": 0, "titles": []})
	data = {"day": 1, "players": players, "news": [], "me": {"r": 1000, "w": 0, "l": 0, "titles": []}, "champions": CHAMPIONS.duplicate(true), "turn": 0}
	news("Bem-vindo a Porto Âmbar! A temporada do ano 24 começou. Selene Varr defende o título mundial.")
	news("Ranking: Kaelos chega a %d pontos e ameaça a campeã." % 1860)

func save() -> Dictionary:
	return data

# ---------------------------------------------------------------- calendar
func day() -> int:
	return data.day

func season_name() -> String:
	return ["Estação da Brasa", "Estação das Marés", "Estação do Âmbar", "Estação do Eclipse"][((data.day - 1) / 28) % 4]

func year() -> int:
	return 24 + (data.day - 1) / 112

func weekday() -> int:
	return (data.day - 1) % 7   # 6 = Copa do Porto day

func date_text() -> String:
	var names = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
	return "%s · dia %d · %s · ano %d" % [names[weekday()], ((data.day - 1) % 28) + 1, season_name(), year()]

## Time passes as you play: three duels make a day.
func tick() -> void:
	data.turn = int(data.get("turn", 0)) + 1
	if data.turn >= 3:
		data.turn = 0
		next_day()

func next_day() -> void:
	_simulate_day()
	data.day += 1
	if weekday() == 6:
		news("Hoje é dia da Copa do Porto! Inscrições na cantina para quem estiver no ranking Prata ou acima.")
	if data.day % 28 == 1:
		_season_end()

# ---------------------------------------------------------------- ranking
func tier(r: int) -> Array:
	for t in TIERS:
		if r >= t[0]:
			return t
	return TIERS[-1]

func ranking() -> Array:
	var list: Array = data.players.duplicate()
	list.append({"id": "me", "n": "Você", "r": data.me.r, "w": data.me.w, "l": data.me.l, "sp": G.deck_species(G.player_deck()),
		"arq": [], "city": "Porto Âmbar", "pro": false, "me": true})
	list.sort_custom(func(a, b): return a.r > b.r)
	return list

func my_rank() -> int:
	var list = ranking()
	for i in list.size():
		if list[i].get("me", false):
			return i + 1
	return list.size()

func find(id: String) -> Dictionary:
	for p in data.players:
		if p.id == id:
			return p
	return {}

static func expected(ra: float, rb: float) -> float:
	return 1.0 / (1.0 + pow(10.0, (rb - ra) / 400.0))

## A real duel you played: both ratings move like chess Elo.
func record_duel(opp_id: String, won: bool) -> int:
	var o = find(opp_id)
	var orating = o.get("r", 1100)
	var e = expected(data.me.r, orating)
	var delta = int(round(32 * ((1.0 if won else 0.0) - e)))
	data.me.r += delta
	if won:
		data.me.w += 1
	else:
		data.me.l += 1
	if not o.is_empty():
		o.r -= delta
		if won:
			o.l += 1
		else:
			o.w += 1
	return delta

# ---------------------------------------------------------------- the world plays without you
func _p_win(a: Dictionary, b: Dictionary) -> float:
	# rating plus a little hunting-circle luck: a species that hunts the other's main species has an edge
	var e = expected(a.r + a.skill * 8, b.r + b.skill * 8)
	if G.dominates(a.sp[0], b.sp[0]):
		e += 0.06
	elif G.dominates(b.sp[0], a.sp[0]):
		e -= 0.06
	return clampf(e, 0.05, 0.95)

func _simulate_day() -> void:
	var rng = RandomNumberGenerator.new()
	rng.seed = data.day * 7919
	var ps: Array = data.players
	var upset = null
	for k in 90:
		var a: Dictionary = ps[rng.randi() % ps.size()]
		var b: Dictionary = ps[rng.randi() % ps.size()]
		if a == b:
			continue
		# people mostly play in their own city
		if a.city != b.city and rng.randf() < 0.7:
			continue
		var pa = _p_win(a, b)
		var a_won = rng.randf() < pa
		var e = expected(a.r, b.r)
		var d = int(round(24 * ((1.0 if a_won else 0.0) - e)))
		a.r += d
		b.r -= d
		if a_won:
			a.w += 1
			b.l += 1
		else:
			a.l += 1
			b.w += 1
		if (a_won and pa < 0.25) or (not a_won and pa > 0.75):
			upset = [a if a_won else b, b if a_won else a]
	if upset:
		news("Zebra! %s (%s) venceu %s (%s) na mesa de %s." % [upset[0].n, tier(upset[0].r)[1], upset[1].n, tier(upset[1].r)[1], upset[0].city])
	# losing players rethink their decks; the metagame drifts
	for p in ps:
		var games = p.w + p.l
		if games >= 8 and float(p.l) / games > 0.62 and rng.randf() < 0.3:
			var old: String = p.arq[0]
			var opts: Array = ARQS[p.sp[0]].filter(func(x): return not p.arq.has(x))
			if opts.size() > 0:
				p.arq[0] = opts[rng.randi() % opts.size()]
				p.w = 0
				p.l = 0
				if p.pro or not p.id.begins_with("npc"):
					news("%s trocou o baralho: deixou %s e agora joga %s." % [p.n, ARQ_NAME[old], ARQ_NAME[p.arq[0]]])
	if weekday() == 6:
		_copa_do_porto(rng)

## Every Sunday: the Copa do Porto, an 8-player knockout among Porto Âmbar's best (you play it yourself if
## you enter; otherwise it is played without you).
func _copa_do_porto(rng: RandomNumberGenerator) -> void:
	var local: Array = data.players.filter(func(p): return p.city == "Porto Âmbar")
	local.sort_custom(func(a, b): return a.r > b.r)
	var field: Array = local.slice(0, 8)
	field.shuffle()
	while field.size() > 1:
		var nxt: Array = []
		for i in range(0, field.size(), 2):
			var a = field[i]
			var b = field[i + 1]
			nxt.append(a if rng.randf() < _p_win(a, b) else b)
		field = nxt
	var champ = field[0]
	champ.titles.append("Copa do Porto · dia %d" % data.day)
	champ.r += 15
	news("%s venceu a Copa do Porto e ganhou 15 pontos no ranking!" % champ.n)

func _season_end() -> void:
	var top = ranking().filter(func(p): return not p.get("me", false))
	news("Fim de estação: %s termina em 1º lugar no ranking mundial com %d pontos." % [top[0].n, top[0].r])
	if data.day % 112 == 1:
		# a new year: the World Championship among the top 8
		var field: Array = top.slice(0, 8)
		var rng = RandomNumberGenerator.new()
		rng.seed = data.day
		while field.size() > 1:
			var nxt: Array = []
			for i in range(0, field.size(), 2):
				nxt.append(field[i] if rng.randf() < _p_win(field[i], field[i + 1]) else field[i + 1])
			field = nxt
		var c = field[0]
		data.champions.append([year() - 1, c.n, "%s · %s" % [G.SP[c.sp[0]].n, ARQ_NAME.get(c.arq[0], "")]])
		news("CAMPEONATO MUNDIAL: %s é o novo campeão mundial do ano %d!" % [c.n, year() - 1])

# ---------------------------------------------------------------- Gazeta
func news(t: String) -> void:
	data.news.push_front({"day": data.get("day", 1), "t": t})
	if data.news.size() > 40:
		data.news.resize(40)

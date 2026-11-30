extends Node
## Balance check: plays many headless matches between simple strategies and the real AI.
const Rules := preload("res://scripts/rules.gd")
var total_rounds = 0

func _pick(R, i: int, mode: String, known: Dictionary) -> String:
	var h: Array = R.players[i].hand
	match mode:
		"maior":
			var b = h[0]
			for id in h:
				if G.by_id[id].f > G.by_id[b].f:
					b = id
			return b
		"aleatorio":
			return h[randi() % h.size()]
		_:
			return R.ai_pick(i, known)

func match_once(modes: Array, decks: Array) -> Array:
	var R = Rules.new()
	var pl: Array = []
	for k in modes.size():
		pl.append({"name": str(k), "deck": G.deck_of(decks[k]), "sp": decks[k]})
	R.setup(pl)
	var rounds = 0
	while R.game_over().is_empty() and rounds < 60:
		var plays: Array = []
		plays.resize(modes.size())
		var known = {}
		for i in R.turn_order():
			plays[i] = _pick(R, i, modes[i], known)
			known[i] = plays[i]
		var out = R.resolve(plays)
		if out.winner >= 0:
			var opts = R.relic_options(out)
			if opts.size() > 0:
				R.set_relic(out.winner, R.ai_relic(out.winner, opts))
		rounds += 1
	total_rounds += rounds
	return R.game_over()

func _ready() -> void:
	randomize()
	var tests = [
		[["maior", "ia"], [["hum", "vae"], ["vae", "pyr"]], "Maior sempre (você) x IA (Kessa)"],
		[["ia", "maior"], [["hum", "vae"], ["vae", "pyr"]], "IA (você) x Maior sempre (Kessa)"],
		[["ia", "ia"], [["hum", "vae"], ["vae", "pyr"]], "IA x IA (seu baralho x Kessa)"],
		[["aleatorio", "ia"], [["hum", "vae"], ["vae", "pyr"]], "Aleatório x IA"],
		[["maior", "ia", "ia", "ia"], [["hum", "vae"], ["mur", "nhu"], ["oss", "mur"], ["pyr", "nhu"]], "Maior sempre x 3 IA (mesa de 4)"],
		[["ia", "ia", "ia", "ia"], [["hum", "vae"], ["mur", "nhu"], ["oss", "mur"], ["pyr", "nhu"]], "4 IA (mesa de 4)"],
	]
	for t in tests:
		var wins = []
		wins.resize(t[0].size())
		wins.fill(0)
		var ties = 0
		var N = 400
		total_rounds = 0
		for k in N:
			var w = match_once(t[0], t[1])
			if w.size() == 1:
				wins[w[0]] += 1
			else:
				ties += 1
		var pct = wins.map(func(x): return "%d%%" % round(100.0 * x / N))
		print("[sim] ", t[2], ": ", pct, " empates ", ties, " · rodadas por partida: ", "%.1f" % (float(total_rounds) / N))
	get_tree().quit()

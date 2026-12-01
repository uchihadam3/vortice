extends Node
## Balance check for the v3 engine: many headless matches between archetype decks and simple strategies.
const Rules := preload("res://scripts/rules.gd")
var total_rounds = 0

func play_match(defs: Array) -> Array:
	var R = Rules.new()
	var pl: Array = []
	for d in defs:
		pl.append({"name": d.name, "deck": G.deck_of(d.sp, d.arq), "sp": d.sp, "mode": d.get("mode", "ia"), "style": d.get("style", Rules.style_of(d.arq))})
	R.setup(pl)
	var rounds = 0
	while R.game_over().is_empty() and rounds < 60:
		R.start_round()
		var order = R.turn_order()
		var recs: Array = []
		recs.resize(pl.size())
		var known = {}
		for i in order:
			var rec
			match pl[i].mode:
				"maior":
					var opts: Array = R.players[i].hand.filter(func(x): return R.card(x).t == "ser" and R.can_pay(i, x))
					if opts.is_empty():
						rec = R.play_record(i, R.players[i].hand[0], true)
					else:
						opts.sort_custom(func(a, b): return R.card(a).f > R.card(b).f)
						rec = R.play_record(i, opts[0])
				"aleatorio":
					var opts2: Array = R.players[i].hand.filter(func(x): return R.card(x).t == "ser" and R.can_pay(i, x))
					rec = R.play_record(i, opts2[randi() % opts2.size()]) if opts2.size() > 0 else R.play_record(i, R.players[i].hand[0], true)
				_:
					rec = R.ai_pick(i, known)
			recs[i] = rec
			known[i] = rec
			if pl[i].mode == "ia" and rec.c != "":
				var sup = R.ai_support(i, 0 if rec.shadow else R.card(rec.c).c, rec.c)
				if sup != "":
					R.prepare(i, sup)
		for i in order:
			if pl[i].mode == "ia":
				var t = R.ai_trap(i, recs, order)
				if t != "":
					R.activate(i, t)
		var out = R.resolve(recs, order)
		if out.winner >= 0:
			var opts3 = R.relic_options(out)
			if opts3.size() > 0:
				R.set_relic(out.winner, R.ai_relic(out.winner, opts3))
		rounds += 1
	total_rounds += rounds
	return R.game_over()

func _ready() -> void:
	randomize()
	var ARQ = {"hum": ["guarda", "mercadores", "capitaes"], "vae": ["espelhos", "prisma", "visao"], "oss": ["enxame", "sacrificio", "mineradores"],
		"mur": ["veneno", "ladroes", "ecos"], "pyr": ["furia", "forja", "demolicao"], "nhu": ["eclipse", "ilusao", "silencio"]}
	var N = int(OS.get_environment("SIM_N")) if OS.get_environment("SIM_N") != "" else 120
	# strategies
	for t in [["maior", "ia"], ["aleatorio", "ia"], ["ia", "ia"]]:
		total_rounds = 0
		var wins = [0, 0]
		for k in N:
			var w = play_match([{"name": "A", "sp": ["hum", "vae"], "arq": ["guarda", "prisma"], "mode": t[0]}, {"name": "B", "sp": ["hum", "vae"], "arq": ["guarda", "prisma"], "mode": t[1]}])
			if w.size() == 1:
				wins[w[0]] += 1
		print("[sim] %s x %s (mesmo baralho): %d%% x %d%% · %.1f rodadas" % [t[0], t[1], 100 * wins[0] / N, 100 * wins[1] / N, float(total_rounds) / N])
	# every play style against a neutral AI with the same deck (does the style help its own deck?)
	for arq_pair in [["furia", "demolicao", "pyr"], ["veneno", "ladroes", "mur"], ["guarda", "prisma", "hum"], ["enxame", "mineradores", "oss"], ["espelhos", "visao", "vae"], ["silencio", "eclipse", "nhu"]]:
		var wins2 = [0, 0]
		for k in N / 2:
			var sp = [arq_pair[2]]
			var w2 = play_match([{"name": "estilo", "sp": sp, "arq": arq_pair.slice(0, 2)}, {"name": "neutro", "sp": sp, "arq": arq_pair.slice(0, 2), "style": ""}])
			if w2.size() == 1:
				wins2[w2[0]] += 1
		print("[sim] estilo %s (%s) x neutro: %d%% x %d%%" % [Rules.style_of(arq_pair), arq_pair[2], 200 * wins2[0] / N, 200 * wins2[1] / N])
	# each species (two of its archetypes) against every other
	var sps: Array = G.ORDER
	var score = {}
	for s in sps:
		score[s] = 0
	var games = 0
	for a in sps:
		for b in sps:
			if a >= b:
				continue
			var wa = 0
			for k in N / 4:
				var w = play_match([{"name": a, "sp": [a], "arq": ARQ[a]}, {"name": b, "sp": [b], "arq": ARQ[b]}])
				if w.size() == 1:
					if w[0] == 0:
						score[a] += 1
						wa += 1
					else:
						score[b] += 1
			games += N / 4
	for s in sps:
		print("[sim] espécie %s: %d%% de vitórias" % [s, 100 * score[s] / (games * 2 / sps.size())])
	get_tree().quit()

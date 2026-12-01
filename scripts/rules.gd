extends RefCounted
## Vórtice rules engine (v3) — pure logic, shared by the table, the AI and the balance simulator.
## See docs/DESIGN.md section 2. A round:
##   start_round() → prepare() support cards (secret) → play() Beings in turn order (open) →
##   evaluate() / resolve(): Entry → Traps → Strength effects → Hunt → Number → prize.
var players: Array = []   # {name, me, npc, deck[], hand[], field[], relics[], local, trap, crystals, sp[]}
var pot: Array = []       # [{p, c}] tied cards waiting in the Vórtice
var target = 15
var leader = 1            # who plays first (the last round's winner)
var rnd = 0
var crystal_bonus = 0     # tutorial: start with more crystals
const MAX_RELICS := 3
const MAX_TRAPS := 2      # Táticas set face down, waiting to be activated
const MAX_HAND := 7

func setup(list: Array) -> void:
	players = list
	target = 15 if players.size() == 2 else 18
	pot = []
	rnd = 0
	leader = 1
	for p in players:
		p.deck.shuffle()
		p.hand = []
		p.field = []
		p.relics = []
		p.local = ""
		p.trap = ""
		p.traps = []
		p.crystals = 0
		for i in 5:
			draw(p)

func card(id: String) -> Dictionary:
	return G.by_id[id]

func draw(p: Dictionary) -> String:
	if p.deck.size() > 0 and p.hand.size() < MAX_HAND:
		var c: String = p.deck.pop_back()
		p.hand.append(c)
		return c
	return ""

func score(p: Dictionary) -> int:
	return p.field.size()

static func kws(c: Dictionary) -> Array:
	return c.get("kw", [])

static func kw_val(list: Array, name: String, idx := 1, default := 0) -> int:
	for k in list:
		var parts: PackedStringArray = k.split(":")
		if parts[0] == name:
			return int(parts[idx]) if parts.size() > idx else 1
	return default

static func kw_str(list: Array, name: String, idx := 1) -> String:
	for k in list:
		var parts: PackedStringArray = k.split(":")
		if parts[0] == name and parts.size() > idx:
			return parts[idx]
	return ""

static func has_kw(list: Array, name: String) -> bool:
	for k in list:
		if k == name or k.begins_with(name + ":"):
			return true
	return false

func relic_kws(p: int) -> Array:
	var out: Array = []
	for id in players[p].relics:
		out.append_array(kws(card(id)))
	return out

func has_relic(p: int, name: String) -> String:
	for id in players[p].relics:
		if has_kw(kws(card(id)), name):
			return id
	return ""

static func is_relic_card(id: String) -> bool:
	var c: Dictionary = G.by_id[id]
	if c.t == "artefato":
		return true
	if c.t != "ser":
		return false
	for k in c.get("kw", []):
		if G.KW.get(k.split(":")[0], {}).get("relic", false):
			return true
	return false

## ---------------------------------------------------------------- round flow
func start_round() -> void:
	rnd += 1
	for i in players.size():
		var p: Dictionary = players[i]
		if rnd > 1:
			draw(p)
		var tempo = 0
		for id in p.relics:
			if has_kw(kws(card(id)), "tempo"):
				tempo += 1
		p.crystals = min(7, rnd + 1 + crystal_bonus) + tempo
		p.trap = ""

func turn_order() -> Array:
	var n = players.size()
	var order: Array = []
	for k in n:
		order.append((leader + k) % n)
	var last: Array = order.filter(func(p): return has_relic(p, "vigia") != "")
	var first: Array = order.filter(func(p): return has_relic(p, "vigia") == "")
	return first + last

func can_pay(p: int, id: String) -> bool:
	return card(id).c <= players[p].crystals

## Support card set in the secret preparation: Tática (trap), Artefato (relic now) or Local.
func prepare(p: int, id: String) -> Dictionary:
	var pl: Dictionary = players[p]
	var c: Dictionary = card(id)
	pl.hand.erase(id)
	pl.crystals -= c.c
	var res = {"p": p, "c": id, "t": c.t, "dropped": ""}
	match c.t:
		"tatica":
			pl.traps.append(id)
		"artefato":
			if pl.relics.size() >= MAX_RELICS:
				res.dropped = pl.relics.pop_front()
				pl.field.append(res.dropped)
			pl.relics.append(id)
		"local":
			pl.local = id
	return res

## A Being played face up; returns the play record. Sombra = any card face down, strength 0.
func play_record(p: int, id: String, shadow := false) -> Dictionary:
	var pl: Dictionary = players[p]
	var c: Dictionary = card(id)
	var rec = {"p": p, "c": id, "shadow": shadow, "boost": 0, "sac": ""}
	if shadow:
		return rec
	var left = pl.crystals - c.c
	# Despertar: pay extra crystals for extra strength, when affordable
	var dz = kw_str(kws(c), "despertar", 1)
	if dz != "" and left >= int(dz):
		rec.boost += kw_val(kws(c), "despertar", 2)
		left -= int(dz)
	# Sacrifício: throw away the weakest other card in hand
	if has_kw(kws(c), "sacrificio"):
		var others: Array = pl.hand.filter(func(x): return x != id)
		if others.size() > 1:
			others.sort_custom(func(a, b): return _value(a) < _value(b))
			rec.sac = others[0]
			rec.boost += kw_val(kws(c), "sacrificio")
	return rec

func commit_play(rec: Dictionary) -> void:
	if rec.c == "":
		return
	var pl: Dictionary = players[rec.p]
	pl.hand.erase(rec.c)
	if not rec.shadow:
		pl.crystals -= card(rec.c).c
	if rec.sac != "":
		pl.hand.erase(rec.sac)

func _value(id: String) -> float:
	var c: Dictionary = card(id)
	return c.f + c.c * 0.5 + (2.0 if c.t != "ser" else 0.0)

func opposite(s: String) -> String:
	var i: int = G.ORDER.find(s)
	return G.ORDER[(i + 3) % 6] if i >= 0 else ""

## ---------------------------------------------------------------- evaluation (pure)
## recs: play record per player (same order as players). Returns rows and ordered steps for the table.
func evaluate(recs: Array, order: Array = []) -> Dictionary:
	var n = recs.size()
	if order.is_empty():
		order = range(n)
	var rows: Array = []
	for i in n:
		var r: Dictionary = recs[i]
		var c: Dictionary = card(r.c) if r.c != "" else {"s": "", "f": 0, "kw": []}
		var row = {"p": i, "c": r.c, "shadow": r.shadow, "s": "" if r.shadow else c.s,
			"f": 0 if r.shadow else c.f + r.boost, "kw": [] if r.shadow else kws(c).duplicate(),
			"out": false, "first": order[0] == i, "last": order[order.size() - 1] == i}
		rows.append(row)
	var steps: Array = []
	# --- traps reveal and lend their keywords to their owner's card
	var no_relics = false
	for i in n:
		var tid: String = players[i].trap
		if tid == "":
			continue
		var tk: Array = kws(card(tid))
		steps.append({"k": "trap", "p": i, "src": tid})
		for k in tk:
			if k == "anula_reliquias":
				no_relics = true
			elif not rows[i].shadow:
				rows[i].kw.append(k)
	# --- silence: a card with Silêncio switches off the keywords of every other card
	var silencers: Array = rows.filter(func(r): return has_kw(r.kw, "silencio"))
	if silencers.size() > 0:
		for r in rows:
			if not silencers.has(r):
				r.kw = []
		steps.append({"k": "fx", "p": silencers[0].p, "src": silencers[0].c, "kind": "silencio", "changes": []})
	var relics: Array = []
	for i in n:
		relics.append([] if no_relics else relic_kws(i))
	var local_kw: Array = []
	for i in n:
		if players[i].local != "":
			local_kw.append_array(kws(card(players[i].local)))
	var scores: Array = players.map(func(p): return score(p))
	var best_score = scores.max()
	# --- strength effects, in a fixed readable order
	for r in rows:
		if r.shadow:
			continue
		var add = func(v: int, kind: String, src: String, who: int):
			if v != 0:
				steps.append({"k": "fx", "p": who, "src": src, "kind": kind, "changes": [{"p": r.p, "from": r.f, "to": r.f + v}]})
				r.f += v
		for rid in ([] if no_relics else players[r.p].relics):
			var rk: Array = kws(card(rid))
			if kw_str(rk, "bencao") == r.s:
				add.call(kw_val(rk, "bencao", 2), "bencao", rid, r.p)
		if has_kw(local_kw, "local_forca") and card(r.c).c >= 4:
			add.call(2, "local", "", r.p)
		var same = pot.filter(func(pc): return card(pc.c).s == r.s).size()
		if same > 0:
			add.call(same * (1 + kw_val(r.kw, "ressonancia")), "vortice", "", r.p)
		if has_kw(r.kw, "enxame"):
			var cnt = players[r.p].relics.filter(func(x): return card(x).s == r.s).size()
			add.call(cnt * kw_val(r.kw, "enxame"), "enxame", r.c, r.p)
		if has_kw(r.kw, "furia") and scores[r.p] < best_score:
			add.call(kw_val(r.kw, "furia"), "furia", r.c, r.p)
		if has_kw(r.kw, "iniciativa") and r.first:
			add.call(kw_val(r.kw, "iniciativa"), "iniciativa", r.c, r.p)
		if has_kw(r.kw, "emboscada") and r.last:
			add.call(kw_val(r.kw, "emboscada"), "emboscada", r.c, r.p)
		if has_kw(r.kw, "vinculo"):
			var vs = kw_str(r.kw, "vinculo")
			if rows.filter(func(o): return o != r and o.s == vs).size() > 0:
				add.call(kw_val(r.kw, "vinculo", 2), "vinculo", r.c, r.p)
		if has_kw(r.kw, "forca"):
			add.call(kw_val(r.kw, "forca"), "reforco", players[r.p].trap, r.p)
	var top = 0
	for r in rows:
		top = max(top, r.f)
	for r in rows:
		if has_kw(r.kw, "espelho") and r.f < top and not r.shadow:
			steps.append({"k": "fx", "p": r.p, "src": r.c, "kind": "espelho", "changes": [{"p": r.p, "from": r.f, "to": top}]})
			r.f = top
	var extra_poison = 2 if has_kw(local_kw, "local_veneno") else 0
	for r in rows:
		if has_kw(r.kw, "veneno"):
			var best = null
			for o in rows:
				if o.p != r.p and not o.shadow and (best == null or o.f > best.f):
					best = o
			if best != null:
				var v = kw_val(r.kw, "veneno") + extra_poison
				steps.append({"k": "fx", "p": r.p, "src": r.c, "kind": "veneno", "changes": [{"p": best.p, "from": best.f, "to": best.f - v}]})
				best.f -= v
	for r in rows:
		if has_kw(r.kw, "aura"):
			var ch: Array = []
			for o in rows:
				if o.p != r.p and not o.shadow:
					var v = kw_val(r.kw, "aura") + extra_poison
					ch.append({"p": o.p, "from": o.f, "to": o.f - v})
					o.f -= v
			steps.append({"k": "fx", "p": r.p, "src": r.c, "kind": "aura", "changes": ch})
	# --- hunt
	var truce = rows.filter(func(r): return has_kw(r.kw, "tregua")).size() > 0
	var hunt = {"k": "hunt", "pairs": [], "blocked": [], "out": [], "cycle": false, "truce": truce}
	if not truce:
		for a in rows:
			if a.shadow:
				continue
			for b in rows:
				if a == b or b.shadow:
					continue
				var hunts = G.dominates(a.s, b.s) or (has_kw(a.kw, "predador") and opposite(a.s) == b.s)
				if not hunts:
					continue
				var why = ""
				if has_kw(b.kw, "furtiva"):
					why = "furtiva"
				elif kw_str(b.kw, "camuflagem") == a.s:
					why = "camuflagem"
				elif kw_str(relics[b.p], "guardiao") == b.s:
					why = "guardiao"
				elif has_kw(b.kw, "protege"):
					why = "refugio"
				if why != "":
					hunt.blocked.append({"a": a.p, "b": b.p, "why": why, "src": has_relic(b.p, "guardiao") if why == "guardiao" else ""})
					continue
				hunt.pairs.append({"a": a.p, "b": b.p})
				if not hunt.out.has(b.p):
					hunt.out.append(b.p)
				if has_kw(b.kw, "contracaca") and not hunt.out.has(a.p):
					hunt.out.append(a.p)
					hunt.pairs.append({"a": b.p, "b": a.p, "counter": true})
		if hunt.out.size() == n:
			hunt.cycle = true
			hunt.out = []
	for r in rows:
		r.out = hunt.out.has(r.p)
	steps.append(hunt)
	# --- number
	var eclipse = -1
	for r in rows:
		if has_kw(r.kw, "eclipse"):
			eclipse = r.p
	if has_kw(local_kw, "eclipse") and eclipse < 0:
		eclipse = -2
	var alive: Array = rows.filter(func(r): return not r.out)
	var key: int = alive[0].f
	for r in alive:
		key = min(key, r.f) if eclipse != -1 else max(key, r.f)
	var tops: Array = alive.filter(func(r): return r.f == key)
	var shield = -1
	if tops.size() > 1:
		var sh: Array = tops.filter(func(r): return has_kw(r.kw, "escudo"))
		if sh.size() == 1:
			tops = sh
			shield = sh[0].p
	var winner = tops[0].p if tops.size() == 1 else -1
	var tie: Array = []
	if winner < 0:
		for r in tops:
			tie.append(r.p)
	steps.append({"k": "num", "alive": alive.map(func(r): return r.p), "eclipse": eclipse, "winner": winner, "tie": tie, "shield": shield})
	return {"rows": rows, "steps": steps, "winner": winner, "tie": tie}

## ---------------------------------------------------------------- resolution (changes the game)
func resolve(recs: Array, order: Array) -> Dictionary:
	var out = evaluate(recs, order)
	out.merge({"won": [], "returned": [], "reborn": [], "drawn": [], "pot_taken": [], "flipped_down": [], "to_pot": [], "stolen": [], "extra": []})
	for r in recs:
		commit_play(r)
	var w: int = out.winner
	var rows: Array = out.rows
	for i in players.size():
		var kw: Array = rows[i].kw
		var lost = i != w and not out.tie.has(i)
		if lost and has_kw(kw, "eco"):
			players[i].hand.append(recs[i].c)
			out.returned.append(i)
		elif lost and has_kw(kw, "renascer"):
			players[i].deck.push_front(recs[i].c)
			out.reborn.append(i)
		elif w >= 0 and recs[i].c != "":
			players[w].field.append(recs[i].c)
			out.won.append({"p": i, "c": recs[i].c})
		elif out.tie.has(i) and recs[i].c != "":
			pot.append({"p": i, "c": recs[i].c})
			out.to_pot.append(i)
	if w >= 0:
		leader = w
		var wp: Dictionary = players[w]
		for pc in pot:
			wp.field.append(pc.c)
			out.pot_taken.append(pc)
		pot = []
		var wk: Array = rows[w].kw
		var draws = kw_val(wk, "saque")
		if has_relic(w, "fortuna") != "":
			draws += 1
		for i in players.size():
			if players[i].local != "" and has_kw(kws(card(players[i].local)), "local_saque"):
				draws += 1
				break
		for k in draws:
			var d = draw(wp)
			if d != "":
				out.drawn.append({"p": w, "c": d, "why": "saque"})
		if has_kw(wk, "roubo"):
			var victim = _leader_rival(w)
			if victim >= 0 and players[victim].field.size() > 0:
				var st: String = players[victim].field.pop_back()
				wp.field.append(st)
				out.stolen.append({"p": victim, "c": st})
		if has_kw(wk, "derrubar"):
			var victim2 = -1
			for j in players.size():
				if j != w and players[j].relics.size() > 0 and (victim2 < 0 or players[j].relics.size() > players[victim2].relics.size()):
					victim2 = j
			if victim2 >= 0:
				var gone: String = players[victim2].relics.pop_back()
				players[victim2].field.append(gone)
				out.flipped_down.append({"p": victim2, "c": gone})
		if has_kw(wk, "ponto_extra") and wp.deck.size() > 0:
			var e: String = wp.deck.pop_back()
			wp.field.append(e)
			out.extra.append(e)
	# the Tática of each player is spent
	for i in players.size():
		players[i].trap = ""
	return out

## ---------------------------------------------------------------- traps (Táticas)
## Which of player i's face-down Táticas can be activated now: their condition must be true on the table as it
## stands with every Being revealed and no trap active yet.
func trap_options(recs: Array, order: Array, i: int) -> Array:
	var pl: Dictionary = players[i]
	if pl.traps.is_empty() or recs[i].shadow:
		return []
	var saved: Array = players.map(func(p): return p.trap)
	for p in players:
		p.trap = ""
	var ev = evaluate(recs, order)
	for k in players.size():
		players[k].trap = saved[k]
	var out: Array = []
	for id in pl.traps:
		if not out.has(id) and _cond(card(id).get("quando", ""), i, ev, recs, order):
			out.append(id)
	return out

func _cond(q: String, i: int, ev: Dictionary, recs: Array, order: Array) -> bool:
	var hunt: Dictionary = ev.steps.filter(func(st): return st.k == "hunt")[0]
	var my_s: String = ev.rows[i].s
	match q:
		"cacada":
			return hunt.pairs.any(func(pr): return pr.b == i)
		"perdendo":
			return ev.winner != i and not ev.tie.has(i)
		"vencendo":
			return ev.winner == i
		"empate":
			return ev.tie.has(i)
		"reliquia":
			return range(players.size()).any(func(j): return j != i and players[j].relics.size() > 0)
		"ultimo":
			return order[order.size() - 1] == i
		"palavras":
			return ev.rows.any(func(r): return r.p != i and not r.shadow and r.kw.size() > 0)
		"oposta":
			return ev.rows.any(func(r): return r.p != i and not r.shadow and r.s == opposite(my_s))
	return false

func activate(i: int, id: String) -> void:
	players[i].traps.erase(id)
	players[i].trap = id

## The AI springs a trap when it turns the round in its favour (or adds to a round it already wins).
func ai_trap(i: int, recs: Array, order: Array) -> String:
	var opts = trap_options(recs, order, i)
	if opts.is_empty():
		return ""
	var base = evaluate(recs, order)
	var base_v = 1.0 if base.winner == i else (0.4 if base.tie.has(i) else 0.0)
	var best = ""
	var bv = 0.05 + _style(i).trap
	for id in opts:
		players[i].trap = id
		var ev = evaluate(recs, order)
		players[i].trap = ""
		var v = (1.0 if ev.winner == i else (0.4 if ev.tie.has(i) else 0.0)) - base_v
		var k: Array = kws(card(id))
		if base.winner == i and (has_kw(k, "saque") or has_kw(k, "ponto_extra") or has_kw(k, "derrubar")):
			v += 0.3
		if v > bv:
			bv = v
			best = id
	return best

func _leader_rival(w: int) -> int:
	var v = -1
	for j in players.size():
		if j != w and (v < 0 or score(players[j]) > score(players[v])):
			v = j
	return v

func relic_options(out: Dictionary) -> Array:
	var opts: Array = []
	var all: Array = out.won.map(func(x): return x.c) + out.pot_taken.map(func(x): return x.c)
	for id in all:
		if is_relic_card(id) and card(id).t == "ser" and not opts.has(id) and not players[out.winner].relics.has(id):
			opts.append(id)
	return opts

func set_relic(p: int, id: String) -> String:
	var pl: Dictionary = players[p]
	var dropped = ""
	if pl.relics.size() >= MAX_RELICS:
		dropped = pl.relics.pop_front()
	pl.field.erase(id)
	pl.relics.append(id)
	if dropped != "":
		pl.field.append(dropped)
	return dropped

func game_over() -> Array:
	var best = 0
	for p in players:
		best = max(best, score(p) + p.relics.size())
	var stuck = false
	for p in players:
		if p.hand.size() == 0 and p.deck.size() == 0:
			stuck = true
	if best >= target or stuck:
		var w: Array = []
		for i in players.size():
			if score(players[i]) + players[i].relics.size() == best:
				w.append(i)
		return w
	return []

func total(p: int) -> int:
	return score(players[p]) + players[p].relics.size()

## ---------------------------------------------------------------- AI
## Each archetype plays in its own style. rate: how much winning this round matters; thrift: how much it
## saves strong/expensive cards; dump: below this chance it throws a weak card away; kw: keywords it loves;
## trap: how eager it is to spring Táticas; support: which support type it prefers.
const STYLES := {
	"agressivo": {"rate": 1.35, "thrift": 0.5, "dump": 0.15, "trap": 0.0, "kw": {"furia": 1.2, "derrubar": 0.9, "iniciativa": 0.7, "sacrificio": 0.6}, "support": "tatica"},
	"controle": {"rate": 1.0, "thrift": 1.1, "dump": 0.3, "trap": -0.1, "kw": {"veneno": 1.0, "aura": 1.0, "silencio": 1.2, "eclipse": 1.0}, "support": "tatica"},
	"defesa": {"rate": 1.0, "thrift": 1.1, "dump": 0.3, "trap": 0.0, "kw": {"escudo": 0.9, "guardiao": 1.2, "protege": 0.8, "tregua": 0.6}, "support": "artefato"},
	"vantagem": {"rate": 1.0, "thrift": 1.0, "dump": 0.25, "trap": 0.0, "kw": {"saque": 1.0, "roubo": 1.2, "fortuna": 1.0, "visao": 0.5}, "support": "local"},
	"crescimento": {"rate": 1.0, "thrift": 0.9, "dump": 0.3, "trap": 0.0, "kw": {"enxame": 1.2, "bencao": 1.0, "ressonancia": 0.8, "tributo": 0.6}, "support": "artefato"},
	"truques": {"rate": 1.1, "thrift": 1.0, "dump": 0.25, "trap": -0.05, "kw": {"espelho": 1.2, "visao": 0.8, "disfarce": 0.8, "emboscada": 0.8, "eco": 0.6}, "support": "tatica"},
}
const ARQ_STYLE := {"furia": "agressivo", "demolicao": "agressivo", "forja": "agressivo", "sacrificio": "agressivo",
	"veneno": "controle", "silencio": "controle", "eclipse": "controle",
	"guarda": "defesa", "prisma": "defesa", "capitaes": "defesa",
	"mercadores": "vantagem", "ladroes": "vantagem", "ecos": "vantagem",
	"enxame": "crescimento", "mineradores": "crescimento",
	"espelhos": "truques", "visao": "truques", "ilusao": "truques"}

static func style_of(arq: Array) -> String:
	return ARQ_STYLE.get(arq[0], "") if arq.size() > 0 else ""

func _style(i: int) -> Dictionary:
	return STYLES.get(players[i].get("style", ""), {"rate": 1.0, "thrift": 1.0, "dump": 0.25, "trap": 0.0, "kw": {}, "support": ""})

func _kw_love(i: int, id: String) -> float:
	var love: Dictionary = _style(i).kw
	var v = 0.0
	for k in kws(card(id)):
		v += love.get(k.split(":")[0], 0.0)
	return v

## Picks the Being to play: estimates how often each affordable card would win against what the others
## might still play (known plays are fixed), prefers cheap winners and dumps a weak card when a round looks lost.
func ai_pick(i: int, known := {}, skill := 6) -> Dictionary:
	var p: Dictionary = players[i]
	var options: Array = p.hand.filter(func(x): return card(x).t == "ser" and can_pay(i, x))
	if p.hand.is_empty():
		return {"p": i, "c": "", "shadow": true, "boost": 0, "sac": ""}
	if options.is_empty():
		var any: Array = p.hand.duplicate()
		any.sort_custom(func(a, b): return _value(a) < _value(b))
		return play_record(i, any[0], true)
	var pools: Array = []
	for j in players.size():
		var pool: Array = []
		if j != i and not known.has(j):
			pool = players[j].deck.filter(func(x): return card(x).t == "ser") + players[j].hand.filter(func(x): return card(x).t == "ser")
		pools.append(pool)
	var order = turn_order()
	var best = null
	var bv = -999.0
	var on_table = players.size() + pot.size()
	for id in options:
		var rec = play_record(i, id)
		var wins = 0.0
		var trials = 10 + skill
		for t in trials:
			var recs: Array = []
			for j in players.size():
				if j == i:
					recs.append(rec)
				elif known.has(j):
					recs.append(known[j])
				else:
					var pool: Array = pools[j]
					var pid = pool[randi() % pool.size()] if pool.size() > 0 else id
					recs.append({"p": j, "c": pid, "shadow": false, "boost": 0, "sac": ""})
			var ev = evaluate(recs, order)
			if ev.winner == i:
				wins += 1.0
			elif ev.tie.has(i):
				wins += 0.35
		var rate = wins / trials
		var c: Dictionary = card(id)
		var st: Dictionary = _style(i)
		var v = rate * (8.0 + on_table) * st.rate - (c.f * 0.25 + c.c * 0.2) * st.thrift + randf() * (12.0 - skill) * 0.3
		v += _kw_love(i, id) * 0.8 * rate
		if is_relic_card(id) and st != STYLES.get("defesa") and st != STYLES.get("crescimento"):
			v -= 0.6
		if rate < st.dump:
			v = 1.0 - c.f * 0.5 - c.c * 0.3 + randf()
		if v > bv:
			bv = v
			best = rec
	return best

## Support for the secret preparation: artefacts early, a trap that fits, or nothing.
func ai_support(i: int, spent := 0, played := "") -> String:
	var p: Dictionary = players[i]
	var spare = p.crystals - spent
	var best = ""
	var bv = 0.0
	for x in p.hand:
		var c: Dictionary = card(x)
		if c.t == "ser" or c.c > spare or x == played:
			continue
		if c.t == "tatica" and p.traps.size() >= MAX_TRAPS:
			continue
		var v = 0.0
		match c.t:
			"artefato":
				var bs = kw_str(kws(c), "bencao")
				v = 3.0 if p.relics.size() < MAX_RELICS else 0.5
				if bs != "":
					v += p.hand.filter(func(h): return card(h).s == bs).size() * 0.6
			"local":
				v = 1.5 if p.local == "" else 0.2
			"tatica":
				v = 1.2 + randf()
		if c.t == _style(i).support:
			v += 0.8
		if v > bv:
			bv = v
			best = x
	return best if bv > 1.0 and randf() < 0.8 else ""

func ai_relic(i: int, opts: Array) -> String:
	var best = ""
	var bv = -1.0
	for id in opts:
		var k: Array = kws(card(id))
		var v = 1.0
		var bs = kw_str(k, "bencao")
		var gs = kw_str(k, "guardiao")
		for sp in [bs, gs]:
			if sp != "":
				for h in players[i].hand + players[i].deck:
					if card(h).s == sp:
						v += 0.2
		if has_kw(k, "tempo") or has_kw(k, "vigia") or has_kw(k, "fortuna"):
			v += 2.0
		v += _kw_love(i, id)
		if v > bv:
			bv = v
			best = id
	return best

## A 30-card deck for an NPC: its species, its archetypes first, a sensible cost curve and some support cards.
static func build_deck(species: Array, archetypes: Array, size := 30, seed := 0) -> Array:
	var rng = RandomNumberGenerator.new()
	rng.seed = seed if seed != 0 else randi()
	var pool: Array = G.CARDS.filter(func(c): return c.t == "ser" and species.has(c.s))
	var rank = {}
	for c in pool:
		rank[c.id] = (3.0 if archetypes.has(c.get("arq", "")) else 0.0) + rng.randf() * 2.5 - c.c * 0.15
	pool.sort_custom(func(a, b): return rank[a.id] > rank[b.id])
	var deck: Array = []
	# a playable curve: at least 9 cheap Beings (cost 2 or less) first, then the best of the rest
	for pass_cheap in [true, false]:
		for c in pool:
			if (c.c <= 2) != pass_cheap and pass_cheap:
				continue
			var copies = 1 if c.r == "L" else (3 if c.c <= 2 else 2)
			copies -= deck.count(c.id)
			for k in copies:
				if deck.size() < (9 if pass_cheap else size - 6):
					deck.append(c.id)
	var support: Array = G.CARDS.filter(func(c): return c.t != "ser" and (c.t != "artefato" or R_species_ok(c, species)))
	support.shuffle()
	for c in support:
		if deck.size() >= size:
			break
		deck.append(c.id)
	while deck.size() < size and pool.size() > 0:
		deck.append(pool[rng.randi() % pool.size()].id)
	return deck

static func R_species_ok(c: Dictionary, species: Array) -> bool:
	var bs = kw_str(c.get("kw", []), "bencao")
	var gs = kw_str(c.get("kw", []), "guardiao")
	return (bs == "" or species.has(bs)) and (gs == "" or species.has(gs))

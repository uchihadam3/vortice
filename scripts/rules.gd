extends RefCounted
## Pure game rules of Vórtice: no visuals, so the table scene and tests share one source of truth.
var players: Array = []   # {name, npc, me, deck[], hand[], field[], trophies[], sp[]}
var pot: Array = []       # [{p, c}] cards left in the Vórtice after a tie
var target = 5

func setup(list: Array) -> void:
	players = list
	target = 5 if players.size() == 2 else 4
	pot = []
	for p in players:
		p.deck.shuffle()
		p.hand = []
		p.field = []
		p.trophies = []
		for i in 5:
			draw(p)

func draw(p: Dictionary) -> String:
	if p.deck.size() > 0:
		var c: String = p.deck.pop_back()
		p.hand.append(c)
		return c
	return ""

func score(p: Dictionary) -> int:
	return p.field.size() + p.trophies.size()

func card(id: String) -> Dictionary:
	return G.by_id[id]

func allies(p: Dictionary, c: Dictionary) -> int:
	var dip = false
	for f in p.field:
		if card(f).a == "dip":
			dip = true
	var n = 0
	for f in p.field:
		var fc = card(f)
		if dip or fc.s == c.s:
			n += 1
		if fc.a == "col" and c.s == "oss":
			n += 1
		if fc.a == "for" and c.s == "pyr":
			n += 2
	return n

## plays: Array of card ids, one per player (same order as players). Returns everything the table needs to animate.
func resolve(plays: Array) -> Dictionary:
	var out = {"rows": [], "winner": -1, "eclipse": false, "notes": [], "removed": [], "returned": [], "drawn": [], "pot_taken": []}
	var max_f = 0
	for id in plays:
		max_f = max(max_f, card(id).f)
	var lead = 0
	var low = 99
	for p in players:
		lead = max(lead, score(p))
		low = min(low, score(p))
	for i in players.size():
		var p: Dictionary = players[i]
		var c: Dictionary = card(plays[i])
		var lines: Array = []
		var f: int = c.f
		lines.append({"t": "carta", "v": c.f})
		if c.a == "esp":
			lines.append({"t": "Espelho", "v": max_f - c.f})
			f = max_f
		var dom: Array = []
		for j in players.size():
			if j != i and G.dominates(c.s, card(plays[j]).s) and not dom.has(card(plays[j]).s):
				dom.append(card(plays[j]).s)
		if dom.size() > 0:
			var v = 2
			for fid in p.field:
				if card(fid).a == "pri":
					v = 4
			f += v
			var names: Array = []
			for s in dom:
				names.append(G.SP[s].n)
			lines.append({"t": "domina " + " e ".join(names), "v": v})
		var al = allies(p, c)
		if al > 0:
			f += al
			lines.append({"t": "campo", "v": al})
		if score(p) == low and lead - low >= 2:
			f += 1
			lines.append({"t": "azarão", "v": 1})
		out.rows.append({"p": i, "c": plays[i], "f": f, "lines": lines})
	for row in out.rows:
		var aura = 0
		for j in players.size():
			if j != row.p:
				for fid in players[j].field:
					if card(fid).a == "aur":
						aura += 1
		if aura > 0:
			row.f -= aura
			row.lines.append({"t": "Aura rival", "v": -aura})
	for row in out.rows:
		if card(row.c).a == "ven":
			var best = null
			for other in out.rows:
				if other != row and (best == null or other.f > best.f):
					best = other
			if best != null:
				best.f -= 3
				best.lines.append({"t": "Veneno", "v": -3})
				out.notes.append({"k": "ven", "from": row.p, "to": best.p})
	var ecl = 0
	for row in out.rows:
		if card(row.c).a == "ecl":
			ecl += 1
	out.eclipse = ecl % 2 == 1
	var key: int = out.rows[0].f
	for row in out.rows:
		key = min(key, row.f) if out.eclipse else max(key, row.f)
	var tops: Array = out.rows.filter(func(r): return r.f == key)
	if tops.size() > 1:
		var shield: Array = tops.filter(func(r):
			for fid in players[r.p].field:
				if card(fid).a == "esc":
					return true
			return false)
		if shield.size() == 1:
			tops = shield
			out.notes.append({"k": "esc", "to": shield[0].p})
	# apply
	for i in players.size():
		players[i].hand.erase(plays[i])
	if tops.size() == 1:
		var w: Dictionary = tops[0]
		out.winner = w.p
		var wp: Dictionary = players[w.p]
		wp.field.append(w.c)
		for pc in pot:
			wp.trophies.append(pc.c)
			out.pot_taken.append(pc)
		pot = []
		if card(w.c).a == "der":
			var victim = null
			for j in players.size():
				if j != w.p and players[j].field.size() > 0 and (victim == null or score(players[j]) > score(players[victim])):
					victim = j
			if victim != null:
				var gone: String = players[victim].field.pop_back()
				out.removed.append({"p": victim, "c": gone})
		for row in out.rows:
			if row.p == w.p:
				continue
			var lp: Dictionary = players[row.p]
			if card(row.c).a == "eco":
				lp.hand.append(row.c)
				out.returned.append(row.p)
			for fid in lp.field:
				if card(fid).a == "lad":
					var d = draw(lp)
					if d != "":
						out.drawn.append({"p": row.p, "c": d, "why": "lad"})
	else:
		for row in tops:
			pot.append({"p": row.p, "c": row.c})
		for row in out.rows:
			if not tops.has(row) and card(row.c).a == "eco":
				players[row.p].hand.append(row.c)
				out.returned.append(row.p)
	for i in players.size():
		var d2 = draw(players[i])
		if d2 != "":
			out.drawn.append({"p": i, "c": d2, "why": "turn"})
	return out

func game_over() -> Array:
	var best = 0
	for p in players:
		best = max(best, score(p))
	var empty = true
	for p in players:
		if p.hand.size() > 0:
			empty = false
	if best >= target or empty:
		var w: Array = []
		for i in players.size():
			if score(players[i]) == best:
				w.append(i)
		return w
	return []

## Simple, slightly bluffing opponent: values force, species edge and field abilities, sometimes dumps a weak card.
func ai_pick(i: int) -> String:
	var p: Dictionary = players[i]
	var rival_sp: Array = []
	for j in players.size():
		if j != i:
			rival_sp.append_array(players[j].sp)
	var best = ""
	var bv = -999.0
	var close = false
	for j in players.size():
		if j != i and score(players[j]) >= target - 1:
			close = true
	for id in p.hand:
		var c: Dictionary = card(id)
		var v: float = c.f + allies(p, c)
		for s in rival_sp:
			if G.dominates(c.s, s):
				v += 0.8
				break
		if c.a == "ecl":
			v = 12.0 if randf() < 0.25 else 1.0
		if c.a == "ven":
			v += 1.5
		if c.a != "" and G.AB[c.a].k == "fld":
			v += 1.2
		if close:
			v += c.f * 0.3
		v += randf() * 3.0
		if randf() < 0.28:
			v = -c.f - (2.0 if c.a != "" else 0.0)
		if v > bv:
			bv = v
			best = id
	return best

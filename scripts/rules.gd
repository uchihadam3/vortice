extends RefCounted
## Pure game rules of Vórtice: no visuals, so the table scene and tests share one source of truth.
##
## A round:
##   1. Everyone lays one card face down, then all are revealed together.
##   2. Effects: Relíquias (+2 to a species), cards in the Vórtice (+1 to the same species),
##      then Espelho and Veneno.
##   3. Hunt: a card whose species is hunted by another revealed card is out of the round,
##      no matter its number (if every card would be out, nobody is).
##   4. Number: among the cards still standing, the highest number wins (lowest with Eclipse).
##   The winner takes every card of the round (and the Vórtice) into their field, face down: 1 point each.
##   They may turn one of the won cards with a square icon face up: it becomes a Relíquia (max 2).
##   A tie leaves the tied cards in the Vórtice, face up, for the next winner.
var players: Array = []   # {name, npc, me, deck[], hand[], field[], relics[], sp[]}
var pot: Array = []       # [{p, c}] cards left in the Vórtice after a tie
var target = 14
var leader = 1            # who lays the first card face up this round (the last round's winner)
const MAX_RELICS := 2

func setup(list: Array) -> void:
	players = list
	target = 14 if players.size() == 2 else 16
	leader = 1
	pot = []
	for p in players:
		p.deck.shuffle()
		p.hand = []
		p.field = []
		p.relics = []
		for i in 5:
			draw(p)

func draw(p: Dictionary) -> String:
	if p.deck.size() > 0:
		var c: String = p.deck.pop_back()
		p.hand.append(c)
		return c
	return ""

func score(p: Dictionary) -> int:
	return p.field.size()

func card(id: String) -> Dictionary:
	return G.by_id[id]

func has_relic(p: int, a: String) -> String:
	for id in players[p].relics:
		if card(id).a == a:
			return id
	return ""

static func is_relic_card(id: String) -> bool:
	var a: String = G.by_id[id].a
	return a != "" and G.AB[a].k == "fld"

## Works out a round without changing anything. Returns the rows and the ordered steps the table animates.
func evaluate(plays: Array) -> Dictionary:
	var n = plays.size()
	var rows: Array = []
	for i in n:
		rows.append({"p": i, "c": plays[i], "f": card(plays[i]).f, "out": false})
	var steps: Array = []
	# --- 1. effects, always in this order
	for r in rows:
		var c: Dictionary = card(r.c)
		for rid in players[r.p].relics:
			var A: Dictionary = G.AB[card(rid).a]
			if A.has("sp") and A.sp == c.s and card(rid).a != "esc":
				steps.append({"k": "fx", "p": r.p, "src": rid, "where": "relic", "a": card(rid).a, "changes": [{"p": r.p, "from": r.f, "to": r.f + 2}]})
				r.f += 2
	for pc in pot:
		var ch: Array = []
		for r in rows:
			if card(r.c).s == card(pc.c).s:
				ch.append({"p": r.p, "from": r.f, "to": r.f + 1})
				r.f += 1
		if ch.size() > 0:
			steps.append({"k": "fx", "p": pc.p, "src": pc.c, "where": "pot", "a": "", "changes": ch})
	var top_now = 0
	for r in rows:
		top_now = max(top_now, r.f)
	for r in rows:
		if card(r.c).a == "esp" and r.f < top_now:
			steps.append({"k": "fx", "p": r.p, "src": r.c, "where": "card", "a": "esp", "changes": [{"p": r.p, "from": r.f, "to": top_now}]})
			r.f = top_now
	for r in rows:
		if card(r.c).a == "ven":
			var best = null
			for o in rows:
				if o.p != r.p and (best == null or o.f > best.f):
					best = o
			if best != null:
				steps.append({"k": "fx", "p": r.p, "src": r.c, "where": "card", "a": "ven", "changes": [{"p": best.p, "from": best.f, "to": best.f - 3}]})
				best.f -= 3
	# --- 2. hunt
	var hunt = {"k": "hunt", "pairs": [], "blocked": [], "out": [], "cycle": false}
	for a in rows:
		for b in rows:
			if a == b:
				continue
			var ca = card(a.c)
			var cb = card(b.c)
			if G.dominates(ca.s, cb.s):
				var wall = has_relic(b.p, "esc")
				if wall != "" and cb.s == "hum":
					hunt.blocked.append({"a": a.p, "b": b.p, "src": wall})
				else:
					hunt.pairs.append({"a": a.p, "b": b.p})
					if not hunt.out.has(b.p):
						hunt.out.append(b.p)
	if hunt.out.size() == n:
		hunt.cycle = true
		hunt.out = []
	for r in rows:
		r.out = hunt.out.has(r.p)
	steps.append(hunt)
	# --- 3. number
	var eclipse = -1
	for r in rows:
		if card(r.c).a == "ecl":
			eclipse = r.p
	var alive: Array = rows.filter(func(r): return not r.out)
	var key: int = alive[0].f
	for r in alive:
		key = min(key, r.f) if eclipse >= 0 else max(key, r.f)
	var tops: Array = alive.filter(func(r): return r.f == key)
	var diplo = -1
	if tops.size() > 1:
		var dp: Array = tops.filter(func(r): return has_relic(r.p, "dip") != "")
		if dp.size() == 1:
			tops = dp
			diplo = dp[0].p
	var winner = tops[0].p if tops.size() == 1 else -1
	var tie: Array = []
	if winner < 0:
		for r in tops:
			tie.append(r.p)
	var alive_p: Array = []
	for r in alive:
		alive_p.append(r.p)
	steps.append({"k": "num", "alive": alive_p, "eclipse": eclipse, "winner": winner, "tie": tie, "diplo": diplo})
	return {"rows": rows, "steps": steps, "winner": winner, "tie": tie}

## Resolves the round for real. The table animates from the returned lists.
func resolve(plays: Array) -> Dictionary:
	var out = evaluate(plays)
	out.merge({"won": [], "returned": [], "drawn": [], "pot_taken": [], "flipped_down": [], "to_pot": []})
	for i in players.size():
		players[i].hand.erase(plays[i])
	var w: int = out.winner
	if w >= 0:
		leader = w
	if w >= 0:
		var wp: Dictionary = players[w]
		for i in players.size():
			if i != w and card(plays[i]).a == "eco":
				players[i].hand.append(plays[i])
				out.returned.append(i)
			else:
				wp.field.append(plays[i])
				out.won.append({"p": i, "c": plays[i]})
		for pc in pot:
			wp.field.append(pc.c)
			out.pot_taken.append(pc)
		pot = []
		if card(plays[w]).a == "der":
			var victim = -1
			for j in players.size():
				if j != w and players[j].relics.size() > 0 and (victim < 0 or score(players[j]) > score(players[victim])):
					victim = j
			if victim >= 0:
				var gone: String = players[victim].relics.pop_back()
				out.flipped_down.append({"p": victim, "c": gone})
	else:
		for i in players.size():
			if out.tie.has(i):
				pot.append({"p": i, "c": plays[i]})
				out.to_pot.append(i)
			elif card(plays[i]).a == "eco":
				players[i].hand.append(plays[i])
				out.returned.append(i)
	for i in players.size():
		if i != w and has_relic(i, "lad") != "":
			var d = draw(players[i])
			if d != "":
				out.drawn.append({"p": i, "c": d, "why": "lad"})
	for i in players.size():
		var d2 = draw(players[i])
		if d2 != "":
			out.drawn.append({"p": i, "c": d2, "why": "turn"})
	return out

## Cards just won that could become a Relíquia.
func relic_options(out: Dictionary) -> Array:
	var opts: Array = []
	var all: Array = out.won.map(func(x): return x.c) + out.pot_taken.map(func(x): return x.c)
	for id in all:
		if is_relic_card(id) and not opts.has(id) and not players[out.winner].relics.has(id):
			opts.append(id)
	return opts

## Turns a card of p's field face up. Returns the Relíquia that was turned back down to make room ("" if none).
func set_relic(p: int, id: String) -> String:
	var pl: Dictionary = players[p]
	var dropped = ""
	if pl.relics.size() >= MAX_RELICS:
		dropped = pl.relics.pop_front()
	pl.relics.append(id)
	return dropped

## Turn order: the leader first, then round the table. Whoever holds Vidência always plays last.
func turn_order() -> Array:
	var n = players.size()
	var order: Array = []
	for k in n:
		order.append((leader + k) % n)
	var last: Array = order.filter(func(p): return has_relic(p, "aur") != "")
	var first: Array = order.filter(func(p): return has_relic(p, "aur") == "")
	return first + last

func game_over() -> Array:
	var best = 0
	for p in players:
		best = max(best, score(p))
	# the match also ends as soon as someone has no card left to play
	var empty = false
	for p in players:
		if p.hand.size() == 0:
			empty = true
	if best >= target or empty:
		var w: Array = []
		for i in players.size():
			if score(players[i]) == best:
				w.append(i)
		return w
	return []

## Opponent: guesses what the others might play (from the species they use), estimates how often each
## card would win, and prefers the cheapest card that wins. When a round looks lost it throws away a weak card.
## `known` maps player index -> card id it already knows (Vidência).
func ai_pick(i: int, known := {}) -> String:
	var p: Dictionary = players[i]
	var guesses: Array = []
	for j in players.size():
		var pool: Array = []
		if j != i:
			pool = [known[j]] if known.has(j) else G.deck_of(players[j].sp)
		guesses.append(pool)
	var best = ""
	var bv = -999.0
	var cards_on_table = players.size() + pot.size()
	for id in p.hand:
		var wins = 0.0
		var trials = 20
		for t in trials:
			var plays: Array = []
			for j in players.size():
				plays.append(id if j == i else guesses[j][randi() % guesses[j].size()])
			var ev = evaluate(plays)
			if ev.winner == i:
				wins += 1.0
			elif ev.tie.has(i):
				wins += 0.35
		var rate = wins / trials
		var c: Dictionary = card(id)
		var v = rate * (8.0 + cards_on_table) - c.f * 0.3 + randf() * 1.5
		if is_relic_card(id):
			v -= 0.8   # a relic card is worth keeping for when it can be won back
		if rate < 0.25:
			v = 1.5 - c.f * 0.5 + randf()   # looks lost: throw away something small
		if v > bv:
			bv = v
			best = id
	return best

## Which won card the opponent turns face up: the one that helps the species it plays most.
func ai_relic(i: int, opts: Array) -> String:
	var best = ""
	var bv = -1.0
	for id in opts:
		var A: Dictionary = G.AB[card(id).a]
		var v = 1.0
		if A.has("sp"):
			v = 0.5
			for h in players[i].hand + players[i].deck:
				if card(h).s == A.sp:
					v += 0.25
		elif card(id).a == "dip" or card(id).a == "aur":
			v = 2.5
		if v > bv:
			bv = v
			best = id
	return best

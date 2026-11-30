extends Node3D
## The card table in first person. Every card moves through someone's hand: drawn from the deck,
## held in a fan, pinched out, laid face down, flipped, slid to the field.
signal finished(won: bool)
const Rules := preload("res://scripts/rules.gd")
const Seat := preload("res://scripts/seat.gd")
const Alien := preload("res://scripts/alien.gd")
const CW := 0.165
const CH := 0.231

var R
var cam: Camera3D
var center = Vector3.ZERO
var ground = Vector3.ZERO
var seats: Array = []          # Seat per player
var seat_dirs: Array = []
var npc_home: Array = []       # original transforms of the NPC bodies to restore afterwards
var me_body
var tex = {}
var back_tex: Texture2D
var stack_nodes: Array = []     # per player: won cards, face down
var relic_nodes: Array = []     # per player: Relíquias, face up
var pot_nodes: Array = []       # cards in the Vórtice, face up
var order: Array = []           # who plays this round, in turn
var plays: Array = []           # card id per player once played (null = not yet)
var slots: Array = []           # card node per player once played
var turn_i = 0
var shown_score: Array = []     # what the scoreboard shows (counts up as won cards arrive)
var mesa: HBoxContainer         # the cards already on the table this round, big enough to read
var callout: VBoxContainer
var callout_id = 0
var table_hover: Node3D = null  # a face-up card on the table under the pointer
signal relic_picked(id: String)
var relic_panel: PanelContainer
var piles: Array = []
var state = "intro"
var yaw = 0.0
var pitch = 0.0
var base_look = Vector3.ZERO
var dragging = false
var drag_moved = 0.0
var ui: CanvasLayer
var top_box: HBoxContainer
var msg: Label
var play_btn: Button
var rules_panel: PanelContainer
var result_panel: PanelContainer
var f_syne: FontVariation
var f_fig: FontVariation
var rounds = 0
var top_view = false           # camera above the table while a round is explained
var seat_xf = Transform3D()     # where your eyes look from your chair (hands follow this)
var skip_step = false
var banner: PanelContainer
var b_steps: RichTextLabel
var b_title: Label
var b_body: Label
var b_hint: Label
var preview: PanelContainer
var pv_tex: TextureRect
var pv_text: RichTextLabel
var pv_wheel: Control
var show_wheel: Control
var show_nodes: Array = []
const HuntWheel := preload("res://scripts/hunt_wheel.gd")
const VFX := preload("res://scripts/vfx.gd")
const Tutorial := preload("res://scripts/tutorial.gd")
var tutorial = false
var tut = null

func _font(path: String, w: int) -> FontVariation:
	var f = FontVariation.new()
	f.base_font = load(path)
	f.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): w}
	return f

## table: {pos, seats[4]}; me_seat: your chair; rivals: [{id, seat, node}]
func start(camera: Camera3D, table: Dictionary, me_seat: int, rivals: Array) -> void:
	cam = camera
	f_syne = _font("res://assets/fonts/Syne.ttf", 800)
	f_fig = _font("res://assets/fonts/Figtree.ttf", 600)
	back_tex = load("res://assets/cards/back.png")
	for c in G.CARDS:
		tex[c.id] = load("res://assets/cards/%s.png" % c.id)
	ground = table.pos
	center = table.pos + Vector3(0, 0.82, 0)
	var players: Array = [{"name": "Você", "me": true, "deck": G.deck_of(["hum", "vae"]), "sp": ["hum", "vae"]}]
	var dirs: Array = [_dir(table.seats[me_seat] - table.pos)]
	var bodies: Array = []
	me_body = Alien.new()
	add_child(me_body)
	me_body.build({"s": "hum", "skin": "#c58c62", "cloth": "#1f2f48", "acc": "", "fp": true})
	bodies.append(me_body)
	for r in rivals:
		var info: Dictionary = G.NPCS[r.id]
		players.append({"name": info.n, "npc": r.id, "me": false, "deck": G.deck_of(info.deck), "sp": info.deck})
		dirs.append(_dir(table.seats[r.seat] - table.pos))
		bodies.append(r.node)
		npc_home.append({"node": r.node, "t": r.node.global_transform})
		r.node.hold_cards(0, null)
	seat_dirs = dirs
	for i in bodies.size():
		var b = bodies[i]
		var d: Vector3 = dirs[i]
		b.global_position = ground + d * 1.17
		b.rotation.y = atan2(-d.x, -d.z)
		var s = Seat.new()
		add_child(s)
		s.setup(self, b, center, d, i == 0)
		if i == 0:
			s.cam_ref = cam
		seats.append(s)
		stack_nodes.append([])
		relic_nodes.append([])
	R = Rules.new()
	R.setup(players)
	_build_ui()
	_piles()
	if tutorial:
		tut = Tutorial.new()
		add_child(tut)
		tut.setup(self)
		tut.rig_hands()
		rules_panel.visible = false
	await _sit_down()
	if tut:
		await tut.anatomy()
	await _deal()
	_next_round()

func _dir(v: Vector3) -> Vector3:
	v.y = 0
	return v.normalized()

func _exit_tree() -> void:
	for h in npc_home:
		if is_instance_valid(h.node):
			h.node.global_transform = h.t
			h.node.ik_on = false
			h.node.ik_manual = false
			h.node.tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_IDLE

# ---------------- cards ----------------
func make_card(id: String) -> Node3D:
	var n = Node3D.new()
	n.set_meta("id", id)
	var q = QuadMesh.new()
	q.size = Vector2(CW, CH)
	var front = MeshInstance3D.new()
	front.name = "front"
	front.mesh = q
	front.material_override = _card_mat(tex.get(id, back_tex) if id != "" else back_tex)
	front.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(front)
	var back = MeshInstance3D.new()
	back.mesh = q
	back.material_override = _card_mat(back_tex)
	back.rotation.y = PI
	back.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(back)
	return n

func _card_mat(t: Texture2D) -> StandardMaterial3D:
	var m = StandardMaterial3D.new()
	m.albedo_texture = t
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	m.alpha_scissor_threshold = 0.5
	m.roughness = 0.4
	m.emission_enabled = true
	m.emission_texture = t
	m.emission = Color(1, 1, 1)
	m.emission_energy_multiplier = 0.04
	m.metallic_specular = 0.2
	return m

func set_face(n: Node3D, id: String) -> void:
	n.set_meta("id", id)
	(n.get_node("front") as MeshInstance3D).material_override = _card_mat(tex.get(id, back_tex) if id != "" else back_tex)

## A card lying in front of a player: top edge points to the table centre.
func flat_basis(dir: Vector3, face_up: bool) -> Basis:
	var z = Vector3.UP if face_up else Vector3.DOWN
	var y = -dir
	var x = y.cross(z).normalized()
	return Basis(x, y, z)

func slot_pos(i: int) -> Vector3:
	return center + seat_dirs[i] * 0.4 + Vector3(0, 0.003, 0)

## Your won cards: one face-down pile on your right. Relíquias lie face up next to it.
func stack_pos(i: int, k: int) -> Vector3:
	var d: Vector3 = seat_dirs[i]
	var perp = Vector3(-d.z, 0, d.x)
	return center + d * 0.74 + perp * 0.3 + Vector3(0, 0.003 + k * 0.0024, 0)

func relic_pos(i: int, r: int) -> Vector3:
	var d: Vector3 = seat_dirs[i]
	var perp = Vector3(-d.z, 0, d.x)
	return center + d * 0.8 + perp * (0.1 - r * 0.19) + Vector3(0, 0.004, 0)

## The Vórtice: tied cards lie face up around the centre of the table.
func pot_pos(k: int) -> Vector3:
	var a = k * 2.4
	var r = 0.0 if k == 0 else 0.1
	return center + Vector3(cos(a) * r, 0.004 + k * 0.002, sin(a) * r)

func pile_pos(i: int) -> Vector3:
	var d: Vector3 = seat_dirs[i]
	var perp = Vector3(-d.z, 0, d.x)
	return center + d * 0.62 + perp * -0.42

func _piles() -> void:
	for i in seats.size():
		var pile = Node3D.new()
		add_child(pile)
		for k in 7:
			var c = make_card("")
			pile.add_child(c)
			c.global_transform = Transform3D(flat_basis(seat_dirs[i], false).rotated(Vector3.UP, randf_range(-0.04, 0.04)), pile_pos(i) + Vector3(0, 0.002 + k * 0.0022, 0))
		piles.append(pile)

func _sit_down() -> void:
	var d: Vector3 = seat_dirs[0]
	base_look = center - d * 0.3 + Vector3(0, 0.02, 0)
	var t = Transform3D(Basis(), seats[0].eye()).looking_at(base_look, Vector3.UP)
	var tw = create_tween()
	tw.tween_property(cam, "global_transform", t, 1.0).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	G.sfx.play("shuffle", -2.0)
	await tw.finished
	state = "seated"

func _deal() -> void:
	set_msg("Cada um compra 5 cartas do próprio baralho.")
	for s in seats:
		s.speed = 2.0
	for k in 5:
		for i in seats.size():
			var id = R.players[i].hand[k] if i == 0 else ""
			var c = make_card(id)
			add_child(c)
			seats[i].draw_from(pile_pos(i), c, flat_basis(seat_dirs[i], false))
		await get_tree().create_timer(0.3).timeout
	await get_tree().create_timer(0.3).timeout
	for s in seats:
		s.speed = 1.0

# ---------------- rounds ----------------
func _next_round() -> void:
	rounds += 1
	seats[0].sel = -1
	seats[0].hover = -1
	if shown_score.is_empty():
		for p in R.players:
			shown_score.append(R.score(p))
	_update_top()
	play_btn.visible = false
	order = R.turn_order()
	plays = []
	plays.resize(seats.size())
	slots = []
	slots.resize(seats.size())
	turn_i = 0
	_update_mesa()
	for i in range(1, seats.size()):
		seats[i].body.react("Spell_Simple_Idle" if randf() < 0.5 else "Idle_Talking", 0.7)
	_advance()

## Players lay their cards one after another, face up; whoever plays later sees everything before them.
func _advance() -> void:
	while turn_i < order.size():
		var p: int = order[turn_i]
		if p == 0:
			state = "pick"
			_update_preview()
			_update_hints()
			if turn_i == 0:
				set_msg("Você joga primeiro: sua carta fica aberta e os outros respondem a ela.")
			elif turn_i == order.size() - 1:
				set_msg("Sua vez, por último: você vê todas as cartas da mesa. Escolha bem.")
			else:
				set_msg("Sua vez: veja as cartas na mesa e responda. Ainda falta jogar depois de você.")
			G.sfx.play("your_turn", -4.0, 0.0)
			if tut and rounds <= 3:
				set_msg("")
				tut.round_start(rounds)
			return
		state = "anim"
		set_msg("%s está pensando..." % R.players[p].name)
		await get_tree().create_timer(0.7).timeout
		var known = {}
		for j in plays.size():
			if plays[j] != null:
				known[j] = plays[j]
		var id = ""
		if tut and tut.npc_card(rounds) != "" and R.players[p].hand.has(tut.npc_card(rounds)):
			id = tut.npc_card(rounds)
		else:
			id = R.ai_pick(p, known)
		plays[p] = id
		await _npc_play(p, id)
		var c: Dictionary = G.by_id[id]
		set_msg("%s jogou %s · %s %d" % [R.players[p].name, c.n, _sp(c.s), c.f])
		_update_mesa()
		turn_i += 1
		await get_tree().create_timer(0.5).timeout
	await get_tree().create_timer(0.4).timeout
	await _reveal(slots, plays)

func _input(e: InputEvent) -> void:
	if state == "intro":
		return
	if state == "show":
		if (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT) or (e is InputEventScreenTouch and e.pressed) or (e is InputEventKey and e.pressed and not e.echo) or (e is InputEventJoypadButton and e.pressed):
			skip_step = true
		return
	if e is InputEventMouseMotion or e is InputEventScreenDrag:
		var rel: Vector2 = e.relative
		if dragging:
			drag_moved += rel.length()
			if drag_moved > 14.0:
				yaw = clamp(yaw - rel.x * 0.004, -1.2, 1.2)
				pitch = clamp(pitch - rel.y * 0.003, -0.45, 0.4)
		if state == "pick":
			_hover_at(e.position)
	elif (e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT) or e is InputEventScreenTouch:
		if e is InputEventMouseButton and e.device == -1 and G.main and G.main.touch_mode:
			return
		if e.pressed:
			dragging = true
			drag_moved = 0.0
			if state == "pick":
				_hover_at(e.position)
		else:
			dragging = false
			if drag_moved < 14.0 and state == "pick":
				_click_at(e.position)
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_RIGHT:
		dragging = e.pressed
		drag_moved = 20.0

## Which fan card is really visible under the pointer: tests each card's on-screen shape, topmost first.
func _card_quad(c: Node3D) -> PackedVector2Array:
	var pts = PackedVector2Array()
	for k in [Vector3(-CW, CH, 0), Vector3(CW, CH, 0), Vector3(CW, -CH, 0), Vector3(-CW, -CH, 0)]:
		pts.append(cam.unproject_position(c.global_transform * (k * 0.5)))
	return pts

func _card_under(p: Vector2) -> int:
	var fan: Array = seats[0].fan
	var cur: int = seats[0].hover
	# keep the current card while the pointer is still on it, so the fan does not flicker as cards move
	if cur >= 0 and cur < fan.size() and Geometry2D.is_point_in_polygon(p, _card_quad(fan[cur])):
		return cur
	var order: Array = []
	for i in fan.size():
		order.append(i)
	order.sort_custom(func(a, b): return fan[a].position.z > fan[b].position.z)
	for i in order:
		if Geometry2D.is_point_in_polygon(p, _card_quad(fan[i])):
			return i
	return -1

func _table_card_under(p: Vector2) -> Node3D:
	var list: Array = pot_nodes.duplicate()
	for c in slots:
		if c != null:
			list.append(c)
	for r in relic_nodes:
		list.append_array(r)
	for c in list:
		if is_instance_valid(c) and Geometry2D.is_point_in_polygon(p, _card_quad(c)):
			return c
	return null

func _hover_at(p: Vector2) -> void:
	var h = _card_under(p)
	var th = _table_card_under(p) if h < 0 else null
	if th != table_hover:
		table_hover = th
		_update_preview()
	if h != seats[0].hover:
		seats[0].hover = h
		if h >= 0:
			G.sfx.play("hover", -10.0, 0.15)
		_update_preview()

func _click_at(p: Vector2) -> void:
	var h = _card_under(p)
	if h < 0:
		return
	if tut and tut.forced != "" and R.players[0].hand[h] != tut.forced:
		set_msg("Nesta rodada de treino, jogue a carta que a seta mostra.")
		G.sfx.play("lose", -14.0)
		return
	if h == seats[0].sel:
		_play(h)
		return
	seats[0].sel = h
	G.sfx.play("ui", -8.0)
	var c: Dictionary = G.by_id[R.players[0].hand[h]]
	set_msg("%s escolhida. Toque de novo nela ou em Jogar carta." % c.n)
	play_btn.visible = true
	_update_preview()

func _play(i: int) -> void:
	if state != "pick" or i < 0:
		return
	state = "anim"
	play_btn.visible = false
	preview.visible = false
	set_msg("")
	_clear_hints()
	if tut:
		tut.hide_coach()
	plays[0] = R.players[0].hand[i]
	G.sfx.play("card_slide", -2.0)
	slots[0] = await seats[0].play_from_fan(i, slot_pos(0), flat_basis(seat_dirs[0], true))
	G.sfx.play("card_place", 0.0)
	_update_mesa()
	turn_i += 1
	_advance()

func _npc_play(k: int, id: String) -> void:
	var s = seats[k]
	var idx = randi() % max(1, s.fan.size())
	set_face(s.fan[idx], id)
	s.body.react("Interact", 1.2)
	G.sfx.play("card_slide", -4.0)
	slots[k] = await s.play_from_fan(idx, slot_pos(k), flat_basis(seat_dirs[0], true))
	G.sfx.play("card_place", -1.0)

## Green glow = this card wins the round now; gold = it ties. Only when every other card is already on the table.
func _update_hints() -> void:
	_clear_hints()

func _update_hints_unused() -> void:
	var unknown = 0
	for j in range(1, plays.size()):
		if plays[j] == null:
			unknown += 1
	var fan: Array = seats[0].fan
	var hand: Array = R.players[0].hand
	for i in min(fan.size(), hand.size()):
		var m: StandardMaterial3D = (fan[i].get_node("front") as MeshInstance3D).material_override
		m.emission = Color(1, 1, 1)
		m.emission_energy_multiplier = 0.04
		if unknown == 0:
			var hyp = plays.duplicate()
			hyp[0] = hand[i]
			var ev = R.evaluate(hyp)
			if ev.winner == 0:
				m.emission = Color(0.3, 1.0, 0.4)
				m.emission_energy_multiplier = 0.45
			elif ev.tie.has(0):
				m.emission = Color(1.0, 0.8, 0.3)
				m.emission_energy_multiplier = 0.35

func _clear_hints() -> void:
	for c in seats[0].fan:
		var m: StandardMaterial3D = (c.get_node("front") as MeshInstance3D).material_override
		m.emission = Color(1, 1, 1)
		m.emission_energy_multiplier = 0.04

## The cards already played this round, shown big at the top left so they can be read on any screen.
func _update_mesa() -> void:
	for ch in mesa.get_children():
		ch.queue_free()
	var any = false
	for p in order:
		if plays.size() > p and plays[p] != null:
			any = true
			var v = VBoxContainer.new()
			v.add_theme_constant_override("separation", 2)
			var tr = TextureRect.new()
			tr.texture = tex[plays[p]]
			tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			tr.custom_minimum_size = Vector2(104, 146)
			v.add_child(tr)
			var l = Label.new()
			l.text = _who(p)
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			l.add_theme_font_override("font", f_syne)
			l.add_theme_font_size_override("font_size", 18)
			l.add_theme_constant_override("outline_size", 6)
			l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
			v.add_child(l)
			mesa.add_child(v)
	mesa.visible = any

## The round plays out on the table with as little text as possible: cards flip, magic flies between them,
## hunters strike their prey, numbers float over the cards, and the winner lights up.
func _reveal(slots: Array, plays: Array) -> void:
	state = "show"
	var out: Dictionary = R.resolve(plays)
	var n = slots.size()
	top_view = true
	set_msg("")
	_steps(0)
	await get_tree().create_timer(0.7).timeout
	mesa.visible = false
	G.sfx.play("reveal")
	await get_tree().create_timer(0.3).timeout
	var labels: Array = []
	for i in n:
		_burst(slots[i].global_position, G.SP[G.by_id[plays[i]].s].c, 18)
		VFX.play(self, "magic_circle", slots[i].global_position + Vector3(0, 0.004, 0), 0.4, G.SP[G.by_id[plays[i]].s].c, 1.6, true, -seat_dirs[i])
		labels.append(_num_label(i, G.by_id[plays[i]].f))
	await _wait_step(1.6)
	# ---- 1 · effects: magic flies from its source to the card it changes
	var fx: Array = out.steps.filter(func(st): return st.k == "fx")
	if fx.size() > 0:
		_steps(1)
	for st in fx:
		var from_node: Node3D = slots[st.p]
		var col = Color(0.75, 0.5, 1.0)
		if st.where == "relic":
			from_node = _find(relic_nodes[st.p], st.src)
			col = G.SP[G.by_id[st.src].s].c
		elif st.where == "pot":
			from_node = _find(pot_nodes, st.src)
			col = Color(1.0, 0.78, 0.4)
		elif st.a == "ven":
			col = Color(0.55, 1.0, 0.35)
		elif st.a == "esp":
			col = Color(0.85, 0.85, 1.0)
		if from_node == null:
			from_node = slots[st.p]
		_pulse(from_node, col)
		VFX.play(self, "magic_circle", from_node.global_position + Vector3(0, 0.005, 0), 0.34, col, 1.3, true)
		G.sfx.play("poison" if st.a == "ven" else "magic", -3.0)
		await get_tree().create_timer(0.35).timeout
		for ch in st.changes:
			var target: Node3D = slots[ch.p]
			if from_node != target:
				_arc(from_node.global_position, target.global_position, col, 0.012)
				await get_tree().create_timer(0.45).timeout
			_burst(target.global_position, col, 26)
			if ch.to < ch.from:
				VFX.play(self, "poison", target.global_position + Vector3(0, 0.08, 0), 0.38, Color(1, 1, 1), 1.3)
			else:
				VFX.play(self, "buff", target.global_position + Vector3(0, 0.09, 0), 0.32, col, 1.2)
			_tint(target, col)
			if ch.to > ch.from:
				G.sfx.play("tick_up", -4.0, 0.0)
			_change_label(labels[ch.p], ch.from, ch.to)
		await _wait_step(1.5)
		_clear_fx()
	# ---- 2 · hunt: the hunter leaps at its prey and the result shows at once
	var hunt: Dictionary = out.steps.filter(func(st): return st.k == "hunt")[0]
	if hunt.pairs.size() > 0 or hunt.blocked.size() > 0:
		_steps(2)
		show_wheel.visible = true
		await get_tree().create_timer(0.4).timeout
		if hunt.cycle:
			_callout("TODOS SE CAÇAM", "as caças se anulam: ninguém sai, vale o número", Color(0.85, 0.85, 1.0))
			await _wait_step(1.6)
		var gone: Array = []
		for pr in hunt.pairs:
			await _attack(slots[pr.a], slots[pr.b], G.SP[G.by_id[plays[pr.a]].s].c, false)
			if hunt.cycle:
				_burst(slots[pr.b].global_position, Color(1, 1, 1), 18)
				_tag(slots[pr.b].global_position, "ANULADA", Color(0.85, 0.85, 1.0))
			elif not gone.has(pr.b):
				gone.append(pr.b)
				_knock_out(slots[pr.b])
				labels[pr.b].modulate = Color(1, 1, 1, 0.25)
				_tag(slots[pr.b].global_position, "CAÇADA", Color(1.0, 0.35, 0.3))
				_callout("CAÇADA!", "%s de %s caça %s de %s: sai da rodada" % [_sp(G.by_id[plays[pr.a]].s), _who(pr.a), _sp(G.by_id[plays[pr.b]].s), _who(pr.b)], Color(1.0, 0.4, 0.3))
			await _wait_step(1.3)
		for pr in hunt.blocked:
			var wall = _find(relic_nodes[pr.b], pr.src)
			if wall:
				_pulse(wall, Color(0.55, 0.85, 1.0))
			await _attack(slots[pr.a], slots[pr.b], G.SP[G.by_id[plays[pr.a]].s].c, true)
			_tag(slots[pr.b].global_position, "PROTEGIDA", Color(0.55, 0.85, 1.0))
			_callout("BLOQUEADO!", "a Muralha de %s protege a carta da caça" % _who(pr.b), Color(0.55, 0.85, 1.0))
			await _wait_step(1.3)
		show_wheel.visible = false
	# ---- 3 · number
	_steps(3)
	var num: Dictionary = out.steps.filter(func(st): return st.k == "num")[0]
	if num.eclipse >= 0:
		G.sfx.play("eclipse")
		_pulse(slots[num.eclipse], Color(0.45, 0.35, 1.0))
		_eclipse(true)
		_callout("ECLIPSE", "nesta rodada o MENOR número vence", Color(0.6, 0.5, 1.0))
		await _wait_step(1.5)
	for p in num.alive:
		var c: Node3D = slots[p]
		var tw = create_tween()
		tw.tween_property(c, "global_position", c.global_position + Vector3(0, 0.05, 0), 0.3).set_trans(Tween.TRANS_BACK)
		labels[p].scale = Vector3.ONE * 1.4
		create_tween().tween_property(labels[p], "scale", Vector3.ONE, 0.3)
	var w: int = out.winner
	var reason = ""
	if num.alive.size() == 1:
		reason = "venceu pela caça: só a carta dele sobrou" if w != 0 else "venceu pela caça: só a sua carta sobrou"
	else:
		var alive_sorted: Array = num.alive.duplicate()
		alive_sorted.sort_custom(func(x, y): return out.rows[x].f > out.rows[y].f if num.eclipse < 0 else out.rows[x].f < out.rows[y].f)
		var parts: Array = []
		for p in alive_sorted:
			parts.append("%s %d" % [_who(p), out.rows[p].f])
		var sign = "  >  " if num.eclipse < 0 else "  <  "
		if w < 0:
			sign = "  =  "
		_callout(sign.strip_edges().replace("=", "EMPATE").replace(">", "MAIOR NÚMERO").replace("<", "MENOR NÚMERO"), sign.join(parts), Color(1.0, 0.86, 0.4))
		G.sfx.play("tick_up", -4.0)
		await _wait_step(1.6)
		reason = "venceu pelo número" if num.eclipse < 0 else "venceu pelo Eclipse (menor número)"
		if num.diplo >= 0:
			reason = "empatou, mas a Diplomacia desempata"
	if w >= 0:
		var wl: Label3D = labels[w]
		wl.modulate = Color(1.0, 0.82, 0.35)
		create_tween().tween_property(wl, "scale", Vector3.ONE * 1.7, 0.3).set_trans(Tween.TRANS_BACK)
		_pillar(slots[w].global_position)
		VFX.play(self, "victory", slots[w].global_position + Vector3(0, 0.006, 0), 0.7, Color(1, 1, 1), 2.0, true)
		_burst(slots[w].global_position, Color(1.0, 0.82, 0.35), 40)
		for p in num.alive:
			if p != w:
				_dim(slots[p], true)
				labels[p].modulate = Color(1, 1, 1, 0.3)
		var gain = out.won.size() + out.pot_taken.size()
		if w == 0:
			G.sfx.play("win", 0.0, 0.0)
			_callout("VOCÊ VENCEU A RODADA!", "%s · leva %d cartas = +%d pontos" % [reason.trim_prefix("venceu "), gain, gain], Color(1.0, 0.84, 0.3))
		else:
			G.sfx.play("lose", -2.0, 0.0)
			_callout("%s VENCEU A RODADA" % R.players[w].name.to_upper(), "%s · leva %d cartas" % [reason.trim_prefix("venceu "), gain], Color(1.0, 0.5, 0.45))
		for i in range(1, seats.size()):
			seats[i].body.react("Spell_Simple_Shoot" if i == w else ("Hit_Head" if randf() < 0.5 else "Idle_Talking"), 1.0)
	else:
		G.sfx.play("tie", -2.0, 0.0)
		for p in num.tie:
			_pulse(slots[p], Color(1.0, 0.78, 0.4))
		_callout("EMPATE", "as cartas empatadas ficam no Vórtice para a próxima rodada", Color(1.0, 0.86, 0.4))
	await _wait_step(2.4)
	if tut and rounds <= 3:
		await tut.explain(_explain(out, plays))
	# ---- clean up and back to your chair
	_eclipse(false)
	for l in labels:
		l.queue_free()
	_clear_fx()
	for c in slots:
		_dim(c, false)
		_tint(c, Color(1, 1, 1), true)
		var x = c.get_node_or_null("slash")
		if x:
			x.queue_free()
	banner.visible = false
	top_view = false
	state = "anim"

	_look_at_player(-1)
	# Eco cards fly back to their owner's hand
	for i in out.returned:
		seats[i].draw_from(slots[i].global_position, slots[i], slots[i].global_transform.basis.orthonormalized())
		if i > 0:
			set_face(slots[i], "")
	if w >= 0:
		# the winner's energy pulls every card of the round (and the Vórtice) into their pile
		var won_nodes: Array = []
		for x in out.won:
			won_nodes.append(slots[x.p])
		won_nodes.append_array(pot_nodes)
		pot_nodes = []
		var k = 0
		for c in won_nodes:
			stack_nodes[w].append(c)
			var to = stack_pos(w, stack_nodes[w].size() - 1)
			seats[w].slide(c, Transform3D(flat_basis(seat_dirs[w], false).rotated(Vector3.UP, randf_range(-0.07, 0.07)), to))
			await get_tree().create_timer(0.42).timeout
			_score_tick(w, to, k)
			k += 1
		await get_tree().create_timer(0.7).timeout
		for fd in out.flipped_down:
			_relic_down(fd.p, fd.c)
			set_msg("Derrubar! A Relíquia %s de %s foi virada para baixo." % [G.AB[G.by_id[fd.c].a].n, _who(fd.p)])
			G.sfx.play("poison")
			await get_tree().create_timer(1.6).timeout
		var opts: Array = R.relic_options(out)
		if opts.size() > 0:
			var pick = ""
			if w == 0:
				pick = await _choose_relic(opts)
			else:
				pick = R.ai_relic(w, opts)
			if pick != "":
				var dropped = R.set_relic(w, pick)
				if dropped != "":
					_relic_down(w, dropped)
				_relic_up(w, pick)
				var A: Dictionary = G.AB[G.by_id[pick].a]
				set_msg("%s vira %s para cima: Relíquia %s (%s)." % [_who(w), G.by_id[pick].n, A.n, A.t])
				G.sfx.play("relic", -2.0, 0.0)
				await get_tree().create_timer(1.8).timeout
	else:
		for i in out.to_pot:
			pot_nodes.append(slots[i])
			seats[i].slide(slots[i], Transform3D(flat_basis(seat_dirs[0], true).rotated(Vector3.UP, randf_range(-0.25, 0.25)), pot_pos(pot_nodes.size() - 1)))
		for i in slots.size():
			if not out.to_pot.has(i) and not out.returned.has(i):
				var mid = center + seat_dirs[i] * 0.3 + Vector3(randf_range(-0.04, 0.04), 0.004, randf_range(-0.04, 0.04))
				seats[i].slide(slots[i], Transform3D(flat_basis(seat_dirs[i], false).rotated(Vector3.UP, randf_range(-0.6, 0.6)), mid), true)
		await get_tree().create_timer(1.0).timeout
	# draws: each player takes their new card from their own deck
	var drawn_any = false
	for dr in out.drawn:
		var c2 = make_card(dr.c if dr.p == 0 else "")
		add_child(c2)
		seats[dr.p].draw_from(pile_pos(dr.p), c2, flat_basis(seat_dirs[dr.p], false))
		drawn_any = true
	if drawn_any:
		await get_tree().create_timer(1.35).timeout
	_sync_my_fan()
	for i in R.players.size():
		shown_score[i] = R.score(R.players[i])
	_update_top()
	var over: Array = R.game_over()
	if over.size() > 0:
		_finish(over)
	else:
		_next_round()

## A big, short announcement in the middle of the screen for whatever just happened on the table.
func _callout(title: String, sub: String, col: Color) -> void:
	var t: Label = callout.get_meta("t")
	var b: Label = callout.get_meta("b")
	t.text = title
	t.add_theme_color_override("font_color", col)
	b.text = sub
	callout.visible = true
	callout.pivot_offset = callout.size * 0.5
	callout.scale = Vector2.ONE * 0.6
	callout.modulate.a = 0.0
	var tw = create_tween().set_parallel(true)
	tw.tween_property(callout, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK)
	tw.tween_property(callout, "modulate:a", 1.0, 0.15)
	var my = callout_id + 1
	callout_id = my
	await get_tree().create_timer(2.2).timeout
	if callout_id == my:
		create_tween().tween_property(callout, "modulate:a", 0.0, 0.3)

## What happened this round, in plain words (used by the tutorial).
func _explain(out: Dictionary, plays: Array) -> String:
	var lines: Array = []
	var hunt: Dictionary = out.steps.filter(func(st): return st.k == "hunt")[0]
	for pr in hunt.pairs:
		var a: Dictionary = G.by_id[plays[pr.a]]
		var b: Dictionary = G.by_id[plays[pr.b]]
		if hunt.cycle:
			lines.append("%s caçou %s, mas todas se caçaram ao mesmo tempo e ninguém saiu." % [a.n, b.n])
		else:
			lines.append("%s (%s) caçou %s (%s): a carta caçada sai da rodada, mesmo que o número seja maior." % [a.n, _sp(a.s), b.n, _sp(b.s)])
	for pr in hunt.blocked:
		lines.append("%s tentou caçar %s, mas a Muralha protegeu." % [G.by_id[plays[pr.a]].n, G.by_id[plays[pr.b]].n])
	var num: Dictionary = out.steps.filter(func(st): return st.k == "num")[0]
	if num.alive.size() > 1:
		var parts: Array = []
		for p in num.alive:
			parts.append("%s %d" % [_who(p), out.rows[p].f])
		lines.append("Sobraram %s: %s." % [" e ".join(parts), "venceu o maior" if num.eclipse < 0 else "com Eclipse, venceu o menor"])
	if out.winner >= 0:
		var gain = out.won.size() + out.pot_taken.size()
		lines.append("%s levou as %d cartas da mesa: +%d pontos." % [_who(out.winner), gain, gain])
	return "\n".join(lines)

## A won card lands on the winner's pile: +1 floats up, the scoreboard counts and a coin chimes, higher each time.
func _score_tick(w: int, at: Vector3, k: int) -> void:
	shown_score[w] += 1
	_update_top()
	var lbl = top_box.get_child(w) if w < top_box.get_child_count() else null
	if lbl:
		lbl.pivot_offset = lbl.size * 0.5
		lbl.scale = Vector2.ONE * 1.35
		lbl.create_tween().tween_property(lbl, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK)
	_float(at + Vector3(0, 0.05, 0), "+1", Color(1.0, 0.86, 0.35), 110)
	VFX.play(self, "victory", at + Vector3(0, 0.004, 0), 0.22, Color(1, 1, 1), 0.6, true)
	G.sfx.play_pitch("coin", -2.0, 1.0 + k * 0.09)

func _find(list: Array, id: String) -> Node3D:
	for c in list:
		if is_instance_valid(c) and c.get_meta("id") == id:
			return c
	return null

func _relic_up(p: int, id: String) -> void:
	var c = null
	for k in range(stack_nodes[p].size() - 1, -1, -1):
		if stack_nodes[p][k].get_meta("id") == id:
			c = stack_nodes[p][k]
			stack_nodes[p].remove_at(k)
			break
	if c == null:
		return
	relic_nodes[p].append(c)
	_layout_relics(p)

func _relic_down(p: int, id: String) -> void:
	var c = _find(relic_nodes[p], id)
	if c == null:
		return
	relic_nodes[p].erase(c)
	stack_nodes[p].append(c)
	seats[p].slide(c, Transform3D(flat_basis(seat_dirs[p], false), stack_pos(p, stack_nodes[p].size() - 1)))
	_layout_relics(p)

func _layout_relics(p: int) -> void:
	for r in relic_nodes[p].size():
		seats[p].slide(relic_nodes[p][r], Transform3D(flat_basis(seat_dirs[0], true), relic_pos(p, r)))

## Your choice after a win: which won card turns face up as a Relíquia.
func _choose_relic(opts: Array) -> String:
	var box: HBoxContainer = relic_panel.get_meta("box")
	var sub: Label = relic_panel.get_meta("sub")
	for ch in box.get_children():
		ch.queue_free()
	var mine: Array = R.players[0].relics
	sub.text = "Ela fica virada para cima no seu campo e funciona em todas as rodadas. Todos podem ver."
	if mine.size() >= R.MAX_RELICS:
		sub.text += "\nVocê já tem %d: a mais antiga (%s) volta para baixo." % [R.MAX_RELICS, G.by_id[mine[0]].n]
	for id in opts:
		var A: Dictionary = G.AB[G.by_id[id].a]
		var b = Button.new()
		b.custom_minimum_size = Vector2(230, 430)
		b.flat = true
		var v = VBoxContainer.new()
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_theme_constant_override("separation", 6)
		b.add_child(v)
		var tr = TextureRect.new()
		tr.texture = tex[id]
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		tr.custom_minimum_size = Vector2(230, 322)
		tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(tr)
		var l = Label.new()
		l.text = "%s\n%s" % [A.n, A.d.trim_prefix("Relíquia: ")]
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size = Vector2(230, 0)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.add_theme_font_override("font", f_fig)
		l.add_theme_font_size_override("font_size", 20)
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(l)
		b.pressed.connect(func(): relic_picked.emit(id))
		b.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		box.add_child(b)
	b_custom_skip(box)
	relic_panel.visible = true
	state = "relic"
	if Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--autotest")):
		get_tree().create_timer(2.0).timeout.connect(func(): relic_picked.emit(opts[0]))
	var id: String = await relic_picked
	relic_panel.visible = false
	state = "anim"
	return id

func b_custom_skip(box: HBoxContainer) -> void:
	var skip = _btn("Não virar")
	skip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	skip.pressed.connect(func(): relic_picked.emit(""))
	box.add_child(skip)

func _sync_my_fan() -> void:
	# keep your fan in the same order as the rules hand
	var ids: Array = R.players[0].hand
	var pool: Array = seats[0].fan.duplicate()
	var out: Array = []
	for id in ids:
		for c in pool:
			if c.get_meta("id") == id:
				pool.erase(c)
				out.append(c)
				break
	out.append_array(pool)
	seats[0].fan = out

func _look_at_player(i: int) -> void:
	var target_yaw = 0.0
	if i > 0:
		var to = seats[i].body.global_position - seats[0].body.global_position
		var f = -seat_dirs[0]
		target_yaw = clamp(atan2(f.cross(to.normalized()).y, f.dot(to.normalized())) * 0.4, -0.7, 0.7)
	var tw = create_tween()
	tw.tween_property(self, "yaw", target_yaw, 0.6).set_trans(Tween.TRANS_CUBIC)

func seat_view() -> Transform3D:
	return seat_xf

func _top_xf() -> Transform3D:
	var d0: Vector3 = seat_dirs[0]
	# straight above the table, nudged toward the rivals so every played card sits below the banner
	var eye = center + Vector3(0, 1.35, 0) - d0 * 0.25
	return Transform3D(Basis(), eye).looking_at(eye - d0 * 0.035 + Vector3(0, -1, 0), -d0)

func _process(delta: float) -> void:
	if cam and state != "intro":
		var eye = seats[0].eye()
		var t = Transform3D(Basis(), eye).looking_at(base_look, Vector3.UP)
		var b = t.basis.rotated(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch)
		seat_xf = Transform3D(b.orthonormalized(), eye)
		if top_view:
			var tx = _top_xf()
			cam.global_transform = Transform3D(cam.global_transform.basis.slerp(tx.basis, min(1.0, delta * 2.6)), cam.global_position.lerp(tx.origin, min(1.0, delta * 2.6)) + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * shake)
			shake = move_toward(shake, 0.0, delta * 0.05)
		else:
			var k = min(1.0, delta * 3.0)
			cam.global_transform = Transform3D(cam.global_transform.basis.slerp(seat_xf.basis, 0.25), cam.global_position.lerp(eye, k))

func _finish(winners: Array) -> void:
	state = "over"
	var won = winners.has(0) and winners.size() == 1
	G.sfx.play("victory" if won else "lose")
	for i in range(1, seats.size()):
		seats[i].body.react("Spell_Simple_Shoot" if winners.has(i) else "Interact", 1.0)
	var names: Array = []
	for w in winners:
		names.append(R.players[w].name)
	var title: Label = result_panel.get_meta("title")
	var body: Label = result_panel.get_meta("body")
	title.text = "Você venceu!" if won else ("Empate" if winners.size() > 1 else "%s venceu" % names[0])
	var lines: Array = []
	for p in R.players:
		lines.append("%s: %d pontos" % [p.name, R.score(p)])
	body.text = "\n".join(lines) + "\nRodadas: %d" % rounds
	result_panel.visible = true
	if won:
		G.save.wins += 1
	else:
		G.save.losses += 1
	G.persist()

# ---------------- table magic ----------------
var shake = 0.0

## Only the small step tracker stays on screen while a round plays out.
func _steps(step: int) -> void:
	var names = ["Revelação", "Efeitos", "Caça", "Número"]
	var parts: Array = []
	for i in names.size():
		parts.append(("[color=#f0c35a]%s[/color]" if i == step else "[color=#6f6880]%s[/color]") % names[i])
	b_steps.text = "[center]" + "  ›  ".join(parts) + "[/center]"
	b_title.visible = false
	b_body.visible = false
	b_hint.visible = false
	banner.visible = true

func _clear_fx() -> void:
	for nd in show_nodes:
		if is_instance_valid(nd):
			nd.queue_free()
	show_nodes = []

func _burst(p: Vector3, col: Color, amount: int) -> void:
	var ps = CPUParticles3D.new()
	var m = SphereMesh.new()
	m.radius = 0.006
	m.height = 0.012
	m.radial_segments = 6
	m.rings = 3
	ps.mesh = m
	ps.material_override = _glow(col, 2.2)
	ps.amount = amount
	ps.lifetime = 0.8
	ps.one_shot = true
	ps.explosiveness = 0.95
	ps.direction = Vector3.UP
	ps.spread = 80.0
	ps.initial_velocity_min = 0.25
	ps.initial_velocity_max = 0.75
	ps.gravity = Vector3(0, -1.2, 0)
	ps.scale_amount_min = 0.6
	ps.scale_amount_max = 1.4
	var curve = Curve.new()
	curve.add_point(Vector2(0, 1))
	curve.add_point(Vector2(1, 0))
	ps.scale_amount_curve = curve
	add_child(ps)
	ps.global_position = p + Vector3(0, 0.02, 0)
	ps.emitting = true
	get_tree().create_timer(1.4).timeout.connect(ps.queue_free)

## A ring of light that flares under a card and fades.
func _pulse(c: Node3D, col: Color) -> void:
	var ring = _ring(c.global_position, col)
	ring.scale = Vector3.ONE * 0.5
	var tw = ring.create_tween()
	tw.tween_property(ring, "scale", Vector3.ONE * 1.05, 0.3).set_trans(Tween.TRANS_BACK)

func _tint(c: Node3D, col: Color, reset := false) -> void:
	var m: StandardMaterial3D = (c.get_node("front") as MeshInstance3D).material_override
	if reset:
		m.emission = Color(1, 1, 1)
		m.emission_energy_multiplier = 0.04
		return
	m.emission = col
	m.emission_energy_multiplier = 1.4
	var tw = create_tween()
	tw.tween_property(m, "emission_energy_multiplier", 0.04, 0.9)
	tw.tween_callback(func(): m.emission = Color(1, 1, 1))

func _float(p: Vector3, t: String, col: Color, size: int) -> void:
	var d = Label3D.new()
	d.font = f_syne
	d.font_size = size
	d.pixel_size = 0.0011
	d.outline_size = 24
	d.outline_modulate = Color(0, 0, 0, 0.9)
	d.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	d.no_depth_test = true
	d.text = t
	d.modulate = col
	add_child(d)
	d.global_position = p
	d.scale = Vector3.ONE * 0.3
	var tw = d.create_tween()
	tw.tween_property(d, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK)
	tw.tween_property(d, "position", d.position + Vector3(0, 0.06, 0), 1.2)
	tw.parallel().tween_property(d, "modulate:a", 0.0, 0.8).set_delay(0.5)
	tw.tween_callback(d.queue_free)

## The hunter rises, leaps at its prey and strikes; against a Muralha it bounces off a shield.
func _attack(a: Node3D, b: Node3D, col: Color, blocked: bool) -> void:
	var home: Transform3D = a.global_transform
	var pa = home.origin
	var pb = b.global_position
	var d = pb - pa
	d.y = 0
	var dn = d.normalized()
	var strike = pb - dn * (0.2 if blocked else 0.1) + Vector3(0, 0.03, 0)
	_pulse(a, col)
	var tw = create_tween()
	tw.tween_property(a, "global_position", pa - dn * 0.05 + Vector3(0, 0.12, 0), 0.28).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	await tw.finished
	G.sfx.play("whoosh", -2.0, 0.1)
	var trail = _arc(a.global_position, strike, col, 0.01)
	tw = create_tween()
	tw.tween_property(a, "global_position", strike, 0.16).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	await tw.finished
	if blocked:
		VFX.play(self, "shield", pb + Vector3(0, 0.07, 0), 0.42, Color(1, 1, 1), 1.1)
		G.sfx.play("glass_clink", 0.0)
		_burst(strike + dn * 0.08, Color(0.6, 0.9, 1.0), 24)
		shake = 0.008
	else:
		_burst(pb, col, 44)
		_burst(pb, Color(1, 1, 1), 16)
		VFX.play(self, "claws", pb + Vector3(0, 0.06, 0), 0.4, col, 0.7)
		VFX.play(self, "impact", pb + Vector3(0, 0.05, 0), 0.5, col, 0.8)
		G.sfx.play("impact", 0.0, 0.08)
		var flash = OmniLight3D.new()
		flash.light_color = col
		flash.light_energy = 4.0
		flash.omni_range = 0.6
		add_child(flash)
		flash.global_position = pb + Vector3(0, 0.12, 0)
		flash.create_tween().tween_property(flash, "light_energy", 0.0, 0.35).finished.connect(flash.queue_free)
		shake = 0.014
		var bp = b.global_position
		var bt = create_tween()
		for k in 4:
			bt.tween_property(b, "global_position", bp + dn * 0.012 * (1 if k % 2 == 0 else -0.6), 0.04)
		bt.tween_property(b, "global_position", bp, 0.05)
	await get_tree().create_timer(0.15).timeout
	if is_instance_valid(trail):
		trail.queue_free()
	tw = create_tween()
	tw.tween_property(a, "global_transform", home, 0.32).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	await tw.finished

func _shield(b: Node3D) -> void:
	var s = MeshInstance3D.new()
	var sm = SphereMesh.new()
	sm.radius = 0.16
	sm.height = 0.16
	sm.is_hemisphere = true
	s.mesh = sm
	var m = _glow(Color(0.45, 0.8, 1.0), 0.8)
	m.albedo_color.a = 0.5
	s.material_override = m
	add_child(s)
	s.global_position = b.global_position
	s.scale = Vector3.ONE * 0.2
	show_nodes.append(s)
	var tw = s.create_tween()
	tw.tween_property(s, "scale", Vector3.ONE, 0.2).set_trans(Tween.TRANS_BACK)
	tw.tween_interval(0.8)
	tw.tween_property(s, "scale", Vector3.ONE * 1.2, 0.3)
	tw.parallel().tween_property(m, "albedo_color:a", 0.0, 0.3)

## A hunted card cracks: it dims, is shoved back and gets a red slash across it.
func _knock_out(c: Node3D) -> void:
	_dim(c, true)
	var p = c.global_position
	var out = p - center
	out.y = 0
	var tw = create_tween()
	tw.tween_property(c, "global_position", p + out.normalized() * 0.06, 0.25).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(c, "rotation:y", c.rotation.y + 0.25, 0.25)
	var x = Node3D.new()
	x.name = "slash"
	c.add_child(x)
	for k in [-1, 1]:
		var q = MeshInstance3D.new()
		var qm = QuadMesh.new()
		qm.size = Vector2(0.03, CH * 1.05)
		q.mesh = qm
		q.material_override = _glow(Color(1.0, 0.25, 0.2), 1.6)
		q.position = Vector3(0, 0, 0.004)
		q.rotation.z = k * 0.6
		x.add_child(q)
	x.scale = Vector3.ONE * 0.1
	x.create_tween().tween_property(x, "scale", Vector3.ONE, 0.18).set_trans(Tween.TRANS_BACK)
	_burst(p, Color(1.0, 0.3, 0.25), 20)
	VFX.play(self, "shatter", p + Vector3(0, 0.05, 0), 0.4, Color(1.0, 0.45, 0.4), 0.9)
	G.sfx.play("shatter", -3.0)

var eclipse_node: MeshInstance3D = null
func _eclipse(on: bool) -> void:
	if on and eclipse_node == null:
		eclipse_node = MeshInstance3D.new()
		var cm = CylinderMesh.new()
		cm.top_radius = 1.4
		cm.bottom_radius = 1.4
		cm.height = 0.001
		eclipse_node.mesh = cm
		var m = StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.albedo_color = Color(0.02, 0.0, 0.08, 0.0)
		eclipse_node.material_override = m
		add_child(eclipse_node)
		eclipse_node.global_position = center + Vector3(0, 0.0015, 0)
		create_tween().tween_property(m, "albedo_color:a", 0.6, 0.6)
	elif not on and eclipse_node:
		var e = eclipse_node
		eclipse_node = null
		var tw = create_tween()
		tw.tween_property(e.material_override, "albedo_color:a", 0.0, 0.4)
		tw.tween_callback(e.queue_free)

## Golden light over the winning card.
func _pillar(p: Vector3) -> void:
	var glow = OmniLight3D.new()
	glow.light_color = Color(1.0, 0.8, 0.4)
	glow.light_energy = 0.0
	glow.omni_range = 0.9
	add_child(glow)
	glow.global_position = p + Vector3(0, 0.18, 0)
	show_nodes.append(glow)
	glow.create_tween().tween_property(glow, "light_energy", 3.0, 0.3)
	var ring = _ring(p, Color(1.0, 0.8, 0.35))
	ring.scale = Vector3.ONE * 0.3
	ring.create_tween().tween_property(ring, "scale", Vector3.ONE * 1.25, 0.4).set_trans(Tween.TRANS_BACK)

# ---------------- explaining a round ----------------
func _who(p: int) -> String:
	return "Você" if p == 0 else R.players[p].name

func _sp(s: String) -> String:
	return G.SP[s].n

func _wait_step(sec: float) -> void:
	skip_step = false
	var t = 0.0
	while t < sec and not skip_step:
		await get_tree().process_frame
		t += get_process_delta_time()
	skip_step = false

func _away() -> Vector3:
	return -seat_dirs[0]

func _num_label(p: int, v: int) -> Label3D:
	var l = Label3D.new()
	l.font = f_syne
	l.font_size = 120
	l.pixel_size = 0.0011
	l.outline_size = 26
	l.outline_modulate = Color(0, 0, 0, 0.9)
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	l.text = str(v)
	l.position = slot_pos(p) + _away() * 0.165 + Vector3(0, 0.03, 0)
	add_child(l)
	l.scale = Vector3.ONE * 0.2
	create_tween().tween_property(l, "scale", Vector3.ONE, 0.25).set_trans(Tween.TRANS_BACK)
	return l

func _change_label(l: Label3D, from: int, to: int) -> void:
	l.text = str(to)
	l.modulate = Color(0.55, 1.0, 0.55) if to > from else Color(1.0, 0.5, 0.45)
	l.scale = Vector3.ONE * 1.5
	create_tween().tween_property(l, "scale", Vector3.ONE, 0.3)
	var d = Label3D.new()
	d.font = f_syne
	d.font_size = 90
	d.pixel_size = 0.0011
	d.outline_size = 20
	d.outline_modulate = Color(0, 0, 0, 0.9)
	d.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	d.no_depth_test = true
	d.text = ("+" if to > from else "") + str(to - from)
	d.modulate = l.modulate
	d.position = l.position + Vector3(0, 0.05, 0) + Vector3(-_away().z, 0, _away().x) * 0.15
	add_child(d)
	var tw = d.create_tween()
	tw.tween_property(d, "position", d.position + Vector3(0, 0.08, 0), 1.4)
	tw.parallel().tween_property(d, "modulate:a", 0.0, 1.4).set_delay(0.6)
	tw.tween_callback(d.queue_free)

func _tag(p: Vector3, t: String, col: Color) -> void:
	var l = Label3D.new()
	l.font = f_syne
	l.font_size = 64
	l.pixel_size = 0.0011
	l.outline_size = 18
	l.outline_modulate = Color(0, 0, 0, 0.9)
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	l.text = t
	l.modulate = col
	l.position = p + Vector3(0, 0.03, 0)
	add_child(l)
	show_nodes.append(l)

func _dim(c: Node3D, on: bool) -> void:
	var m: StandardMaterial3D = (c.get_node("front") as MeshInstance3D).material_override
	m.albedo_color = Color(0.28, 0.28, 0.3) if on else Color(1, 1, 1)
	m.emission_energy_multiplier = 0.0 if on else 0.04

func _glow(col: Color, energy := 2.5) -> StandardMaterial3D:
	var m = StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.albedo_color = col * energy
	m.albedo_color.a = 0.9
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.no_depth_test = true
	return m

## A glowing ring that pulses under a card on the table.
func _ring(p: Vector3, col: Color) -> MeshInstance3D:
	var ring = MeshInstance3D.new()
	var tm = TorusMesh.new()
	tm.inner_radius = 0.15
	tm.outer_radius = 0.165
	tm.rings = 48
	ring.mesh = tm
	ring.material_override = _glow(col, 1.6)
	add_child(ring)
	ring.global_position = Vector3(p.x, center.y + 0.006, p.z)
	var tw = ring.create_tween().set_loops()
	tw.tween_property(ring, "scale", Vector3.ONE * 1.08, 0.45).set_trans(Tween.TRANS_SINE)
	tw.tween_property(ring, "scale", Vector3.ONE * 0.96, 0.45).set_trans(Tween.TRANS_SINE)
	show_nodes.append(ring)
	return ring

## A curved arrow of light drawn over the table from one card to another.
func _arc(a: Vector3, b: Vector3, col: Color, w: float) -> MeshInstance3D:
	var mi = MeshInstance3D.new()
	var im = ImmediateMesh.new()
	mi.mesh = im
	mi.material_override = _glow(col, 1.8)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	show_nodes.append(mi)
	var d = (b - a)
	d.y = 0
	var side = Vector3(-d.z, 0, d.x).normalized() * d.length() * 0.18
	# shorten both ends so the arrow goes from card edge to card edge
	var a2 = a + d.normalized() * 0.09 + Vector3(0, 0.03, 0)
	var b2 = b - d.normalized() * 0.11 + Vector3(0, 0.03, 0)
	var tw = mi.create_tween()
	tw.tween_method(func(k: float): _draw_arc(im, a2, b2, side, w, k), 0.0, 1.0, 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	return mi

func _draw_arc(im: ImmediateMesh, a: Vector3, b: Vector3, side: Vector3, w: float, k: float) -> void:
	im.clear_surfaces()
	if k <= 0.02:
		return
	var cp = cam.global_position
	var pts: Array = []
	var steps = 28
	for i in steps + 1:
		var u = float(i) / steps * k
		pts.append(a.lerp(b, u) + side * sin(u * PI) + Vector3(0, sin(u * PI) * 0.06, 0))
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in pts.size():
		var p: Vector3 = pts[i]
		var t: Vector3 = (pts[min(i + 1, steps)] - pts[max(i - 1, 0)]).normalized()
		var sd = t.cross(cp - p).normalized() * w * (0.5 + 0.5 * sin(float(i) / steps * PI * 0.5 + 0.5))
		im.surface_add_vertex(p - sd)
		im.surface_add_vertex(p + sd)
	im.surface_end()
	var tip: Vector3 = pts[steps]
	var dir: Vector3 = (pts[steps] - pts[steps - 1]).normalized()
	var s2 = dir.cross(cp - tip).normalized()
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	im.surface_add_vertex(tip + dir * w * 3.2)
	im.surface_add_vertex(tip - s2 * w * 2.6)
	im.surface_add_vertex(tip + s2 * w * 2.6)
	im.surface_end()

func _banner(step: int, title: String, body: String) -> void:
	var names = ["Revelação", "1 · Efeitos", "2 · Caça", "3 · Número"]
	var parts: Array = []
	for i in names.size():
		if i == step:
			parts.append("[color=#f0c35a]%s[/color]" % names[i])
		else:
			parts.append("[color=#8a8298]%s[/color]" % names[i])
	b_steps.text = "[center]" + "   ›   ".join(parts) + "[/center]"
	b_title.text = title
	b_body.text = body
	banner.visible = true
	banner.modulate.a = 0.0
	create_tween().tween_property(banner, "modulate:a", 1.0, 0.2)

## What the card you point at does, and how its species fares against the rivals at this table.
func _update_preview() -> void:
	var s0 = seats[0]
	var i = s0.hover if s0.hover >= 0 else s0.sel
	var id = ""
	var from_hand = false
	if state == "pick" and i >= 0 and i < R.players[0].hand.size():
		id = R.players[0].hand[i]
		from_hand = true
	elif state == "pick" and table_hover and is_instance_valid(table_hover):
		id = table_hover.get_meta("id")
	if id == "":
		preview.visible = false
		return
	var c: Dictionary = G.by_id[id]
	pv_tex.texture = tex[c.id]
	pv_wheel.set_focus(c.s)
	var t = "[font_size=26][b]%s[/b][/font_size]\n" % c.n
	if not from_hand:
		if pot_nodes.has(table_hover):
			t += "[color=#f0c35a]No Vórtice:[/color] dá +1 a cada carta %s revelada. Quem vencer a próxima rodada leva.\n" % _sp(c.s)
		else:
			for p in relic_nodes.size():
				if relic_nodes[p].has(table_hover):
					t += "[color=#7fc0ff]Relíquia de %s[/color] (funciona toda rodada)\n" % _who(p)
	t += "Número [b]%d[/b] · [color=#%s]%s[/color]\n" % [c.f, G.SP[c.s].c.to_html(false), _sp(c.s)]
	var hl: Array = []
	for s in G.hunts_list(c.s):
		hl.append("[color=#%s]%s[/color]" % [G.SP[s].c.to_html(false), _sp(s)])
	var hb: Array = []
	for s in G.hunted_by(c.s):
		hb.append("[color=#%s]%s[/color]" % [G.SP[s].c.to_html(false), _sp(s)])
	t += "[color=#7dff8a]Caça:[/color] %s\n[color=#ff7a6a]É caçada por:[/color] %s\n" % [", ".join(hl), ", ".join(hb)]
	if c.a != "":
		var A: Dictionary = G.AB[c.a]
		t += "[color=#%s][b]%s[/b][/color] — %s\n" % ["7fc0ff" if A.k == "fld" else "d8b6ff", A.n, A.d]
	if from_hand:
		var bonus: Array = []
		for rid in R.players[0].relics:
			var RA: Dictionary = G.AB[G.by_id[rid].a]
			if RA.has("sp") and RA.sp == c.s and G.by_id[rid].a != "esc":
				bonus.append("+2 da sua Relíquia %s" % RA.n)
		var same = 0
		for pc in R.pot:
			if G.by_id[pc.c].s == c.s:
				same += 1
		if same > 0:
			bonus.append("+%d do Vórtice" % same)
		if bonus.size() > 0:
			t += "[color=#7dff8a]Nesta rodada:[/color] %s\n" % ", ".join(bonus)
		for j in range(1, R.players.size()):
			var rp: Dictionary = R.players[j]
			var bits: Array = []
			for s in rp.sp:
				var col = G.SP[s].c.to_html(false)
				var wall = c.s == "hum" and R.has_relic(0, "esc") != ""
				if G.dominates(c.s, s):
					bits.append("você caça [color=#%s]%s[/color]" % [col, _sp(s)])
				elif G.dominates(s, c.s) and not wall:
					bits.append("[color=#%s]%s[/color] caça você" % [col, _sp(s)])
				else:
					bits.append("[color=#%s]%s[/color]: vale o número" % [col, _sp(s)])
			var rel = ""
			if rp.relics.size() > 0:
				rel = " · Relíquias: " + ", ".join(rp.relics.map(func(x): return G.AB[G.by_id[x].a].n))
			t += "[color=#b9b0c8]Contra %s:[/color] %s%s\n" % [rp.name, " · ".join(bits), rel]
	pv_text.text = t
	preview.visible = true

## What would happen if you played this card now, against the cards already on the table.
func _prediction(id: String) -> String:
	var hyp = plays.duplicate()
	hyp[0] = id
	var unknown: Array = []
	for j in range(1, hyp.size()):
		if hyp[j] == null:
			unknown.append(j)
	var c: Dictionary = G.by_id[id]
	var t = ""
	if unknown.is_empty():
		var ev = R.evaluate(hyp)
		var hunt: Dictionary = ev.steps.filter(func(st): return st.k == "hunt")[0]
		var why = ""
		for pr in hunt.pairs:
			if pr.b == 0:
				why = "%s de %s caça sua carta." % [_sp(G.by_id[hyp[pr.a]].s), _who(pr.a)]
		if why == "":
			var caught: Array = []
			for pr in hunt.pairs:
				if pr.a == 0:
					caught.append(_who(pr.b))
			if caught.size() > 0:
				why = "Você caça %s." % ", ".join(caught)
			var nums: Array = []
			for r in ev.rows:
				if not r.out:
					nums.append("%s %d" % [_who(r.p), r.f])
			why += (" " if why != "" else "") + "Número: " + " × ".join(nums)
		if ev.winner == 0:
			t += "[font_size=24][color=#5aff7a][b]VOCÊ VENCE[/b][/color][/font_size]\n"
		elif ev.tie.has(0):
			t += "[font_size=24][color=#ffd060][b]EMPATE[/b][/color][/font_size]\n"
		else:
			t += "[font_size=24][color=#ff6a5a][b]VOCÊ PERDE[/b][/color][/font_size]\n"
		t += why + "\n"
	else:
		for j in range(1, hyp.size()):
			if hyp[j] != null:
				var o: Dictionary = G.by_id[hyp[j]]
				var res = ""
				if G.dominates(c.s, o.s):
					res = "[color=#5aff7a]você caça[/color]"
				elif G.dominates(o.s, c.s):
					res = "[color=#ff6a5a]te caça[/color]"
				else:
					res = "número %d × %d" % [c.f, o.f]
				t += "Contra %s de %s: %s\n" % [o.n, _who(j), res]
		var risk: Array = []
		for j in unknown:
			for s2 in R.players[j].sp:
				if G.dominates(s2, c.s):
					risk.append("%s pode jogar %s" % [R.players[j].name, _sp(s2)])
		if risk.size() > 0:
			t += "[color=#ffb060]Cuidado: %s, que caça a sua.[/color]\n" % ", ".join(risk)
	return t

# ---------------- duel UI ----------------
func set_msg(t: String) -> void:
	msg.text = t

func _update_top() -> void:
	for ch in top_box.get_children():
		top_box.remove_child(ch)
		ch.free()
	for p in R.players:
		var l = RichTextLabel.new()
		l.bbcode_enabled = true
		l.fit_content = true
		l.autowrap_mode = TextServer.AUTOWRAP_OFF
		l.scroll_active = false
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.add_theme_font_override("normal_font", f_syne)
		l.add_theme_font_size_override("normal_font_size", 26)
		l.add_theme_constant_override("outline_size", 8)
		l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.75))
		var col = "f0c35a" if p.me else "efe8f8"
		var sp: Array = []
		for s2 in p.sp:
			sp.append("[color=#%s]%s[/color]" % [G.SP[s2].c.to_html(false), G.SP[s2].n])
		var sc = shown_score[R.players.find(p)] if shown_score.size() == R.players.size() else R.score(p)
		l.text = "[color=#%s]%s  %d/%d[/color]\n[font_size=17]%s[/font_size]" % [col, p.name, sc, R.target, " · ".join(sp)]
		top_box.add_child(l)

func _btn(t: String) -> Button:
	var b = Button.new()
	b.text = t
	b.add_theme_font_override("font", f_syne)
	b.add_theme_font_size_override("font_size", 26)
	var sb = StyleBoxFlat.new()
	sb.bg_color = Color(0.94, 0.76, 0.35)
	sb.set_corner_radius_all(30)
	sb.content_margin_left = 28
	sb.content_margin_right = 28
	sb.content_margin_top = 12
	sb.content_margin_bottom = 12
	b.add_theme_stylebox_override("normal", sb)
	var sbh = sb.duplicate()
	sbh.bg_color = Color(1.0, 0.86, 0.5)
	b.add_theme_stylebox_override("hover", sbh)
	b.add_theme_stylebox_override("pressed", sbh)
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	b.add_theme_color_override("font_color", Color(0.1, 0.06, 0.02))
	b.add_theme_color_override("font_hover_color", Color(0.1, 0.06, 0.02))
	return b

func _panel(min_w := 560.0) -> PanelContainer:
	var p = PanelContainer.new()
	var sb = StyleBoxFlat.new()
	sb.bg_color = Color(0.07, 0.05, 0.1, 0.94)
	sb.border_color = Color(0.94, 0.76, 0.35)
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(18)
	sb.content_margin_left = 28
	sb.content_margin_right = 28
	sb.content_margin_top = 22
	sb.content_margin_bottom = 22
	p.add_theme_stylebox_override("panel", sb)
	p.custom_minimum_size = Vector2(min_w, 0)
	p.set_anchors_preset(Control.PRESET_CENTER)
	p.grow_horizontal = Control.GROW_DIRECTION_BOTH
	p.grow_vertical = Control.GROW_DIRECTION_BOTH
	return p

func _build_ui() -> void:
	ui = CanvasLayer.new()
	ui.layer = 6
	add_child(ui)
	var root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.add_child(root)
	top_box = HBoxContainer.new()
	top_box.position = Vector2(28, 18)
	top_box.add_theme_constant_override("separation", 34)
	root.add_child(top_box)
	msg = Label.new()
	msg.anchor_left = 0.15
	msg.anchor_right = 0.85
	msg.anchor_top = 0.0
	msg.offset_top = 64
	msg.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	msg.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	msg.add_theme_font_override("font", f_fig)
	msg.add_theme_font_size_override("font_size", 26)
	msg.add_theme_constant_override("outline_size", 8)
	msg.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	msg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(msg)
	play_btn = _btn("Jogar carta")
	play_btn.anchor_left = 1.0
	play_btn.anchor_right = 1.0
	play_btn.anchor_top = 1.0
	play_btn.anchor_bottom = 1.0
	play_btn.offset_left = -270
	play_btn.offset_top = -110
	play_btn.offset_right = -40
	play_btn.offset_bottom = -40
	play_btn.visible = false
	play_btn.pressed.connect(func(): _play(seats[0].sel))
	root.add_child(play_btn)
	var help_btn = _btn("?  Regras")
	help_btn.anchor_left = 1.0
	help_btn.anchor_right = 1.0
	help_btn.offset_left = -220
	help_btn.offset_top = 14
	help_btn.offset_right = -28
	help_btn.offset_bottom = 70
	root.add_child(help_btn)
	rules_panel = _panel(1100)
	var rh = HBoxContainer.new()
	rh.add_theme_constant_override("separation", 24)
	rules_panel.add_child(rh)
	var rw = HuntWheel.new()
	rw.font = f_fig
	rw.custom_minimum_size = Vector2(340, 340)
	rw.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	rh.add_child(rw)
	var rv = VBoxContainer.new()
	rv.add_theme_constant_override("separation", 10)
	rh.add_child(rv)
	var rt = Label.new()
	rt.text = "Como se joga"
	rt.add_theme_font_override("font", f_syne)
	rt.add_theme_font_size_override("font_size", 40)
	rv.add_child(rt)
	var rb = RichTextLabel.new()
	rb.bbcode_enabled = true
	rb.fit_content = true
	rb.custom_minimum_size = Vector2(680, 0)
	rb.add_theme_font_override("normal_font", f_fig)
	rb.add_theme_font_override("bold_font", f_syne)
	rb.add_theme_font_size_override("normal_font_size", 21)
	rb.add_theme_font_size_override("bold_font_size", 21)
	rb.text = """Cada um joga uma carta, [b]um depois do outro, com a carta aberta[/b]. Quem venceu a rodada anterior joga primeiro; quem joga depois vê a mesa e responde.
[b][color=#d8b6ff]1 · Efeitos[/color][/b]  Relíquias, Vórtice e habilidades mudam os números.
[b][color=#7dff8a]2 · Caça[/color][/b]  Cada espécie caça outras duas (círculo ao lado). Carta caçada sai da rodada, [b]não importa o número[/b].
[b][color=#f0c35a]3 · Número[/color][/b]  Entre as que sobraram, o maior número vence.

Quem vence leva [b]todas as cartas da mesa[/b]: cada uma vale 1 ponto. Faça %d pontos.
[b][color=#7fc0ff]Ícone quadrado[/color][/b]: ao ganhar a carta, ela pode virar [b]Relíquia[/b] e funcionar toda rodada (máximo 2). Ícone redondo: funciona só quando é jogada.
[b]Empate:[/b] as cartas ficam no Vórtice, dão +1 à mesma espécie e o próximo vencedor leva todas.

[b]Estratégia:[/b] jogar por último é vantagem, você vê tudo. Jogar primeiro é perigoso: escolha uma carta que as espécies do rival não caçam (as espécies de cada um aparecem no placar). Guarde as cartas fortes e jogue as fracas quando a rodada estiver perdida.""" % R.target
	rv.add_child(rb)
	var close = _btn("Entendi")
	close.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	close.pressed.connect(func(): rules_panel.visible = false)
	rv.add_child(close)
	rules_panel.visible = not G.save.get("seen_rules4", false)
	help_btn.pressed.connect(func(): rules_panel.visible = not rules_panel.visible)
	root.add_child(rules_panel)
	if rules_panel.visible:
		G.save.seen_rules4 = true
		G.persist()
	# banner that explains each step of a round
	banner = _panel(760)
	banner.anchor_top = 0.0
	banner.anchor_bottom = 0.0
	banner.offset_top = 78
	banner.offset_bottom = 78
	banner.grow_vertical = Control.GROW_DIRECTION_END
	banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var bv = VBoxContainer.new()
	bv.add_theme_constant_override("separation", 6)
	banner.add_child(bv)
	b_steps = RichTextLabel.new()
	b_steps.bbcode_enabled = true
	b_steps.fit_content = true
	b_steps.add_theme_font_override("normal_font", f_syne)
	b_steps.add_theme_font_size_override("normal_font_size", 22)
	b_steps.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bv.add_child(b_steps)
	b_title = Label.new()
	b_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b_title.add_theme_font_override("font", f_syne)
	b_title.add_theme_font_size_override("font_size", 30)
	b_title.add_theme_color_override("font_color", Color(1.0, 0.86, 0.5))
	bv.add_child(b_title)
	b_body = Label.new()
	b_body.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b_body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b_body.custom_minimum_size = Vector2(840, 0)
	b_body.add_theme_font_override("font", f_fig)
	b_body.add_theme_font_size_override("font_size", 22)
	bv.add_child(b_body)
	b_hint = Label.new()
	b_hint.text = "toque para avançar"
	b_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	b_hint.add_theme_font_override("font", f_fig)
	b_hint.add_theme_font_size_override("font_size", 15)
	b_hint.add_theme_color_override("font_color", Color(0.65, 0.6, 0.72))
	bv.add_child(b_hint)
	banner.visible = false
	root.add_child(banner)
	# big announcements in the middle of the screen
	callout = VBoxContainer.new()
	callout.set_anchors_preset(Control.PRESET_CENTER)
	callout.anchor_top = 0.42
	callout.anchor_bottom = 0.42
	callout.grow_horizontal = Control.GROW_DIRECTION_BOTH
	callout.grow_vertical = Control.GROW_DIRECTION_BOTH
	callout.custom_minimum_size = Vector2(1100, 0)
	callout.offset_left = -550
	callout.offset_right = 550
	callout.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var ct = Label.new()
	ct.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ct.add_theme_font_override("font", f_syne)
	ct.add_theme_font_size_override("font_size", 62)
	ct.add_theme_constant_override("outline_size", 16)
	ct.add_theme_color_override("font_outline_color", Color(0.05, 0.02, 0.08, 0.95))
	callout.add_child(ct)
	var cb = Label.new()
	cb.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cb.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	cb.add_theme_font_override("font", f_fig)
	cb.add_theme_font_size_override("font_size", 28)
	cb.add_theme_constant_override("outline_size", 10)
	cb.add_theme_color_override("font_outline_color", Color(0.05, 0.02, 0.08, 0.95))
	callout.add_child(cb)
	callout.set_meta("t", ct)
	callout.set_meta("b", cb)
	callout.visible = false
	root.add_child(callout)
	# cards already on the table this round
	mesa = HBoxContainer.new()
	mesa.position = Vector2(24, 84)
	mesa.add_theme_constant_override("separation", 10)
	mesa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mesa.visible = false
	root.add_child(mesa)
	# hunting circle shown during the hunt step
	show_wheel = HuntWheel.new()
	show_wheel.font = f_fig
	show_wheel.anchor_top = 0.5
	show_wheel.anchor_bottom = 0.5
	show_wheel.offset_left = 20
	show_wheel.offset_right = 300
	show_wheel.offset_top = -100
	show_wheel.offset_bottom = 180
	show_wheel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	show_wheel.visible = false
	root.add_child(show_wheel)
	# what the card you point at does
	preview = _panel(400)
	preview.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	preview.anchor_left = 1.0
	preview.anchor_right = 1.0
	preview.offset_left = -430
	preview.offset_right = -22
	preview.offset_top = 86
	preview.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	preview.grow_vertical = Control.GROW_DIRECTION_END
	preview.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var pvb = VBoxContainer.new()
	pvb.add_theme_constant_override("separation", 8)
	preview.add_child(pvb)
	var pvh = HBoxContainer.new()
	pvh.add_theme_constant_override("separation", 10)
	pvb.add_child(pvh)
	pv_tex = TextureRect.new()
	pv_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pv_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	pv_tex.custom_minimum_size = Vector2(196, 274)
	pvh.add_child(pv_tex)
	pv_wheel = HuntWheel.new()
	pv_wheel.font = f_fig
	pv_wheel.radius_k = 0.3
	pv_wheel.custom_minimum_size = Vector2(150, 150)
	pv_wheel.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	pvh.add_child(pv_wheel)
	pv_text = RichTextLabel.new()
	pv_text.bbcode_enabled = true
	pv_text.fit_content = true
	pv_text.custom_minimum_size = Vector2(360, 0)
	pv_text.add_theme_font_override("normal_font", f_fig)
	pv_text.add_theme_font_override("bold_font", f_syne)
	pv_text.add_theme_font_size_override("normal_font_size", 18)
	pv_text.add_theme_font_size_override("bold_font_size", 18)
	pv_text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pvb.add_child(pv_text)
	preview.visible = false
	root.add_child(preview)
	# choosing a Relíquia after a win
	relic_panel = _panel(900)
	var rpv = VBoxContainer.new()
	rpv.add_theme_constant_override("separation", 12)
	relic_panel.add_child(rpv)
	var rpt = Label.new()
	rpt.text = "Escolha uma Relíquia"
	rpt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	rpt.add_theme_font_override("font", f_syne)
	rpt.add_theme_font_size_override("font_size", 38)
	rpt.add_theme_color_override("font_color", Color(1.0, 0.86, 0.5))
	rpv.add_child(rpt)
	var rps = Label.new()
	rps.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	rps.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	rps.custom_minimum_size = Vector2(840, 0)
	rps.add_theme_font_override("font", f_fig)
	rps.add_theme_font_size_override("font_size", 21)
	rpv.add_child(rps)
	var rpb = HBoxContainer.new()
	rpb.alignment = BoxContainer.ALIGNMENT_CENTER
	rpb.add_theme_constant_override("separation", 22)
	rpv.add_child(rpb)
	relic_panel.set_meta("box", rpb)
	relic_panel.set_meta("sub", rps)
	relic_panel.visible = false
	root.add_child(relic_panel)
	result_panel = _panel(520)
	var v = VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	result_panel.add_child(v)
	var title = Label.new()
	title.add_theme_font_override("font", f_syne)
	title.add_theme_font_size_override("font_size", 52)
	title.add_theme_color_override("font_color", Color(1.0, 0.82, 0.35))
	v.add_child(title)
	var body = Label.new()
	body.add_theme_font_override("font", f_fig)
	body.add_theme_font_size_override("font_size", 24)
	v.add_child(body)
	var again = _btn("Revanche")
	v.add_child(again)
	var leave = _btn("Voltar para a cantina")
	v.add_child(leave)
	result_panel.set_meta("title", title)
	result_panel.set_meta("body", body)
	result_panel.visible = false
	again.pressed.connect(func(): G.main.rematch())
	leave.pressed.connect(func(): finished.emit(R.game_over().has(0)))
	root.add_child(result_panel)

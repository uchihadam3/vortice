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
var trap_nodes: Array = []      # per player: Táticas set face down, kept until activated
var sprung: Array = []          # per player: the Tática activated this round (its node) or null
var local_nodes: Array = []     # per player: their Local in play (or null)
var sombra = false              # no Being fits your crystals: any card goes face down as a Sombra
signal prep_done(h: int)        # fan index of the support card you set, -1 = pass
signal trap_answer(yes: bool)
var trap_panel: PanelContainer
var pass_btn: Button
var crystal_box: VBoxContainer
var crystal_lbl: Label
var crystal_sub: Label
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
	ground = table.pos
	center = table.pos + Vector3(0, 0.82, 0)
	var players: Array = [{"name": "Você", "me": true, "deck": G.player_deck(), "sp": []}]
	players[0].sp = G.deck_species(players[0].deck)
	var dirs: Array = [_dir(table.seats[me_seat] - table.pos)]
	var bodies: Array = []
	me_body = Alien.new()
	add_child(me_body)
	me_body.build({"s": "hum", "skin": "#c58c62", "cloth": "#1f2f48", "acc": "", "fp": true})
	bodies.append(me_body)
	for r in rivals:
		var info: Dictionary = G.NPCS[r.id]
		players.append({"name": info.n, "npc": r.id, "me": false, "deck": G.deck_of(info.deck, info.get("arq", [])), "sp": info.deck, "style": Rules.style_of(info.get("arq", []))})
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
		local_nodes.append(null)
		trap_nodes.append([])
	R = Rules.new()
	R.setup(players)
	if tutorial:
		R.crystal_bonus = 2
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
	front.material_override = _face_mat(id)
	front.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(front)
	var back = MeshInstance3D.new()
	back.mesh = q
	back.material_override = _card_mat(back_tex)
	back.rotation.y = PI
	back.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(back)
	return n

## Card faces load on demand: only the cards that are really on this table use memory.
func _tex(id: String) -> Texture2D:
	if id == "":
		return back_tex
	if not tex.has(id):
		tex[id] = load("res://assets/cards/%s.png" % id)
	return tex[id]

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
	(n.get_node("front") as MeshInstance3D).material_override = _face_mat(id)

const FOIL := preload("res://shaders/foil.gdshader")
## A card face; Épicas get a shining frame, Lendárias and your Brilhante copies shine all over.
func _face_mat(id: String) -> StandardMaterial3D:
	var m = _card_mat(_tex(id))
	if id == "":
		return m
	var c: Dictionary = G.by_id.get(id, {})
	var full = c.get("r", "C") == "L" or G.save.get("foil", {}).get(id, 0) > 0
	if full or c.get("r", "C") == "R":
		var f = ShaderMaterial.new()
		f.shader = FOIL
		f.set_shader_parameter("face", _tex(id))
		f.set_shader_parameter("full", full)
		f.set_shader_parameter("strength", 0.55 if full else 0.7)
		m.next_pass = f
	return m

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

## Táticas wait face down beside the Being slot (k = 0, 1); k = 2 is where support cards land before moving.
func trap_pos(i: int, k: int) -> Vector3:
	var d: Vector3 = seat_dirs[i]
	var perp = Vector3(-d.z, 0, d.x)
	return center + d * (0.42 + k * 0.05) + perp * (-0.21 - k * 0.12) + Vector3(0, 0.003 + k * 0.002, 0)

func local_pos(i: int) -> Vector3:
	var d: Vector3 = seat_dirs[i]
	var perp = Vector3(-d.z, 0, d.x)
	return center + d * 0.16 + perp * 0.22 + Vector3(0, 0.004, 0)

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
func _skill(p: int) -> int:
	var npc = R.players[p].get("npc", "")
	return G.NPCS[npc].get("skill", 6) if G.NPCS.has(npc) else 6

func _next_round() -> void:
	rounds += 1
	seats[0].sel = -1
	seats[0].hover = -1
	if shown_score.is_empty():
		for i in R.players.size():
			shown_score.append(R.total(i))
	var before: Array = R.players.map(func(p): return p.hand.size())
	R.start_round()
	play_btn.visible = false
	pass_btn.visible = false
	order = R.turn_order()
	plays = []
	plays.resize(seats.size())
	slots = []
	slots.resize(seats.size())
	sprung = []
	sprung.resize(seats.size())
	turn_i = 0
	_update_mesa()
	_update_top()
	# from the second round on, everyone draws one card from their own deck
	var drew = false
	for i in R.players.size():
		if R.players[i].hand.size() > before[i]:
			var c2 = make_card(R.players[i].hand.back() if i == 0 else "")
			add_child(c2)
			seats[i].draw_from(pile_pos(i), c2, flat_basis(seat_dirs[i], false))
			drew = true
	if drew:
		await get_tree().create_timer(0.9).timeout
	_sync_my_fan()
	_crystal_pop()
	for i in range(1, seats.size()):
		seats[i].body.react("Spell_Simple_Idle" if randf() < 0.5 else "Idle_Talking", 0.7)
	_advance()

## Crystals you still have this round (the Being you played is paid when the round is resolved).
func _cr_left(i: int) -> int:
	var cr: int = R.players[i].crystals
	if plays.size() > i and plays[i] != null and not plays[i].shadow:
		cr -= G.by_id[plays[i].c].c
	return cr

## After a player's Being: one support card (Tática face down and kept, Artefato or Local face up).
func _place_support(i: int, idx: int, id: String) -> void:
	var c: Dictionary = G.by_id[id]
	var s = seats[i]
	var res = R.prepare(i, id)
	if c.t == "tatica":
		var k = trap_nodes[i].size()
		var node = await s.play_from_fan(idx, trap_pos(i, k), flat_basis(seat_dirs[i], false))
		set_face(node, "")
		node.set_meta("id", "")
		node.set_meta("secret", id)
		trap_nodes[i].append(node)
		G.sfx.play("card_place", -2.0)
		_callout("TÁTICA BAIXADA", "%s guardou uma Tática virada para baixo" % _who(i), Color(0.8, 0.6, 1.0))
		await _wait_step(1.0)
		return
	var node2 = await s.play_from_fan(idx, trap_pos(i, 2), flat_basis(seat_dirs[0], true))
	set_face(node2, id)
	var col: Color = Color("#f0b84a") if c.t == "artefato" else Color("#4ad0a0")
	_pulse(node2, col)
	VFX.play(self, "magic_circle", node2.global_position + Vector3(0, 0.005, 0), 0.34, col, 1.3, true)
	G.sfx.play("relic", -3.0, 0.0)
	_callout(c.n.to_upper(), "%s de %s: %s" % [G.TYPES[c.t], _who(i), c.txt], col)
	if res.dropped != "":
		_relic_down(i, res.dropped)
	if c.t == "artefato":
		relic_nodes[i].append(node2)
		_layout_relics(i)
	else:
		if local_nodes[i] != null and is_instance_valid(local_nodes[i]):
			seats[i].slide(local_nodes[i], local_nodes[i].global_transform, true)
		local_nodes[i] = node2
		seats[i].slide(node2, Transform3D(flat_basis(seat_dirs[0], true), local_pos(i)))
	await _wait_step(1.4)
	_update_top()

func _npc_support(i: int, rec: Dictionary) -> void:
	var sup = R.ai_support(i, 0 if rec.shadow else G.by_id[rec.c].c, rec.c) if not tut else ""
	if sup == "":
		return
	seats[i].body.react("Interact", 1.0)
	await _place_support(i, randi() % max(1, seats[i].fan.size()), sup)

func _my_support() -> void:
	if not _has_support_play():
		return
	state = "prep"
	seats[0].sel = -1
	set_msg("Quer baixar uma carta de apoio? Tática fica virada para baixo até você ativar. Ou toque em Passar.")
	pass_btn.visible = true
	_mark_playable()
	if tut and rounds == 2:
		tut.prep_start(rounds)
	var h: int = await prep_done
	pass_btn.visible = false
	play_btn.visible = false
	_mark_playable(true)
	if tut:
		tut.hide_coach()
	state = "anim"
	if h >= 0:
		var id: String = seats[0].fan[h].get_meta("id")
		await _place_support(0, h, id)
		_update_crystals()

func _has_support_play() -> bool:
	for c in seats[0].fan:
		if _why_not(c.get_meta("id"), "prep") == "":
			return true
	return false

## Why a card in your hand cannot be used right now ("" = it can).
func _why_not(id: String, st := "") -> String:
	if st == "":
		st = state
	var c: Dictionary = G.by_id[id]
	var cr: int = _cr_left(0)
	if st == "prep":
		if c.t == "ser":
			return "Agora só cartas de apoio: Tática, Artefato ou Local. Ou toque em Passar."
		if c.c > cr:
			return "%s custa %d cristais; sobraram %d." % [c.n, c.c, cr]
		if c.t == "tatica" and R.players[0].traps.size() >= R.MAX_TRAPS:
			return "Você já tem %d Táticas guardadas na mesa." % R.MAX_TRAPS
		return ""
	if sombra:
		return ""
	if c.t != "ser":
		return "Primeiro jogue um Ser. Depois dele você pode baixar uma carta de apoio."
	if c.c > cr:
		return "%s custa %d cristais; você tem %d." % [c.n, c.c, cr]
	return ""

## Cards you cannot use right now look darker in your hand.
func _mark_playable(reset := false) -> void:
	for c in seats[0].fan:
		var m: StandardMaterial3D = (c.get_node("front") as MeshInstance3D).material_override
		var ok = reset or _why_not(c.get_meta("id")) == ""
		m.albedo_color = Color(1, 1, 1) if ok else Color(0.34, 0.34, 0.4)
		m.emission = Color(1, 1, 1)
		m.emission_energy_multiplier = 0.04 if reset or not ok else 0.12

## Players lay their Beings one after another, face up; whoever plays later sees everything before them.
func _advance() -> void:
	while turn_i < order.size():
		var p: int = order[turn_i]
		if p == 0:
			state = "pick"
			sombra = not R.players[0].hand.any(func(x): return R.card(x).t == "ser" and R.can_pay(0, x))
			_mark_playable()
			_update_preview()
			_update_crystals()
			if sombra:
				set_msg("Nenhum Ser cabe nos seus %d cristais: jogue qualquer carta virada para baixo (Sombra, número 0)." % R.players[0].crystals)
			elif turn_i == 0:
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
		var rec: Dictionary
		var forced: String = tut.npc_card(rounds) if tut else ""
		if forced != "" and R.players[p].hand.has(forced):
			rec = R.play_record(p, forced)
		else:
			rec = R.ai_pick(p, known, _skill(p))
		plays[p] = rec
		await _npc_play(p, rec)
		if rec.shadow:
			set_msg("%s jogou uma Sombra: carta virada, número 0." % R.players[p].name)
		else:
			var c: Dictionary = G.by_id[rec.c]
			set_msg("%s jogou %s · %s %d" % [R.players[p].name, c.n, _sp(c.s), c.f + rec.boost])
		_update_mesa()
		await _npc_support(p, rec)
		turn_i += 1
		await get_tree().create_timer(0.5).timeout
	await get_tree().create_timer(0.4).timeout
	await _reveal()

## Autotest helpers: play the first card that is allowed, or pass the support step.
func auto_play() -> void:
	var fan: Array = seats[0].fan
	for i in fan.size():
		var id: String = fan[i].get_meta("id")
		if tut and tut.forced != "" and id != tut.forced:
			continue
		if _why_not(id) == "":
			_confirm(i)
			return

func auto_prep() -> void:
	var fan: Array = seats[0].fan
	for i in fan.size():
		if _why_not(fan[i].get_meta("id")) == "" and randf() < 0.7:
			prep_done.emit(i)
			return
	prep_done.emit(-1)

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
		if state in ["pick", "prep"]:
			_hover_at(e.position)
	elif (e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT) or e is InputEventScreenTouch:
		if e is InputEventMouseButton and e.device == -1 and G.main and G.main.touch_mode:
			return
		if e.pressed:
			dragging = true
			drag_moved = 0.0
			if state in ["pick", "prep"]:
				_hover_at(e.position)
		else:
			dragging = false
			if drag_moved < 14.0 and state in ["pick", "prep"]:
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
	if h < 0 or h >= seats[0].fan.size():
		return
	var id: String = seats[0].fan[h].get_meta("id")
	if tut and tut.forced != "" and id != tut.forced:
		set_msg("Neste treino, use a carta que a seta mostra.")
		G.sfx.play_pitch("ui", -6.0, 0.6)
		return
	var why = _why_not(id)
	if why != "":
		set_msg(why)
		G.sfx.play_pitch("ui", -6.0, 0.6)
		var c0: Node3D = seats[0].fan[h]
		var tw = create_tween()
		var p0 = c0.position
		for k in 3:
			tw.tween_property(c0, "position", p0 + Vector3(0.006 * (1 if k % 2 == 0 else -1), 0, 0), 0.04)
		tw.tween_property(c0, "position", p0, 0.04)
		return
	if h == seats[0].sel:
		_confirm(h)
		return
	seats[0].sel = h
	G.sfx.play("ui", -8.0)
	var c: Dictionary = G.by_id[id]
	if state == "prep":
		play_btn.text = "Baixar carta"
		set_msg("%s escolhida. Toque de novo nela ou em Baixar carta." % c.n)
	elif sombra:
		play_btn.text = "Jogar Sombra"
		set_msg("%s vai virada para baixo, como Sombra (número 0)." % c.n)
	else:
		play_btn.text = "Jogar carta"
		set_msg("%s escolhida. Toque de novo nela ou em Jogar carta." % c.n)
	play_btn.visible = true
	_update_preview()

func _confirm(h: int) -> void:
	if state == "prep":
		G.sfx.play("ui", -6.0)
		prep_done.emit(h)
	elif state == "pick":
		_play(h)

func _play(i: int) -> void:
	if state != "pick" or i < 0:
		return
	state = "anim"
	play_btn.visible = false
	preview.visible = false
	set_msg("")
	_mark_playable(true)
	if tut:
		tut.hide_coach()
	var id: String = seats[0].fan[i].get_meta("id")
	var rec: Dictionary = R.play_record(0, id, sombra)
	plays[0] = rec
	G.sfx.play("card_slide", -2.0)
	slots[0] = await seats[0].play_from_fan(i, slot_pos(0), flat_basis(seat_dirs[0], not sombra))
	G.sfx.play("card_place", 0.0)
	await _play_extras(0, rec)
	_update_mesa()
	_update_crystals()
	await _my_support()
	turn_i += 1
	_advance()

func _npc_play(k: int, rec: Dictionary) -> void:
	var s = seats[k]
	var idx = randi() % max(1, s.fan.size())
	if not rec.shadow:
		set_face(s.fan[idx], rec.c)
	s.body.react("Interact", 1.2)
	G.sfx.play("card_slide", -4.0)
	slots[k] = await s.play_from_fan(idx, slot_pos(k), flat_basis(seat_dirs[0], true) if not rec.shadow else flat_basis(seat_dirs[k], false))
	G.sfx.play("card_place", -1.0)
	await _play_extras(k, rec)

## Despertar and Sacrifício happen as the card lands: a crystal burst or a card thrown away from the hand.
func _play_extras(k: int, rec: Dictionary) -> void:
	if rec.shadow:
		_tag(slots[k].global_position, "SOMBRA", Color(0.7, 0.7, 0.8))
		return
	var kw: Array = G.by_id[rec.c].kw
	if rec.sac != "":
		var s = seats[k]
		var idx = -1
		for j in s.fan.size():
			if (k == 0 and s.fan[j].get_meta("id") == rec.sac) or (k != 0 and idx < 0):
				idx = j
		if idx >= 0:
			var c: Node3D = s.fan[idx]
			s.fan.remove_at(idx)
			var gt = c.global_transform
			c.get_parent().remove_child(c)
			add_child(c)
			c.global_transform = gt
			set_face(c, rec.sac)
			_burst(c.global_position, Color(1.0, 0.45, 0.25), 20)
			s.slide(c, Transform3D(flat_basis(seat_dirs[0], true), slot_pos(k) + seat_dirs[k] * 0.16 + Vector3(0, 0.04, 0)), true)
		G.sfx.play("shatter", -6.0)
		_float(slots[k].global_position + Vector3(0, 0.06, 0), "SACRIFÍCIO +%d" % R.kw_val(kw, "sacrificio"), Color(1.0, 0.55, 0.3), 70)
		await get_tree().create_timer(0.7).timeout
	var dz = R.kw_val(kw, "despertar", 2)
	if R.has_kw(kw, "despertar") and rec.boost >= dz and dz > 0 and (rec.sac == "" or rec.boost > R.kw_val(kw, "sacrificio")):
		VFX.play(self, "magic_circle", slots[k].global_position + Vector3(0, 0.005, 0), 0.34, Color(0.4, 0.85, 1.0), 1.3, true)
		_burst(slots[k].global_position, Color(0.4, 0.85, 1.0), 30)
		G.sfx.play("magic", -3.0)
		_float(slots[k].global_position + Vector3(0, 0.06, 0), "DESPERTAR +%d" % dz, Color(0.45, 0.88, 1.0), 70)
		await get_tree().create_timer(0.7).timeout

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
			tr.texture = back_tex if plays[p].shadow else _tex(plays[p].c)
			tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			tr.custom_minimum_size = Vector2(104, 146)
			v.add_child(tr)
			var l = Label.new()
			l.text = _who(p) + (" +%d" % plays[p].boost if plays[p].boost > 0 else "")
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			l.add_theme_font_override("font", f_syne)
			l.add_theme_font_size_override("font_size", 18)
			l.add_theme_constant_override("outline_size", 6)
			l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
			v.add_child(l)
			mesa.add_child(v)
	mesa.visible = any

func _clear_hints() -> void:
	for c in seats[0].fan:
		var m: StandardMaterial3D = (c.get_node("front") as MeshInstance3D).material_override
		m.emission = Color(1, 1, 1)
		m.emission_energy_multiplier = 0.04

const FX_COL := {"veneno": Color(0.55, 1.0, 0.35), "aura": Color(0.6, 1.0, 0.55), "silencio": Color(0.78, 0.78, 0.88),
	"espelho": Color(0.85, 0.9, 1.0), "vortice": Color(1.0, 0.78, 0.4), "local": Color(0.3, 0.85, 0.65), "furia": Color(1.0, 0.4, 0.3),
	"iniciativa": Color(1.0, 0.9, 0.5), "emboscada": Color(0.65, 0.45, 1.0), "vinculo": Color(1.0, 0.6, 0.85), "reforco": Color(0.72, 0.5, 1.0),
	"enxame": Color(1.0, 0.6, 0.2)}
## Each ability has its own effect on the table.
const FX_VFX := {"furia": "flames", "espelho": "mirror", "enxame": "swarm", "bencao": "beam", "reforco": "beam", "vortice": "beam",
	"local": "beam", "iniciativa": "speed", "emboscada": "speed", "silencio": "silence", "vinculo": "bond", "veneno": "poison", "aura": "poison"}
const FX_NAME := {"vortice": "Vórtice", "local": "Local", "reforco": "Reforço", "bencao": "Bênção"}

func _fx_source(st: Dictionary) -> Node3D:
	var src: String = st.get("src", "")
	if src != "":
		var r = _find(relic_nodes[st.p], src)
		if r:
			return r
		var pn = sprung[st.p]
		if pn != null and is_instance_valid(pn) and pn.get_meta("secret", "") == src:
			return pn
	if st.kind == "vortice" and pot_nodes.size() > 0:
		return pot_nodes[0]
	if st.kind == "local":
		for ln in local_nodes:
			if ln != null and is_instance_valid(ln):
				return ln
	return slots[st.p]

## The round plays out on the table with as little text as possible: traps flip, magic flies between cards,
## hunters strike their prey, numbers float over the cards, and the winner lights up.
func _reveal() -> void:
	state = "show"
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
		var col0: Color = Color(0.6, 0.6, 0.7) if plays[i].shadow else G.SP[G.by_id[plays[i].c].s].c
		_burst(slots[i].global_position, col0, 18)
		VFX.play(self, "magic_circle", slots[i].global_position + Vector3(0, 0.004, 0), 0.4, col0, 1.6, true, -seat_dirs[i])
		labels.append(_num_label(i, 0 if plays[i].shadow else G.by_id[plays[i].c].f + plays[i].boost))
	await _wait_step(1.6)
	# ---- traps: whoever has a face-down Tática whose condition came true may spring it now
	for i in order:
		var opts: Array = R.trap_options(plays, order, i)
		if opts.is_empty():
			continue
		var pick = ""
		if i == 0:
			pick = await _ask_trap(opts)
		else:
			pick = R.ai_trap(i, plays, order)
		if pick == "":
			continue
		R.activate(i, pick)
		await _spring_trap(i, pick)
	var out: Dictionary = R.resolve(plays, order)
	# ---- 1 · effects: magic flies from its source to the card it changes
	var fx: Array = out.steps.filter(func(st): return st.k == "fx")
	if fx.size() > 0:
		_steps(1)
	for st in fx:
		var from_node: Node3D = _fx_source(st)
		var kind: String = st.kind
		var col: Color = FX_COL.get(kind, Color(0.75, 0.5, 1.0))
		if kind == "bencao" and st.src != "":
			col = G.SP[G.by_id[slots[st.p].get_meta("id")].s].c if slots[st.p].get_meta("id") != "" else col
		var nm: String = FX_NAME.get(kind, G.KW.get(kind, {"n": kind}).n)
		_pulse(from_node, col)
		var vname: String = FX_VFX.get(kind, "magic_circle")
		if vname in ["magic_circle", "silence"]:
			VFX.play(self, vname, from_node.global_position + Vector3(0, 0.005, 0), 0.4, col, 1.3, true)
		else:
			VFX.play(self, vname, from_node.global_position + Vector3(0, 0.09, 0), 0.36, col, 1.4)
		_float(from_node.global_position + Vector3(0, 0.07, 0), nm.to_upper(), col, 64)
		G.sfx.play("poison" if kind in ["veneno", "aura"] else ("eclipse" if kind == "silencio" else "magic"), -3.0)
		if kind == "silencio":
			_callout("SILÊNCIO", "as habilidades das outras cartas não funcionam nesta rodada", col)
			for j in n:
				if j != st.p:
					_tint(slots[j], col)
					_tag(slots[j].global_position, "CALADA", col)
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
				G.sfx.play("tick_up", -4.0, 0.0)
			_tint(target, col)
			_change_label(labels[ch.p], ch.from, ch.to)
		await _wait_step(1.4)
		_clear_fx()
	# ---- 2 · hunt: the hunter leaps at its prey and the result shows at once
	var hunt: Dictionary = out.steps.filter(func(st): return st.k == "hunt")[0]
	if hunt.truce:
		_steps(2)
		_callout("TRÉGUA", "ninguém caça nesta rodada: vale só o número", Color(0.75, 0.95, 1.0))
		G.sfx.play("glass_clink", -2.0)
		await _wait_step(1.6)
	elif hunt.pairs.size() > 0 or hunt.blocked.size() > 0:
		_steps(2)
		show_wheel.visible = true
		await get_tree().create_timer(0.4).timeout
		if hunt.cycle:
			_callout("TODOS SE CAÇAM", "as caças se anulam: ninguém sai, vale o número", Color(0.85, 0.85, 1.0))
			await _wait_step(1.6)
		var gone: Array = []
		for pr in hunt.pairs:
			var hs: String = G.by_id[plays[pr.a].c].s
			await _attack(slots[pr.a], slots[pr.b], G.SP[hs].c, false)
			if hunt.cycle:
				_burst(slots[pr.b].global_position, Color(1, 1, 1), 18)
				_tag(slots[pr.b].global_position, "ANULADA", Color(0.85, 0.85, 1.0))
			elif not gone.has(pr.b):
				gone.append(pr.b)
				_knock_out(slots[pr.b])
				labels[pr.b].modulate = Color(1, 1, 1, 0.25)
				if pr.get("counter", false):
					_tag(slots[pr.b].global_position, "CONTRA-CAÇA", Color(1.0, 0.55, 0.3))
					_callout("CONTRA-CAÇA!", "a carta caçada levou a caçadora junto", Color(1.0, 0.55, 0.3))
				else:
					_tag(slots[pr.b].global_position, "CAÇADA", Color(1.0, 0.35, 0.3))
					_callout("CAÇADA!", "%s de %s caça %s de %s: sai da rodada" % [_sp(hs), _who(pr.a), _sp(G.by_id[plays[pr.b].c].s), _who(pr.b)], Color(1.0, 0.4, 0.3))
			await _wait_step(1.3)
		for pr in hunt.blocked:
			var wall = _find(relic_nodes[pr.b], pr.src) if pr.src != "" else null
			if wall:
				_pulse(wall, Color(0.55, 0.85, 1.0))
			await _attack(slots[pr.a], slots[pr.b], G.SP[G.by_id[plays[pr.a].c].s].c, true)
			var why = {"furtiva": ["FURTIVA", "esta carta não pode ser caçada"], "camuflagem": ["CAMUFLAGEM", "esta espécie não consegue caçá-la"],
				"guardiao": ["GUARDIÃO", "a Relíquia de %s protege a carta da caça" % _who(pr.b)], "refugio": ["REFÚGIO", "a Tática de %s segura a carta na mesa" % _who(pr.b)]}.get(pr.why, ["BLOQUEADO", ""])
			_tag(slots[pr.b].global_position, why[0], Color(0.55, 0.85, 1.0))
			_callout(why[0] + "!", why[1], Color(0.55, 0.85, 1.0))
			await _wait_step(1.3)
		show_wheel.visible = false
	# ---- 3 · number
	_steps(3)
	var num: Dictionary = out.steps.filter(func(st): return st.k == "num")[0]
	if num.eclipse != -1:
		G.sfx.play("eclipse")
		if num.eclipse >= 0:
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
		alive_sorted.sort_custom(func(x, y): return out.rows[x].f > out.rows[y].f if num.eclipse == -1 else out.rows[x].f < out.rows[y].f)
		var parts: Array = []
		for p in alive_sorted:
			parts.append("%s %d" % [_who(p), out.rows[p].f])
		var sign = "  >  " if num.eclipse == -1 else "  <  "
		if w < 0 or num.shield >= 0:
			sign = "  =  "
		_callout(sign.strip_edges().replace("=", "EMPATE").replace(">", "MAIOR NÚMERO").replace("<", "MENOR NÚMERO"), sign.join(parts), Color(1.0, 0.86, 0.4))
		G.sfx.play("tick_up", -4.0)
		await _wait_step(1.6)
		reason = "venceu pelo número" if num.eclipse == -1 else "venceu pelo Eclipse (menor número)"
		if num.shield >= 0:
			_tag(slots[num.shield].global_position, "ESCUDO", Color(0.55, 0.85, 1.0))
			VFX.play(self, "shield", slots[num.shield].global_position + Vector3(0, 0.07, 0), 0.42, Color(1, 1, 1), 1.1)
			G.sfx.play("glass_clink", 0.0)
			reason = "empatou, mas o Escudo desempata"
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
		await tut.explain(_explain(out))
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
	# spent Táticas vanish; the ones still waiting slide into place
	for i in sprung.size():
		var pn = sprung[i]
		if pn != null and is_instance_valid(pn):
			_burst(pn.global_position, Color(0.72, 0.45, 1.0), 14)
			seats[i].slide(pn, pn.global_transform, true)
		sprung[i] = null
		for k in trap_nodes[i].size():
			seats[i].slide(trap_nodes[i][k], Transform3D(flat_basis(seat_dirs[i], false), trap_pos(i, k)))
	# Eco cards fly back to their owner's hand; Renascer cards sink into their deck
	for i in out.returned:
		_tag(slots[i].global_position, "ECO", Color(0.6, 0.9, 1.0))
		seats[i].draw_from(slots[i].global_position, slots[i], slots[i].global_transform.basis.orthonormalized())
		if i > 0:
			set_face(slots[i], "")
	for i in out.reborn:
		_burst(slots[i].global_position, Color(0.6, 1.0, 0.8), 20)
		seats[i].slide(slots[i], Transform3D(flat_basis(seat_dirs[i], false), pile_pos(i) + Vector3(0, 0.03, 0)), true)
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
		# Roubo: one card jumps from the leading rival's pile to the winner's
		for stl in out.stolen:
			var vn: Array = stack_nodes[stl.p]
			if vn.size() > 0:
				var c3: Node3D = vn.pop_back()
				shown_score[stl.p] -= 1
				_float(c3.global_position + Vector3(0, 0.05, 0), "ROUBO", Color(1.0, 0.5, 0.3), 70)
				G.sfx.play("whoosh", -2.0)
				stack_nodes[w].append(c3)
				var to3 = stack_pos(w, stack_nodes[w].size() - 1)
				seats[w].slide(c3, Transform3D(flat_basis(seat_dirs[w], false), to3))
				await get_tree().create_timer(0.5).timeout
				_score_tick(w, to3, k)
				k += 1
		# Aposta: the top card of the winner's deck is one more point
		for e in out.extra:
			var c4 = make_card("")
			add_child(c4)
			c4.global_transform = Transform3D(flat_basis(seat_dirs[w], false), pile_pos(w) + Vector3(0, 0.03, 0))
			stack_nodes[w].append(c4)
			var to4 = stack_pos(w, stack_nodes[w].size() - 1)
			seats[w].slide(c4, Transform3D(flat_basis(seat_dirs[w], false), to4))
			await get_tree().create_timer(0.5).timeout
			_score_tick(w, to4, k)
			k += 1
		await get_tree().create_timer(0.6).timeout
		for fd in out.flipped_down:
			_relic_down(fd.p, fd.c)
			_callout("DERRUBAR!", "a Relíquia %s de %s foi virada para baixo" % [G.by_id[fd.c].n, _who(fd.p)], Color(1.0, 0.5, 0.4))
			G.sfx.play("shatter", -2.0)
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
				_callout("RELÍQUIA", "%s vira %s para cima: %s" % [_who(w), G.by_id[pick].n, _relic_text(pick)], Color(0.55, 0.8, 1.0))
				G.sfx.play("relic", -2.0, 0.0)
				await get_tree().create_timer(1.8).timeout
	else:
		for i in out.to_pot:
			pot_nodes.append(slots[i])
			seats[i].slide(slots[i], Transform3D(flat_basis(seat_dirs[0], true).rotated(Vector3.UP, randf_range(-0.25, 0.25)), pot_pos(pot_nodes.size() - 1)))
		for i in slots.size():
			if not out.to_pot.has(i) and not out.returned.has(i) and not out.reborn.has(i):
				var mid = center + seat_dirs[i] * 0.3 + Vector3(randf_range(-0.04, 0.04), 0.004, randf_range(-0.04, 0.04))
				seats[i].slide(slots[i], Transform3D(flat_basis(seat_dirs[i], false).rotated(Vector3.UP, randf_range(-0.6, 0.6)), mid), true)
		await get_tree().create_timer(1.0).timeout
	# Saque, Fortuna, Cais: the winner draws from their own deck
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
		shown_score[i] = R.total(i)
	_update_top()
	var over: Array = R.game_over()
	if over.size() > 0:
		_finish(over)
	else:
		_next_round()

## A face-down Tática springs: it flips with a violet flash and its effect is announced.
func _spring_trap(i: int, id: String) -> void:
	var node = null
	for nd in trap_nodes[i]:
		if nd.get_meta("secret", "") == id:
			node = nd
			break
	var tc: Dictionary = G.by_id[id]
	if node != null:
		trap_nodes[i].erase(node)
		sprung[i] = node
		set_face(node, id)
		node.set_meta("secret", id)
		await seats[i].flip(node, flat_basis(seat_dirs[0], true))
		_pulse(node, Color(0.72, 0.45, 1.0))
		VFX.play(self, "magic_circle", node.global_position + Vector3(0, 0.005, 0), 0.4, Color(0.72, 0.45, 1.0), 1.3, true)
		_burst(node.global_position, Color(0.72, 0.45, 1.0), 40)
		shake = 0.006
	G.sfx.play("eclipse", -4.0)
	G.sfx.play("magic", -1.0)
	_callout("TÁTICA!", "%s ativou %s: %s" % [_who(i), tc.n, tc.txt], Color(0.82, 0.6, 1.0))
	await _wait_step(2.0)

## Your Tática's condition came true: show it and ask whether to spring it now or keep it for later.
func _ask_trap(opts: Array) -> String:
	var box: HBoxContainer = trap_panel.get_meta("box")
	for ch in box.get_children():
		ch.queue_free()
	var chosen = [""]
	for id in opts:
		var v = VBoxContainer.new()
		v.add_theme_constant_override("separation", 8)
		var tr = TextureRect.new()
		tr.texture = _tex(id)
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		tr.custom_minimum_size = Vector2(220, 308)
		v.add_child(tr)
		var b = _btn("Ativar")
		b.pressed.connect(func():
			chosen[0] = id
			trap_answer.emit(true))
		v.add_child(b)
		box.add_child(v)
	var keep = _btn("Guardar")
	keep.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	keep.pressed.connect(func(): trap_answer.emit(false))
	box.add_child(keep)
	trap_panel.visible = true
	G.sfx.play("your_turn", -4.0, 0.0)
	var prev = state
	state = "relic"
	if tut:
		tut.trap_prompt(rounds)
	if Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--autotest")):
		get_tree().create_timer(1.6).timeout.connect(func():
			chosen[0] = opts[0]
			trap_answer.emit(true))
	var yes: bool = await trap_answer
	trap_panel.visible = false
	state = prev
	if tut:
		tut.hide_coach()
	return chosen[0] if yes else ""

func _relic_text(id: String) -> String:
	var bits: Array = []
	for k in G.by_id[id].kw:
		if G.KW.get(k.split(":")[0], {}).get("relic", false):
			bits.append("%s (%s)" % [G.kw_name(k), G.kw_text(k)])
	return ", ".join(bits)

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
func _explain(out: Dictionary) -> String:
	var lines: Array = []
	for st in out.steps.filter(func(s): return s.k == "trap"):
		var tc: Dictionary = G.by_id[st.src]
		lines.append("%s revelou a Tática %s: %s" % [_who(st.p), tc.n, tc.txt])
	var hunt: Dictionary = out.steps.filter(func(st): return st.k == "hunt")[0]
	for pr in hunt.pairs:
		var a: Dictionary = G.by_id[plays[pr.a].c]
		var b: Dictionary = G.by_id[plays[pr.b].c]
		if hunt.cycle:
			lines.append("%s caçou %s, mas todas se caçaram ao mesmo tempo e ninguém saiu." % [a.n, b.n])
		else:
			lines.append("%s (%s) caçou %s (%s): a carta caçada sai da rodada, mesmo que o número seja maior." % [a.n, _sp(a.s), b.n, _sp(b.s)])
	for pr in hunt.blocked:
		var why = {"guardiao": "a Relíquia Guardião protegeu", "furtiva": "ela é Furtiva", "camuflagem": "ela tem Camuflagem", "refugio": "a Tática Refúgio segurou"}.get(pr.why, "foi protegida")
		lines.append("%s tentou caçar %s, mas %s." % [G.by_id[plays[pr.a].c].n, G.by_id[plays[pr.b].c].n, why])
	var num: Dictionary = out.steps.filter(func(st): return st.k == "num")[0]
	if num.alive.size() > 1:
		var parts: Array = []
		for p in num.alive:
			parts.append("%s %d" % [_who(p), out.rows[p].f])
		lines.append("Sobraram %s: %s." % [" e ".join(parts), "venceu o maior" if num.eclipse == -1 else "com Eclipse, venceu o menor"])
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
		var b = Button.new()
		b.custom_minimum_size = Vector2(230, 430)
		b.flat = true
		var v = VBoxContainer.new()
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_theme_constant_override("separation", 6)
		b.add_child(v)
		var tr = TextureRect.new()
		tr.texture = _tex(id)
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		tr.custom_minimum_size = Vector2(230, 322)
		tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(tr)
		var l = Label.new()
		l.text = _relic_text(id)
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
	if not tut:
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
	for k in R.players.size():
		lines.append("%s: %d pontos" % [R.players[k].name, R.total(k)])
	# the ranking moves: your result against each rival at the table
	var delta = 0
	for k in range(1, R.players.size()):
		var npc: String = R.players[k].get("npc", "")
		if npc != "":
			delta += G.world.record_duel(npc, won)
	G.world.tick()
	var me_r: int = G.world.data.me.r
	var rank_line = "\nRanking: %s%d · %d pontos · %s · %dº lugar" % ["+" if delta >= 0 else "", delta, me_r, G.world.tier(me_r)[1], G.world.my_rank()]
	var prize = G.REWARD_WIN if won else G.REWARD_LOSS
	if tutorial and won:
		prize += 200
	body.text = "\n".join(lines) + "\nRodadas: %d\n\n+%d ₳ Âmbar" % [rounds, prize] + rank_line
	result_panel.visible = true
	if won:
		G.save.wins += 1
	else:
		G.save.losses += 1
	G.add_amber(prize)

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

## What the card you point at does, and how it fares against the rivals at this table.
func _update_preview() -> void:
	var s0 = seats[0]
	var i = s0.hover if s0.hover >= 0 else s0.sel
	var id = ""
	var from_hand = false
	var live = state in ["pick", "prep"]
	if live and i >= 0 and i < s0.fan.size():
		id = s0.fan[i].get_meta("id")
		from_hand = true
	elif live and table_hover and is_instance_valid(table_hover):
		id = table_hover.get_meta("id")
	if id == "":
		preview.visible = false
		return
	var c: Dictionary = G.by_id[id]
	pv_tex.texture = _tex(c.id)
	var ser: bool = c.t == "ser"
	pv_wheel.visible = ser
	if ser:
		pv_wheel.set_focus(c.s)
	var t = "[font_size=26][b]%s[/b][/font_size]\n" % c.n
	if not from_hand:
		if pot_nodes.has(table_hover):
			t += "[color=#f0c35a]No Vórtice:[/color] dá +1 a cada carta %s jogada. Quem vencer a próxima rodada leva.\n" % _sp(c.s)
		else:
			for p in relic_nodes.size():
				if relic_nodes[p].has(table_hover):
					t += "[color=#7fc0ff]Relíquia de %s[/color] (funciona toda rodada)\n" % _who(p)
	var cost = "[color=#7fdcff]◆ %d cristais[/color]" % c.c
	if from_hand and c.c > R.players[0].crystals:
		cost += " [color=#ff7a6a](você tem %d)[/color]" % R.players[0].crystals
	if ser:
		t += "%s · Número [b]%d[/b] · [color=#%s]%s[/color]\n" % [cost, c.f, G.SP[c.s].c.to_html(false), _sp(c.s)]
	else:
		t += "%s · [b]%s[/b]\n%s\n" % [cost, G.TYPES[c.t], c.get("txt", "")]
	for k in c.kw:
		var relic: bool = G.KW.get(k.split(":")[0], {}).get("relic", false)
		if ser or c.t == "artefato":
			t += "[color=#%s][b]%s[/b][/color] — %s\n" % ["7fc0ff" if relic else "d8b6ff", G.kw_name(k), G.kw_text(k, true)]
	if ser:
		var hl: Array = []
		for s in G.hunts_list(c.s):
			hl.append("[color=#%s]%s[/color]" % [G.SP[s].c.to_html(false), _sp(s)])
		var hb: Array = []
		for s in G.hunted_by(c.s):
			hb.append("[color=#%s]%s[/color]" % [G.SP[s].c.to_html(false), _sp(s)])
		t += "[color=#7dff8a]Caça:[/color] %s · [color=#ff7a6a]É caçada por:[/color] %s\n" % [", ".join(hl), ", ".join(hb)]
	if from_hand and ser:
		var bonus: Array = []
		var mine: Array = R.relic_kws(0)
		if R.kw_str(mine, "bencao") == c.s:
			bonus.append("+%d da sua Bênção" % R.kw_val(mine, "bencao", 2))
		var same = R.pot.filter(func(pc): return G.by_id[pc.c].s == c.s).size()
		if same > 0:
			bonus.append("+%d do Vórtice" % same)
		if bonus.size() > 0:
			t += "[color=#7dff8a]Nesta rodada:[/color] %s\n" % ", ".join(bonus)
		var safe: bool = R.kw_str(mine, "guardiao") == c.s or R.has_kw(c.kw, "furtiva")
		for j in range(1, R.players.size()):
			var rp: Dictionary = R.players[j]
			var bits: Array = []
			for s in rp.sp:
				var col = G.SP[s].c.to_html(false)
				if G.dominates(c.s, s):
					bits.append("você caça [color=#%s]%s[/color]" % [col, _sp(s)])
				elif G.dominates(s, c.s) and not safe:
					bits.append("[color=#%s]%s[/color] caça você" % [col, _sp(s)])
				else:
					bits.append("[color=#%s]%s[/color]: vale o número" % [col, _sp(s)])
			var rel = ""
			if rp.relics.size() > 0:
				rel = " · Relíquias: " + ", ".join(rp.relics.map(func(x): return G.by_id[x].n))
			t += "[color=#b9b0c8]Contra %s:[/color] %s%s\n" % [rp.name, " · ".join(bits), rel]
	pv_text.text = t
	preview.visible = true

# ---------------- duel UI ----------------
func set_msg(t: String) -> void:
	msg.text = t

func _update_top() -> void:
	for ch in top_box.get_children():
		top_box.remove_child(ch)
		ch.free()
	for k in R.players.size():
		var p: Dictionary = R.players[k]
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
		var sc = shown_score[k] if shown_score.size() == R.players.size() else R.total(k)
		l.text = "[color=#%s]%s  %d/%d[/color]  [color=#7fdcff]◆%d[/color]\n[font_size=17]%s · mão %d · baralho %d[/font_size]" % [col, p.name, sc, R.target, p.crystals, " · ".join(sp), p.hand.size(), p.deck.size()]
		top_box.add_child(l)

## Your crystals for this round, big next to your hand.
func _update_crystals() -> void:
	var cr: int = R.players[0].crystals
	if plays.size() > 0 and plays[0] != null and not plays[0].shadow:
		cr -= G.by_id[plays[0].c].c
	crystal_lbl.text = "◆ %d" % max(0, cr)
	crystal_sub.text = "cristais nesta rodada" if cr != 1 else "cristal nesta rodada"
	_update_top()

func _crystal_pop() -> void:
	_update_crystals()
	crystal_box.pivot_offset = crystal_box.size * 0.5
	crystal_box.scale = Vector2.ONE * 1.4
	create_tween().tween_property(crystal_box, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK)
	G.sfx.play_pitch("glass_clink", -8.0, 1.2)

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
	pass_btn = _btn("Passar")
	pass_btn.anchor_left = 1.0
	pass_btn.anchor_right = 1.0
	pass_btn.anchor_top = 1.0
	pass_btn.anchor_bottom = 1.0
	pass_btn.offset_left = -470
	pass_btn.offset_top = -110
	pass_btn.offset_right = -290
	pass_btn.offset_bottom = -40
	var psb: StyleBoxFlat = pass_btn.get_theme_stylebox("normal").duplicate()
	psb.bg_color = Color(0.28, 0.24, 0.36)
	pass_btn.add_theme_stylebox_override("normal", psb)
	pass_btn.add_theme_color_override("font_color", Color(0.95, 0.92, 1.0))
	pass_btn.visible = false
	pass_btn.pressed.connect(func():
		if state == "prep":
			prep_done.emit(-1))
	root.add_child(pass_btn)
	# your crystals, next to your hand
	crystal_box = VBoxContainer.new()
	crystal_box.anchor_top = 1.0
	crystal_box.anchor_bottom = 1.0
	crystal_box.offset_left = 30
	crystal_box.offset_top = -132
	crystal_box.offset_right = 290
	crystal_box.offset_bottom = -30
	crystal_box.add_theme_constant_override("separation", -6)
	crystal_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	crystal_lbl = Label.new()
	crystal_lbl.add_theme_font_override("font", f_syne)
	crystal_lbl.add_theme_font_size_override("font_size", 64)
	crystal_lbl.add_theme_color_override("font_color", Color("#7fdcff"))
	crystal_lbl.add_theme_constant_override("outline_size", 14)
	crystal_lbl.add_theme_color_override("font_outline_color", Color(0.02, 0.08, 0.14, 0.95))
	crystal_box.add_child(crystal_lbl)
	crystal_sub = Label.new()
	crystal_sub.add_theme_font_override("font", f_fig)
	crystal_sub.add_theme_font_size_override("font_size", 20)
	crystal_sub.add_theme_constant_override("outline_size", 8)
	crystal_sub.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	crystal_box.add_child(crystal_sub)
	root.add_child(crystal_box)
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
	rb.text = """[b][color=#7fdcff]Cristais[/color][/b]  A cada rodada você ganha mais cristais (2 na primeira, depois 3, 4... até 7). Toda carta tem custo (o losango azul).
[b][color=#f0c35a]Sua vez[/color][/b]  Jogue [b]um Ser aberto[/b]. Depois, se sobrarem cristais, baixe [b]uma carta de apoio[/b]: Artefato (vira Relíquia), Local (muda a regra da mesa) ou [b][color=#d8b6ff]Tática[/color][/b], que fica [b]virada para baixo[/b] (até 2) até você ativar. Quem venceu a rodada anterior joga primeiro. Sem cristais para nenhum Ser? Jogue qualquer carta virada: uma Sombra, número 0.
[b]A rodada se resolve:[/b] as cartas aparecem → quem tem Tática com a condição cumprida pode [b]ativar[/b] → [color=#d8b6ff]efeitos[/color] mudam os números → [color=#7dff8a]caça[/color] (cada espécie caça outras duas, a caçada sai) → [color=#f0c35a]o maior número vence[/color].

Quem vence leva [b]todas as cartas da mesa[/b]: cada uma vale 1 ponto. Faça %d pontos.
[b][color=#7fc0ff]Ícone quadrado[/color][/b]: ao ganhar a carta, ela pode virar [b]Relíquia[/b] e funcionar toda rodada (máximo 3). Ícone redondo: funciona quando é jogada.
[b]Empate:[/b] as cartas ficam no Vórtice, dão +1 à mesma espécie e o próximo vencedor leva todas.""" % R.target
	rv.add_child(rb)
	var close = _btn("Entendi")
	close.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	close.pressed.connect(func(): rules_panel.visible = false)
	rv.add_child(close)
	rules_panel.visible = not G.save.get("seen_rules6", false)
	help_btn.pressed.connect(func(): rules_panel.visible = not rules_panel.visible)
	root.add_child(rules_panel)
	if rules_panel.visible:
		G.save.seen_rules6 = true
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
	trap_panel = _panel(820)
	var tpv = VBoxContainer.new()
	tpv.add_theme_constant_override("separation", 12)
	trap_panel.add_child(tpv)
	var tpt = Label.new()
	tpt.text = "Ativar sua Tática?"
	tpt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	tpt.add_theme_font_override("font", f_syne)
	tpt.add_theme_font_size_override("font_size", 38)
	tpt.add_theme_color_override("font_color", Color(0.82, 0.62, 1.0))
	tpv.add_child(tpt)
	var tps = Label.new()
	tps.text = "A condição da sua Tática aconteceu. Ative agora ou guarde para outra rodada."
	tps.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	tps.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	tps.custom_minimum_size = Vector2(760, 0)
	tps.add_theme_font_override("font", f_fig)
	tps.add_theme_font_size_override("font_size", 21)
	tpv.add_child(tps)
	var tpb = HBoxContainer.new()
	tpb.alignment = BoxContainer.ALIGNMENT_CENTER
	tpb.add_theme_constant_override("separation", 22)
	tpv.add_child(tpb)
	trap_panel.set_meta("box", tpb)
	trap_panel.anchor_top = 0.62
	trap_panel.anchor_bottom = 0.62
	trap_panel.visible = false
	relic_panel.set_meta("sub", rps)
	relic_panel.visible = false
	root.add_child(relic_panel)
	root.add_child(trap_panel)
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

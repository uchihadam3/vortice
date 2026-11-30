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
var fields: Array = []
var pot_nodes: Array = []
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
		fields.append([])
	R = Rules.new()
	R.setup(players)
	_build_ui()
	_piles()
	await _sit_down()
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
	(n.get_node("front") as MeshInstance3D).material_override = _card_mat(tex[id])

## A card lying in front of a player: top edge points to the table centre.
func flat_basis(dir: Vector3, face_up: bool) -> Basis:
	var z = Vector3.UP if face_up else Vector3.DOWN
	var y = -dir
	var x = y.cross(z).normalized()
	return Basis(x, y, z)

func slot_pos(i: int) -> Vector3:
	return center + seat_dirs[i] * 0.56 + Vector3(0, 0.003, 0)

func field_pos(i: int, k: int) -> Vector3:
	var d: Vector3 = seat_dirs[i]
	var perp = Vector3(-d.z, 0, d.x)
	return center + d * 0.8 + perp * ((k - 2) * 0.175) + Vector3(0, 0.003 + k * 0.0004, 0)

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
		await get_tree().create_timer(0.72).timeout
	await get_tree().create_timer(0.3).timeout
	for s in seats:
		s.speed = 1.0

# ---------------- rounds ----------------
func _next_round() -> void:
	rounds += 1
	state = "pick"
	seats[0].sel = -1
	seats[0].hover = -1
	_update_top()
	play_btn.visible = false
	set_msg("Escolha uma carta da sua mão. Todos revelam juntos." if rounds == 1 else "Rodada %d · escolha sua carta." % rounds)
	for i in range(1, seats.size()):
		seats[i].body.react("Spell_Simple_Idle" if randf() < 0.5 else "Idle_Talking", 0.7)

func _input(e: InputEvent) -> void:
	if state == "intro":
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

func _card_under(p: Vector2) -> int:
	var best = -1
	var bd = 9e9
	var fan: Array = seats[0].fan
	for i in fan.size():
		var c: Node3D = fan[i]
		var sp = cam.unproject_position(c.global_position)
		var top = cam.unproject_position(c.global_transform * Vector3(0, CH * 0.5, 0))
		var h = abs(sp.y - top.y) * 1.1
		var w = h * 0.55
		if abs(p.x - sp.x) < w and p.y > sp.y - h * 1.2 and p.y < sp.y + h * 1.3:
			var d = abs(p.x - sp.x) + (0.0 if i != seats[0].sel else -5.0)
			if d < bd:
				bd = d
				best = i
	return best

func _hover_at(p: Vector2) -> void:
	var h = _card_under(p)
	if h != seats[0].hover:
		seats[0].hover = h
		if h >= 0:
			G.sfx.play("card_slide", -20.0, 0.2)

func _click_at(p: Vector2) -> void:
	var h = _card_under(p)
	if h < 0:
		return
	if h == seats[0].sel:
		_play(h)
		return
	seats[0].sel = h
	G.sfx.play("ui", -8.0)
	var c: Dictionary = G.by_id[R.players[0].hand[h]]
	var ab = ""
	if c.a != "":
		ab = " · " + G.AB[c.a].n + ": " + G.AB[c.a].t
	set_msg("%s (%d)%s. Toque de novo ou em Jogar." % [c.n, c.f, ab])
	play_btn.visible = true

func _play(i: int) -> void:
	if state != "pick" or i < 0:
		return
	state = "anim"
	play_btn.visible = false
	set_msg("")
	var plays: Array = [R.players[0].hand[i]]
	for k in range(1, seats.size()):
		plays.append(R.ai_pick(k))
	var slots: Array = []
	slots.resize(seats.size())
	# rivals pull a card from their fans at their own pace while you lay yours down
	for k in range(1, seats.size()):
		_npc_play(k, plays[k], slots)
	slots[0] = await seats[0].play_from_fan(i, slot_pos(0), flat_basis(seat_dirs[0], false))
	while slots.has(null):
		await get_tree().process_frame
	await get_tree().create_timer(0.3).timeout
	await _reveal(slots, plays)

func _npc_play(k: int, id: String, slots: Array) -> void:
	await get_tree().create_timer(randf_range(0.1, 0.7)).timeout
	var s = seats[k]
	var idx = randi() % max(1, s.fan.size())
	set_face(s.fan[idx], id)
	s.body.react("Interact", 1.2)
	slots[k] = await s.play_from_fan(idx, slot_pos(k), flat_basis(seat_dirs[k], false))

func _reveal(slots: Array, plays: Array) -> void:
	set_msg("Vórtice!")
	G.sfx.play("reveal")
	for i in slots.size():
		seats[i].flip(slots[i], flat_basis(seat_dirs[i], true))
	await get_tree().create_timer(1.0).timeout
	var out: Dictionary = R.resolve(plays)
	var labels: Array = []
	for row in out.rows:
		var l = Label3D.new()
		l.font = f_syne
		l.font_size = 96
		l.pixel_size = 0.0012
		l.outline_size = 22
		l.outline_modulate = Color(0, 0, 0, 0.85)
		l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		l.no_depth_test = true
		l.position = slot_pos(row.p) + Vector3(0, 0.2, 0)
		add_child(l)
		labels.append(l)
		var tag = Label3D.new()
		tag.font = f_fig
		tag.font_size = 44
		tag.pixel_size = 0.0012
		tag.outline_size = 12
		tag.outline_modulate = Color(0, 0, 0, 0.85)
		tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		tag.no_depth_test = true
		tag.position = l.position + Vector3(0, -0.07, 0)
		add_child(tag)
		l.set_meta("tag", tag)
	var steps = 0
	for row in out.rows:
		steps = max(steps, row.lines.size())
	var shown: Array = []
	for row in out.rows:
		shown.append(0)
	for s in steps:
		for r in out.rows.size():
			var row = out.rows[r]
			if s < row.lines.size():
				var ln = row.lines[s]
				shown[r] = ln.v if s == 0 else shown[r] + ln.v
				var l: Label3D = labels[r]
				l.text = str(shown[r])
				if s > 0:
					var tag: Label3D = l.get_meta("tag")
					tag.text = ("+" if ln.v >= 0 else "") + str(ln.v) + " " + ln.t
					tag.modulate = Color(0.6, 1.0, 0.6) if ln.v >= 0 else Color(1.0, 0.45, 0.45)
					if ln.t == "Veneno":
						G.sfx.play("poison")
				l.scale = Vector3.ONE * 1.35
				create_tween().tween_property(l, "scale", Vector3.ONE, 0.18)
		G.sfx.play("tick_up", -6.0)
		await get_tree().create_timer(0.55).timeout
	for r in out.rows.size():
		labels[r].text = str(out.rows[r].f)
	if out.eclipse:
		G.sfx.play("eclipse")
		set_msg("Eclipse! Nesta rodada a MENOR força vence.")
		await get_tree().create_timer(1.0).timeout
	var w: int = out.winner
	if w >= 0:
		var wl: Label3D = labels[w]
		wl.modulate = Color(1.0, 0.82, 0.35)
		create_tween().tween_property(wl, "scale", Vector3.ONE * 1.6, 0.25).set_trans(Tween.TRANS_BACK)
		var glow = OmniLight3D.new()
		glow.light_color = Color(1.0, 0.8, 0.4)
		glow.light_energy = 2.5
		glow.omni_range = 0.8
		glow.position = slot_pos(w) + Vector3(0, 0.15, 0)
		add_child(glow)
		if w == 0:
			G.sfx.play("win")
			set_msg("Você venceu a rodada! %s vai para o seu campo." % G.by_id[plays[0]].n)
		else:
			G.sfx.play("lose", -2.0)
			set_msg("%s venceu a rodada com %s." % [R.players[w].name, G.by_id[plays[w]].n])
		for i in range(1, seats.size()):
			seats[i].body.react("Spell_Simple_Shoot" if i == w else ("Hit_Head" if randf() < 0.5 else "Idle_Talking"), 1.0)
		_look_at_player(w)
		await get_tree().create_timer(1.5).timeout
		glow.queue_free()
	else:
		G.sfx.play("lose", -6.0)
		set_msg("Empate! As cartas ficam no Vórtice: quem vencer a próxima leva todas.")
		await get_tree().create_timer(1.5).timeout
	for l in labels:
		l.get_meta("tag").queue_free()
		l.queue_free()
	_look_at_player(-1)
	# every player handles their own card
	for i in slots.size():
		var c: Node3D = slots[i]
		if w == i:
			fields[i].append(c)
			seats[i].slide(c, Transform3D(flat_basis(seat_dirs[i], true), field_pos(i, fields[i].size() - 1)))
		elif w >= 0:
			if out.returned.has(i):
				seats[i].draw_from(c.global_position, c, c.global_transform.basis.orthonormalized())
				if i > 0:
					set_face(c, "")
			else:
				var mid = center + seat_dirs[i] * 0.22 + Vector3(randf_range(-0.04, 0.04), 0.004, randf_range(-0.04, 0.04))
				seats[i].slide(c, Transform3D(flat_basis(seat_dirs[i], false).rotated(Vector3.UP, randf_range(-0.6, 0.6)), mid), true)
		else:
			pot_nodes.append(c)
	await get_tree().create_timer(1.0).timeout
	if w >= 0 and pot_nodes.size() > 0:
		for c in pot_nodes:
			fields[w].append(c)
			seats[w].slide(c, Transform3D(flat_basis(seat_dirs[w], false), field_pos(w, fields[w].size() - 1)))
			await get_tree().create_timer(0.8).timeout
		pot_nodes = []
	for rm in out.removed:
		var gone = null
		for c in fields[rm.p]:
			if c.get_meta("id") == rm.c:
				gone = c
		if gone:
			fields[rm.p].erase(gone)
			var tw = create_tween()
			tw.tween_property(gone, "global_position", gone.global_position + Vector3(0, 0.5, 0), 0.4)
			tw.parallel().tween_property(gone, "scale", Vector3.ONE * 0.01, 0.4)
			tw.tween_callback(gone.queue_free)
			set_msg("Derrubar! %s perdeu %s do campo." % [R.players[rm.p].name, G.by_id[rm.c].n])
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
	_update_top()
	var over: Array = R.game_over()
	if over.size() > 0:
		_finish(over)
	else:
		_next_round()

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

func _process(_d: float) -> void:
	if cam and state != "intro":
		var eye = seats[0].eye()
		var t = Transform3D(Basis(), eye).looking_at(base_look, Vector3.UP)
		var b = t.basis.rotated(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch)
		cam.global_transform = Transform3D(cam.global_transform.basis.slerp(b.orthonormalized(), 0.25), eye)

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
		lines.append("%s: %d no campo" % [p.name, R.score(p)])
	body.text = "\n".join(lines) + "\nRodadas: %d" % rounds
	result_panel.visible = true
	if won:
		G.save.wins += 1
	else:
		G.save.losses += 1
	G.persist()

# ---------------- duel UI ----------------
func set_msg(t: String) -> void:
	msg.text = t

func _update_top() -> void:
	for ch in top_box.get_children():
		top_box.remove_child(ch)
		ch.free()
	for p in R.players:
		var l = Label.new()
		l.text = "%s  %d/%d" % [p.name, R.score(p), R.target]
		l.add_theme_font_override("font", f_syne)
		l.add_theme_font_size_override("font_size", 26)
		l.add_theme_color_override("font_color", Color(1.0, 0.82, 0.35) if p.me else Color(0.94, 0.91, 0.97))
		l.add_theme_constant_override("outline_size", 8)
		l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.7))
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
	rules_panel = _panel(760)
	var rv = VBoxContainer.new()
	rv.add_theme_constant_override("separation", 10)
	rules_panel.add_child(rv)
	var rt = Label.new()
	rt.text = "Como se joga"
	rt.add_theme_font_override("font", f_syne)
	rt.add_theme_font_size_override("font_size", 40)
	rv.add_child(rt)
	var rb = Label.new()
	rb.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	rb.custom_minimum_size = Vector2(700, 0)
	rb.add_theme_font_override("font", f_fig)
	rb.add_theme_font_size_override("font_size", 22)
	rb.text = "• Todos escolhem 1 carta escondida e revelam juntos.\n• Força = número da carta, +2 se sua espécie domina alguma carta revelada, +1 por carta da mesma espécie no seu campo.\n• A maior força vence: a carta vai para o seu campo e fica até o fim.\n• Círculo roxo: efeito na hora da revelação. Quadrado azul: efeito enquanto a carta está no seu campo.\n• Empate: as cartas ficam no centro e o próximo vencedor leva todas.\n• Quem está 2 ou mais atrás ganha +1 (azarão).\n• Vence quem juntar %d cartas no campo.\n\nCiclo: Humanos › Vael e Ossari · Vael › Ossari e Murk · Ossari › Murk e Pyrr · Murk › Pyrr e Nhul · Pyrr › Nhul e Humanos · Nhul › Humanos e Vael" % (5 if seat_dirs.size() == 2 else 4)
	rv.add_child(rb)
	var close = _btn("Entendi")
	close.pressed.connect(func(): rules_panel.visible = false)
	rv.add_child(close)
	rules_panel.visible = not G.save.get("seen_rules", false)
	help_btn.pressed.connect(func(): rules_panel.visible = not rules_panel.visible)
	root.add_child(rules_panel)
	if rules_panel.visible:
		G.save.seen_rules = true
		G.persist()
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

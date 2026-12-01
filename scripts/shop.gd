extends CanvasLayer
## The booster shop (in the menu until the cities exist) and the pack opening: the pack shakes and tears open
## in a burst of light, six cards fly out face down, and each one turns over with a glow and a sound that grow
## with its rarity. New cards get a "NOVA!" badge and go straight into your collection.
signal closed

const GOLD := Color(0.94, 0.76, 0.35)
const INK := Color(0.95, 0.92, 0.98)
const DIM := Color(0.68, 0.63, 0.75)
const RAR_COL := {"C": Color("#c8c0d8"), "I": Color("#d8e8ff"), "R": Color("#ffd060"), "L": Color("#ff8de0")}
const RAR_NAME := {"C": "Comum", "I": "Rara", "R": "Épica", "L": "Lendária"}
const UI_FOIL := preload("res://shaders/foil_ui.gdshader")

var f_syne: FontVariation
var f_fig: FontVariation
var root: Control
var shop_box: Control
var amber_lbl: Label
var stage: Control      # the opening scene
var busy = false
var flipped := 0
var cards_ui: Array = []
var pack_ids: Array = []

func _font(path: String, w: int) -> FontVariation:
	var f = FontVariation.new()
	f.base_font = load(path)
	f.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): w}
	return f

func open() -> void:
	layer = 15
	f_syne = _font("res://assets/fonts/Syne.ttf", 800)
	f_fig = _font("res://assets/fonts/Figtree.ttf", 500)
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(root)
	var bg = ColorRect.new()
	bg.color = Color(0.04, 0.025, 0.07, 0.97)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(bg)
	_build_shop()

func _lab(t: String, size: int, col: Color, font: Font) -> Label:
	var l = Label.new()
	l.text = t
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_constant_override("outline_size", 8)
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.7))
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

func _btn(t: String, primary := true) -> Button:
	var b = Button.new()
	b.text = t
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_override("font", f_syne)
	b.add_theme_font_size_override("font_size", 24)
	var sb = StyleBoxFlat.new()
	sb.bg_color = GOLD if primary else Color(0.26, 0.22, 0.34)
	sb.set_corner_radius_all(26)
	sb.content_margin_left = 26
	sb.content_margin_right = 26
	sb.content_margin_top = 10
	sb.content_margin_bottom = 10
	b.add_theme_stylebox_override("normal", sb)
	var sh = sb.duplicate()
	sh.bg_color = sb.bg_color.lightened(0.15)
	b.add_theme_stylebox_override("hover", sh)
	b.add_theme_stylebox_override("pressed", sh)
	var sd = sb.duplicate()
	sd.bg_color = Color(0.2, 0.18, 0.24)
	b.add_theme_stylebox_override("disabled", sd)
	b.add_theme_color_override("font_color", Color(0.1, 0.06, 0.02) if primary else INK)
	b.add_theme_color_override("font_hover_color", Color(0.1, 0.06, 0.02) if primary else INK)
	b.add_theme_color_override("font_disabled_color", Color(0.5, 0.46, 0.56))
	return b

# ---------------------------------------------------------------- shop
func _build_shop() -> void:
	shop_box = MarginContainer.new()
	shop_box.set_anchors_preset(Control.PRESET_FULL_RECT)
	for k in ["left", "right"]:
		shop_box.add_theme_constant_override("margin_" + k, 40)
	shop_box.add_theme_constant_override("margin_top", 24)
	shop_box.add_theme_constant_override("margin_bottom", 24)
	root.add_child(shop_box)
	var col = VBoxContainer.new()
	col.add_theme_constant_override("separation", 16)
	shop_box.add_child(col)
	var head = HBoxContainer.new()
	head.add_theme_constant_override("separation", 20)
	col.add_child(head)
	head.add_child(_lab("Loja de Boosters", 46, GOLD, f_syne))
	var sp = Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(sp)
	amber_lbl = _lab("", 34, Color("#ffc860"), f_syne)
	amber_lbl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(amber_lbl)
	var back = _btn("Voltar", false)
	back.pressed.connect(func():
		closed.emit()
		queue_free())
	head.add_child(back)
	col.add_child(_lab("Ganhe Âmbar jogando duelos (vitória +%d ₳, derrota +%d ₳). Cada booster tem 6 cartas: 4 Comuns, 1 Rara e 1 Épica, que às vezes vira Lendária." % [G.REWARD_WIN, G.REWARD_LOSS], 20, DIM, f_fig))
	var gap = Control.new()
	gap.custom_minimum_size = Vector2(0, 30)
	col.add_child(gap)
	var sc = ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.scroll_deadzone = 14
	col.add_child(sc)
	var row = HBoxContainer.new()
	row.add_theme_constant_override("separation", 26)
	sc.add_child(row)
	var items = [["padrao", "", "Booster Padrão", G.PRICES.padrao]]
	for s in G.ORDER:
		items.append(["especie", s, "Booster %s" % G.SP[s].n, G.PRICES.especie])
	for it in items:
		row.add_child(_product(it[0], it[1], it[2], it[3]))
	_update_amber()

func _product(kind: String, species: String, title: String, price: int) -> Control:
	var v = VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	var tr = TextureRect.new()
	tr.texture = load("res://assets/ui/pack_%s.png" % ("padrao" if species == "" else species))
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.custom_minimum_size = Vector2(300, 443)
	tr.mouse_filter = Control.MOUSE_FILTER_PASS
	v.add_child(tr)
	var t = _lab(title, 22, INK, f_syne)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(t)
	var b = _btn("%d ₳" % price)
	b.set_meta("price", price)
	b.pressed.connect(func(): _buy(kind, species, price))
	v.add_child(b)
	tr.mouse_entered.connect(func():
		tr.pivot_offset = tr.size * 0.5
		create_tween().tween_property(tr, "scale", Vector2.ONE * 1.05, 0.15))
	tr.mouse_exited.connect(func(): create_tween().tween_property(tr, "scale", Vector2.ONE, 0.15))
	return v

func _update_amber() -> void:
	amber_lbl.text = "%d ₳" % G.amber()
	for b in shop_box.find_children("*", "Button", true, false):
		if b.has_meta("price"):
			b.disabled = G.amber() < b.get_meta("price")

func _buy(kind: String, species: String, price: int) -> void:
	if busy or G.amber() < price:
		return
	G.add_amber(-price)
	G.sfx.play("coin", -2.0)
	_update_amber()
	pack_ids = G.open_booster(kind, species)
	_open_pack("padrao" if species == "" else species)

# ---------------------------------------------------------------- opening
func _open_pack(skin: String) -> void:
	busy = true
	shop_box.visible = false
	stage = Control.new()
	stage.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(stage)
	var vs: Vector2 = get_viewport().get_visible_rect().size
	var glow = _radial(Color(1.0, 0.8, 0.45))
	glow.size = Vector2(900, 900)
	glow.position = vs * 0.5 - glow.size * 0.5
	glow.modulate.a = 0.0
	stage.add_child(glow)
	var pack = TextureRect.new()
	pack.texture = load("res://assets/ui/pack_%s.png" % skin)
	pack.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pack.size = Vector2(300, 443)
	pack.position = vs * 0.5 - pack.size * 0.5 + Vector2(0, 600)
	pack.pivot_offset = pack.size * 0.5
	stage.add_child(pack)
	var hint = _lab("toque no pacote para abrir", 26, INK, f_fig)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.position = Vector2(0, vs.y - 90)
	hint.size = Vector2(vs.x, 40)
	hint.modulate.a = 0.0
	stage.add_child(hint)
	G.sfx.play("whoosh", -2.0)
	var tw = create_tween().set_parallel(true)
	tw.tween_property(pack, "position:y", vs.y * 0.5 - pack.size.y * 0.5, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(glow, "modulate:a", 0.6, 0.8)
	tw.tween_property(hint, "modulate:a", 1.0, 0.5).set_delay(0.6)
	await tw.finished
	# idle bob until tapped
	var bob = create_tween().set_loops()
	bob.tween_property(pack, "rotation", 0.04, 0.6).set_trans(Tween.TRANS_SINE)
	bob.tween_property(pack, "rotation", -0.04, 0.6).set_trans(Tween.TRANS_SINE)
	await _tap(pack)
	bob.kill()
	hint.visible = false
	# shake harder and harder, light leaks, then it tears in a flash
	G.sfx.play("magic", -2.0)
	for k in 10:
		var t2 = create_tween()
		t2.tween_property(pack, "rotation", randf_range(-0.12, 0.12) * (1 + k * 0.15), 0.05)
		t2.parallel().tween_property(pack, "scale", Vector2.ONE * (1.0 + k * 0.02), 0.05)
		await t2.finished
	glow.modulate.a = 1.0
	G.sfx.play("shatter", 0.0)
	G.sfx.play("reveal", -2.0)
	var flash = ColorRect.new()
	flash.color = Color(1, 0.95, 0.85, 0.9)
	flash.set_anchors_preset(Control.PRESET_FULL_RECT)
	flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stage.add_child(flash)
	create_tween().tween_property(flash, "color:a", 0.0, 0.5)
	_burst(vs * 0.5, Color(1.0, 0.85, 0.5), 60)
	var t3 = create_tween().set_parallel(true)
	t3.tween_property(pack, "scale", Vector2.ONE * 1.6, 0.35)
	t3.tween_property(pack, "modulate:a", 0.0, 0.35)
	# the six cards fly out face down into a row
	cards_ui = []
	flipped = 0
	var cw = min(190.0, (vs.x - 80) / 6.0 - 16)
	var ch = cw * 1.4
	var total = 6 * cw + 5 * 16
	for i in 6:
		var id: String = pack_ids[i]
		var c = Control.new()
		c.size = Vector2(cw, ch)
		c.pivot_offset = c.size * 0.5
		c.position = vs * 0.5 - c.size * 0.5
		c.scale = Vector2.ONE * 0.2
		var face = TextureRect.new()
		face.texture = load("res://assets/cards/back.png")
		face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		face.set_anchors_preset(Control.PRESET_FULL_RECT)
		face.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.add_child(face)
		stage.add_child(c)
		c.set_meta("face", face)
		c.set_meta("id", id)
		c.set_meta("open", false)
		cards_ui.append(c)
		var to = Vector2(vs.x * 0.5 - total * 0.5 + i * (cw + 16), vs.y * 0.42 - ch * 0.5)
		var t4 = create_tween().set_parallel(true)
		t4.tween_property(c, "position", to, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).set_delay(i * 0.07)
		t4.tween_property(c, "scale", Vector2.ONE, 0.45).set_delay(i * 0.07)
		c.gui_input.connect(func(e): if _pressed(e): _flip(c))
	G.sfx.play("shuffle", -4.0)
	await get_tree().create_timer(0.9).timeout
	pack.queue_free()
	var row = HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	row.position = Vector2(vs.x * 0.5 - 300, vs.y - 120)
	row.size = Vector2(600, 70)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	stage.add_child(row)
	var all = _btn("Revelar todas", false)
	all.pressed.connect(func():
		for c2 in cards_ui:
			if not c2.get_meta("open"):
				_flip(c2)
				await get_tree().create_timer(0.25).timeout)
	row.add_child(all)
	var done = _btn("Continuar")
	done.pressed.connect(_close_pack)
	row.add_child(done)
	if Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--autotest")):
		all.pressed.emit()

func _pressed(e: InputEvent) -> bool:
	return (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT) or (e is InputEventScreenTouch and e.pressed)

func _tap(node: Control) -> void:
	var got = [false]
	var cb = func(e):
		if _pressed(e):
			got[0] = true
	node.gui_input.connect(cb)
	if Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--autotest")):
		get_tree().create_timer(0.8).timeout.connect(func(): got[0] = true)
	while not got[0]:
		await get_tree().process_frame
	node.gui_input.disconnect(cb)

## Turn one card over: the rarer the card, the bigger the light and the sound.
func _flip(c: Control) -> void:
	if c.get_meta("open"):
		return
	c.set_meta("open", true)
	var id: String = c.get_meta("id")
	var card: Dictionary = G.by_id[id]
	var tw = create_tween()
	tw.tween_property(c, "scale:x", 0.0, 0.14).set_trans(Tween.TRANS_SINE)
	await tw.finished
	(c.get_meta("face") as TextureRect).texture = load("res://assets/cards/%s.png" % id)
	var fresh = G.add_card(id)
	var foil = randf() < G.FOIL_CHANCE
	if foil:
		G.add_foil(id)
	if foil or card.r == "L":
		var sm = ShaderMaterial.new()
		sm.shader = UI_FOIL
		(c.get_meta("face") as TextureRect).material = sm
	G.persist()
	tw = create_tween()
	tw.tween_property(c, "scale:x", 1.0, 0.16).set_trans(Tween.TRANS_BACK)
	var col: Color = RAR_COL[card.r]
	var center = c.position + c.size * 0.5
	match card.r:
		"C":
			G.sfx.play("card_flip", -2.0)
		"I":
			G.sfx.play("tick_up", -2.0)
			_burst(center, col, 18)
		"R":
			G.sfx.play("relic", 0.0)
			_burst(center, col, 40)
			_halo(c, col)
		"L":
			G.sfx.play("victory", -2.0, 0.0)
			_burst(center, col, 90)
			_burst(center, Color(1, 1, 1), 40)
			_halo(c, col)
			var f = ColorRect.new()
			f.color = Color(1.0, 0.7, 0.95, 0.6)
			f.set_anchors_preset(Control.PRESET_FULL_RECT)
			f.mouse_filter = Control.MOUSE_FILTER_IGNORE
			stage.add_child(f)
			create_tween().tween_property(f, "color:a", 0.0, 0.7)
	var tag = _lab(("BRILHANTE · " if foil else "") + RAR_NAME[card.r].to_upper(), 18, col, f_syne)
	if foil:
		G.sfx.play("glass_clink", -2.0)
		_burst(center, Color(0.8, 1.0, 1.0), 50)
	tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	tag.position = Vector2(c.position.x, c.position.y + c.size.y + 6)
	tag.size = Vector2(c.size.x, 24)
	stage.add_child(tag)
	if fresh:
		var nb = _lab("NOVA!", 22, Color("#7dff8a"), f_syne)
		nb.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		nb.position = Vector2(c.position.x, c.position.y - 34)
		nb.size = Vector2(c.size.x, 28)
		nb.pivot_offset = nb.size * 0.5
		nb.scale = Vector2.ONE * 0.3
		stage.add_child(nb)
		create_tween().tween_property(nb, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK)
	flipped += 1

func _halo(c: Control, col: Color) -> void:
	var h = _radial(col)
	h.size = c.size * 2.2
	h.position = c.position + c.size * 0.5 - h.size * 0.5
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stage.add_child(h)
	stage.move_child(h, 0)
	var tw = create_tween().set_loops()
	tw.tween_property(h, "modulate:a", 0.5, 0.8)
	tw.tween_property(h, "modulate:a", 1.0, 0.8)

func _radial(col: Color) -> TextureRect:
	var g = Gradient.new()
	g.set_color(0, Color(col, 0.75))
	g.add_point(0.4, Color(col, 0.2))
	g.set_color(g.get_point_count() - 1, Color(col, 0.0))
	var gt = GradientTexture2D.new()
	gt.gradient = g
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.5, 0.5)
	gt.fill_to = Vector2(1.0, 0.5)
	var tr = TextureRect.new()
	tr.texture = gt
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return tr

func _burst(p: Vector2, col: Color, n: int) -> void:
	var ps = CPUParticles2D.new()
	ps.position = p
	ps.amount = n
	ps.one_shot = true
	ps.explosiveness = 0.95
	ps.lifetime = 1.1
	ps.spread = 180
	ps.initial_velocity_min = 180
	ps.initial_velocity_max = 520
	ps.gravity = Vector2(0, 380)
	ps.scale_amount_min = 3
	ps.scale_amount_max = 7
	ps.color = col
	var ramp = Gradient.new()
	ramp.set_color(0, Color(1, 1, 1, 1))
	ramp.set_color(ramp.get_point_count() - 1, Color(1, 1, 1, 0))
	ps.color_ramp = ramp
	stage.add_child(ps)
	ps.emitting = true
	get_tree().create_timer(1.5).timeout.connect(ps.queue_free)

func _close_pack() -> void:
	if flipped < 6:
		for c in cards_ui:
			_flip(c)
		await get_tree().create_timer(0.5).timeout
	stage.queue_free()
	busy = false
	shop_box.visible = true
	_update_amber()

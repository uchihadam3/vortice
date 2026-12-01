extends CanvasLayer
## Studio logo, title, lobby menu, options, dialogue box, prompts and touch controls for walking.
signal menu_action(id: String)
const GOLD := Color(0.94, 0.76, 0.35)
const INK := Color(0.95, 0.92, 0.98)
const DIM := Color(0.68, 0.63, 0.75)
var f_syne: FontVariation
var f_syne_b: FontVariation
var f_fig: FontVariation
var root: Control
var screens = {}
var fade: ColorRect
var prompt: Label
var objective: Label
var dlg: PanelContainer
var dlg_name: Label
var dlg_text: Label
var dlg_hint: Label
var dot: Control
var title_draw: Control
var menu_btns = {}
var touch_ui: Control
var stick_c = Vector2.ZERO
var stick_v = Vector2.ZERO
var stick_id = -1
var look_id = -1
var look_last = Vector2.ZERO
var act_btn: Button
var opt_panel: PanelContainer

func _font(path: String, w: int) -> FontVariation:
	var f = FontVariation.new()
	f.base_font = load(path)
	f.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): w}
	return f

func _ready() -> void:
	layer = 5
	f_syne = _font("res://assets/fonts/Syne.ttf", 800)
	f_syne_b = _font("res://assets/fonts/Syne.ttf", 700)
	f_fig = _font("res://assets/fonts/Figtree.ttf", 500)
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var th = Theme.new()
	th.default_font = f_fig
	th.default_font_size = 22
	root.theme = th
	add_child(root)
	_world_hud()
	_touch()
	_studio()
	_title()
	_menu()
	_options()
	fade = ColorRect.new()
	fade.color = Color(0, 0, 0, 1)
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(fade)
	show_only([])

func lab(t: String, size: int, col := INK, font: Font = null) -> Label:
	var l = Label.new()
	l.text = t
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	if font:
		l.add_theme_font_override("font", font)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

func full() -> Control:
	var c = Control.new()
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(c)
	return c

func panel(min_w := 560.0) -> PanelContainer:
	var p = PanelContainer.new()
	var sb = StyleBoxFlat.new()
	sb.bg_color = Color(0.07, 0.05, 0.1, 0.92)
	sb.border_color = GOLD
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(18)
	sb.content_margin_left = 28
	sb.content_margin_right = 28
	sb.content_margin_top = 20
	sb.content_margin_bottom = 20
	p.add_theme_stylebox_override("panel", sb)
	p.custom_minimum_size = Vector2(min_w, 0)
	return p

func btn(t: String, primary := false) -> Button:
	var b = Button.new()
	b.text = t
	b.flat = not primary
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.add_theme_font_override("font", f_syne_b)
	b.add_theme_font_size_override("font_size", 32)
	b.add_theme_color_override("font_color", DIM)
	b.add_theme_color_override("font_hover_color", INK)
	b.add_theme_color_override("font_focus_color", INK)
	b.add_theme_color_override("font_pressed_color", GOLD)
	b.add_theme_color_override("font_disabled_color", Color(DIM.r, DIM.g, DIM.b, 0.35))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	b.mouse_entered.connect(func(): if not b.disabled: b.grab_focus())
	return b

# ---------- screens ----------
func _studio() -> void:
	var c = full()
	var bg = ColorRect.new()
	bg.color = Color.BLACK
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	c.add_child(bg)
	var v = VBoxContainer.new()
	v.set_anchors_preset(Control.PRESET_CENTER)
	v.grow_horizontal = Control.GROW_DIRECTION_BOTH
	v.grow_vertical = Control.GROW_DIRECTION_BOTH
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 14)
	c.add_child(v)
	var tr = TextureRect.new()
	tr.texture = load("res://assets/logo-uchihadam.png")
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.custom_minimum_size = Vector2(520, 402)
	v.add_child(tr)
	var a = lab("apresenta", 26, DIM, f_fig)
	a.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(a)
	c.set_meta("logo", tr)
	c.set_meta("sub", a)
	screens.studio = c

func _title() -> void:
	var c = full()
	var bg = ColorRect.new()
	bg.color = Color(0.03, 0.02, 0.06)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	c.add_child(bg)
	title_draw = Control.new()
	title_draw.set_anchors_preset(Control.PRESET_FULL_RECT)
	title_draw.mouse_filter = Control.MOUSE_FILTER_IGNORE
	title_draw.draw.connect(_draw_vortex)
	c.add_child(title_draw)
	var v = VBoxContainer.new()
	v.set_anchors_preset(Control.PRESET_CENTER)
	v.grow_horizontal = Control.GROW_DIRECTION_BOTH
	v.grow_vertical = Control.GROW_DIRECTION_BOTH
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	c.add_child(v)
	var t = lab("VÓRTICE", 170, GOLD, f_syne)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t.add_theme_constant_override("outline_size", 18)
	t.add_theme_color_override("font_outline_color", Color(0.05, 0.02, 0.1))
	v.add_child(t)
	var s = lab("O jogo de cartas de Auren", 34, INK, f_fig)
	s.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(s)
	screens.title = c

func _draw_vortex() -> void:
	var s = title_draw.size
	var c = s * 0.5
	var t = Time.get_ticks_msec() / 1000.0
	for i in 22:
		var r = 40.0 + i * 26.0
		var a0 = t * (0.6 - i * 0.02) + i * 0.45
		var col = Color(0.71, 0.52, 1.0).lerp(GOLD, i / 22.0)
		col.a = 0.5 - i * 0.018
		title_draw.draw_arc(c, r, a0, a0 + PI * 1.2, 64, col, 3.0, true)

func _menu() -> void:
	var c = full()
	var grad = TextureRect.new()
	var gt = GradientTexture2D.new()
	var g = Gradient.new()
	g.set_color(0, Color(0.02, 0.01, 0.04, 0.9))
	g.set_color(1, Color(0, 0, 0, 0))
	gt.gradient = g
	gt.fill_to = Vector2(0.7, 0)
	grad.texture = gt
	grad.set_anchors_preset(Control.PRESET_FULL_RECT)
	grad.stretch_mode = TextureRect.STRETCH_SCALE
	grad.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(grad)
	var v = VBoxContainer.new()
	v.anchor_top = 1.0
	v.anchor_bottom = 1.0
	v.offset_left = 80
	v.offset_top = -700
	v.offset_bottom = -60
	v.add_theme_constant_override("separation", 4)
	c.add_child(v)
	var logo = TextureRect.new()
	logo.texture = load("res://assets/logo-vortice.png")
	logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT
	logo.custom_minimum_size = Vector2(640, 261)
	logo.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.add_child(logo)
	v.add_child(lab("Porto Âmbar · versão de teste", 24, DIM, f_fig))
	var sp = Control.new()
	sp.custom_minimum_size = Vector2(0, 24)
	v.add_child(sp)
	for id in ["play", "cont", "deck", "shop", "world", "opts", "quit"]:
		var b = btn("")
		b.pressed.connect(func(): menu_action.emit(id))
		v.add_child(b)
		menu_btns[id] = b
	var foot = lab("", 19, DIM, f_fig)
	v.add_child(foot)
	menu_btns.foot = foot
	screens.menu = c

func _options() -> void:
	var c = full()
	var bg = ColorRect.new()
	bg.color = Color(0, 0, 0, 0.55)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	c.add_child(bg)
	opt_panel = panel(560)
	opt_panel.set_anchors_preset(Control.PRESET_CENTER)
	opt_panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	opt_panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	c.add_child(opt_panel)
	var v = VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	opt_panel.add_child(v)
	v.add_child(lab("Opções", 44, GOLD, f_syne))
	for spec in [["music", "Música"], ["sfx", "Efeitos sonoros"], ["sens", "Sensibilidade da câmera"]]:
		v.add_child(lab(spec[1], 22, INK))
		var sl = HSlider.new()
		sl.min_value = 0.0 if spec[0] != "sens" else 0.3
		sl.max_value = 1.0 if spec[0] != "sens" else 2.0
		sl.step = 0.05
		sl.value = G.save.get(spec[0], 1.0)
		sl.custom_minimum_size = Vector2(480, 36)
		var key: String = spec[0]
		sl.value_changed.connect(func(val):
			G.save[key] = val
			G.sfx.set_volumes(G.save.music, G.save.sfx)
			G.persist())
		v.add_child(sl)
	var back = btn("Voltar", false)
	back.pressed.connect(func(): menu_action.emit("opts_close"))
	v.add_child(back)
	screens.options = c

func _world_hud() -> void:
	var c = full()
	objective = lab("", 24, INK, f_fig)
	objective.position = Vector2(30, 22)
	objective.add_theme_constant_override("outline_size", 8)
	objective.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.7))
	c.add_child(objective)
	prompt = lab("", 28, GOLD, f_syne_b)
	prompt.anchor_left = 0.5
	prompt.anchor_right = 0.5
	prompt.anchor_top = 0.62
	prompt.offset_left = -400
	prompt.offset_right = 400
	prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	prompt.add_theme_constant_override("outline_size", 10)
	prompt.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	c.add_child(prompt)
	dot = Control.new()
	dot.anchor_left = 0.5
	dot.anchor_top = 0.5
	dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dot.draw.connect(func(): dot.draw_circle(Vector2.ZERO, 3.5, Color(1, 1, 1, 0.8)))
	c.add_child(dot)
	dlg = panel(900)
	dlg.anchor_left = 0.5
	dlg.anchor_right = 0.5
	dlg.anchor_top = 1.0
	dlg.anchor_bottom = 1.0
	dlg.offset_left = -480
	dlg.offset_right = 480
	dlg.offset_top = -250
	dlg.offset_bottom = -40
	var dv = VBoxContainer.new()
	dv.add_theme_constant_override("separation", 8)
	dlg.add_child(dv)
	dlg_name = lab("", 28, GOLD, f_syne_b)
	dv.add_child(dlg_name)
	dlg_text = lab("", 26, INK, f_fig)
	dlg_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	dlg_text.custom_minimum_size = Vector2(880, 0)
	dv.add_child(dlg_text)
	dlg_hint = lab("", 20, DIM, f_fig)
	dlg_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	dv.add_child(dlg_hint)
	var choice = HBoxContainer.new()
	choice.add_theme_constant_override("separation", 18)
	dv.add_child(choice)
	dlg.set_meta("choice", choice)
	dlg.visible = false
	c.add_child(dlg)
	screens.world = c

func _touch() -> void:
	touch_ui = Control.new()
	touch_ui.set_anchors_preset(Control.PRESET_FULL_RECT)
	touch_ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
	touch_ui.draw.connect(_draw_touch)
	root.add_child(touch_ui)
	act_btn = Button.new()
	act_btn.text = "Falar"
	act_btn.anchor_left = 1.0
	act_btn.anchor_right = 1.0
	act_btn.anchor_top = 1.0
	act_btn.anchor_bottom = 1.0
	act_btn.offset_left = -230
	act_btn.offset_top = -170
	act_btn.offset_right = -60
	act_btn.offset_bottom = -70
	act_btn.add_theme_font_override("font", f_syne_b)
	act_btn.add_theme_font_size_override("font_size", 30)
	var sb = StyleBoxFlat.new()
	sb.bg_color = Color(0.94, 0.76, 0.35, 0.9)
	sb.set_corner_radius_all(50)
	act_btn.add_theme_stylebox_override("normal", sb)
	act_btn.add_theme_stylebox_override("hover", sb)
	act_btn.add_theme_stylebox_override("pressed", sb)
	act_btn.add_theme_color_override("font_color", Color(0.1, 0.06, 0.02))
	act_btn.pressed.connect(func(): menu_action.emit("interact"))
	act_btn.visible = false
	touch_ui.add_child(act_btn)
	touch_ui.visible = false

func _draw_touch() -> void:
	if stick_id >= 0:
		touch_ui.draw_circle(stick_c, 90, Color(1, 1, 1, 0.06))
		touch_ui.draw_arc(stick_c, 90, 0, TAU, 48, Color(1, 1, 1, 0.35), 2.0, true)
		touch_ui.draw_circle(stick_c + stick_v * 90, 36, Color(1, 1, 1, 0.3))

func touch_input(e: InputEvent, fp) -> void:
	if not touch_ui.visible:
		return
	var w = root.size.x
	if e is InputEventScreenTouch:
		if e.pressed:
			if e.position.x < w * 0.4 and stick_id < 0:
				stick_id = e.index
				stick_c = e.position
				stick_v = Vector2.ZERO
			elif look_id < 0:
				look_id = e.index
				look_last = e.position
		else:
			if e.index == stick_id:
				stick_id = -1
				stick_v = Vector2.ZERO
				fp.touch_move = Vector2.ZERO
			if e.index == look_id:
				look_id = -1
	elif e is InputEventScreenDrag:
		if e.index == stick_id:
			stick_v = ((e.position - stick_c) / 90.0).limit_length(1.0)
			fp.touch_move = stick_v
		elif e.index == look_id:
			fp.touch_look += e.position - look_last
			look_last = e.position
	touch_ui.queue_redraw()

func show_only(names: Array) -> void:
	for k in screens:
		screens[k].visible = k in names

func fade_to(a: float, t := 0.5) -> void:
	var tw = fade.create_tween()
	tw.tween_property(fade, "color:a", a, t)
	await tw.finished

func say(who: String, text: String, hint := "Clique, toque ou aperte E para continuar") -> void:
	dlg.visible = true
	dlg_name.text = who
	dlg_text.text = text
	dlg_hint.text = hint
	for ch in dlg.get_meta("choice").get_children():
		ch.queue_free()
	G.sfx.play("talk", -6.0, 0.15)

func choices(opts: Array) -> void:
	var box: HBoxContainer = dlg.get_meta("choice")
	dlg_hint.text = ""
	for o in opts:
		var b = btn(o[1], true)
		var sb = StyleBoxFlat.new()
		sb.bg_color = Color(0.94, 0.76, 0.35) if o[0] != "no" else Color(0.25, 0.2, 0.32)
		sb.set_corner_radius_all(26)
		sb.content_margin_left = 24
		sb.content_margin_right = 24
		sb.content_margin_top = 8
		sb.content_margin_bottom = 8
		b.add_theme_stylebox_override("normal", sb)
		b.add_theme_stylebox_override("hover", sb)
		b.add_theme_stylebox_override("pressed", sb)
		b.add_theme_color_override("font_color", Color(0.1, 0.06, 0.02) if o[0] != "no" else INK)
		b.add_theme_color_override("font_hover_color", Color(0.1, 0.06, 0.02) if o[0] != "no" else INK)
		b.add_theme_font_size_override("font_size", 26)
		var id: String = o[0]
		b.pressed.connect(func(): menu_action.emit("choice:" + id))
		box.add_child(b)

func hide_dialog() -> void:
	dlg.visible = false

func _process(_d: float) -> void:
	if screens.title.visible:
		title_draw.queue_redraw()

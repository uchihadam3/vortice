extends CanvasLayer
## "Mundo": the living circuit at a glance. Ranking (everyone, with tiers), the Gazeta do Vórtice (news of the
## days), the Hall dos Campeões (world champions since year 1) and the calendar with the next tournament.
signal closed

const GOLD := Color(0.94, 0.76, 0.35)
const INK := Color(0.95, 0.92, 0.98)
const DIM := Color(0.68, 0.63, 0.75)

var f_syne: FontVariation
var f_fig: FontVariation
var body: VBoxContainer
var head_lbl: Label
var tab_btns := {}
var tab := "ranking"

func _font(path: String, w: int) -> FontVariation:
	var f = FontVariation.new()
	f.base_font = load(path)
	f.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): w}
	return f

func open() -> void:
	layer = 15
	f_syne = _font("res://assets/fonts/Syne.ttf", 800)
	f_fig = _font("res://assets/fonts/Figtree.ttf", 500)
	var root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(root)
	var bg = ColorRect.new()
	bg.color = Color(0.04, 0.025, 0.07, 0.97)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(bg)
	var m = MarginContainer.new()
	m.set_anchors_preset(Control.PRESET_FULL_RECT)
	for k in ["left", "right"]:
		m.add_theme_constant_override("margin_" + k, 40)
	m.add_theme_constant_override("margin_top", 22)
	m.add_theme_constant_override("margin_bottom", 22)
	root.add_child(m)
	var col = VBoxContainer.new()
	col.add_theme_constant_override("separation", 12)
	m.add_child(col)
	var head = HBoxContainer.new()
	head.add_theme_constant_override("separation", 16)
	col.add_child(head)
	var title = _lab("Mundo", 44, GOLD, f_syne)
	title.autowrap_mode = TextServer.AUTOWRAP_OFF
	head.add_child(title)
	head_lbl = _lab("", 20, DIM, f_fig)
	head_lbl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(head_lbl)
	var pass_day = _btn("Passar o dia", false)
	pass_day.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	pass_day.pressed.connect(func():
		G.world.next_day()
		G.persist()
		G.sfx.play("whoosh", -6.0)
		_refresh())
	head.add_child(pass_day)
	var back = _btn("Voltar", true)
	back.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	back.pressed.connect(func():
		G.persist()
		closed.emit()
		queue_free())
	head.add_child(back)
	var tabs = HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 10)
	col.add_child(tabs)
	for t in [["ranking", "Ranking"], ["gazeta", "Gazeta do Vórtice"], ["hall", "Hall dos Campeões"]]:
		var b = _btn(t[1], false)
		b.toggle_mode = true
		b.pressed.connect(func():
			tab = t[0]
			_refresh())
		tab_btns[t[0]] = b
		tabs.add_child(b)
	var sc = ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.scroll_deadzone = 14
	col.add_child(sc)
	body = VBoxContainer.new()
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 6)
	sc.add_child(body)
	_refresh()

func _lab(t: String, size: int, c: Color, font: Font) -> Label:
	var l = Label.new()
	l.text = t
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", c)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

func _btn(t: String, primary: bool) -> Button:
	var b = Button.new()
	b.text = t
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_override("font", f_syne)
	b.add_theme_font_size_override("font_size", 21)
	for st in ["normal", "hover", "pressed", "hover_pressed"]:
		var sb = StyleBoxFlat.new()
		var on = st.begins_with("pressed") or st == "hover_pressed"
		sb.bg_color = GOLD if (primary or on) else Color(0.26, 0.22, 0.34) if st == "normal" else Color(0.34, 0.3, 0.44)
		sb.set_corner_radius_all(22)
		sb.content_margin_left = 20
		sb.content_margin_right = 20
		sb.content_margin_top = 8
		sb.content_margin_bottom = 8
		b.add_theme_stylebox_override(st, sb)
	b.add_theme_color_override("font_color", Color(0.1, 0.06, 0.02) if primary else INK)
	b.add_theme_color_override("font_pressed_color", Color(0.1, 0.06, 0.02))
	b.add_theme_color_override("font_hover_pressed_color", Color(0.1, 0.06, 0.02))
	return b

func _refresh() -> void:
	var W = G.world
	var me = W.data.me
	var t = W.tier(me.r)
	head_lbl.text = "%s   ·   você: %dº lugar, %d pontos (%s)" % [W.date_text(), W.my_rank(), me.r, t[1]]
	for k in tab_btns:
		tab_btns[k].set_pressed_no_signal(k == tab)
	for ch in body.get_children():
		ch.queue_free()
	match tab:
		"ranking":
			_ranking()
		"gazeta":
			_gazeta()
		"hall":
			_hall()

func _row(cells: Array, highlight := false) -> void:
	var p = PanelContainer.new()
	var sb = StyleBoxFlat.new()
	sb.bg_color = Color(0.94, 0.76, 0.35, 0.22) if highlight else Color(1, 1, 1, 0.04)
	sb.set_corner_radius_all(8)
	sb.content_margin_left = 14
	sb.content_margin_right = 14
	sb.content_margin_top = 6
	sb.content_margin_bottom = 6
	p.add_theme_stylebox_override("panel", sb)
	var h = HBoxContainer.new()
	h.add_theme_constant_override("separation", 14)
	p.add_child(h)
	for c in cells:
		var l = RichTextLabel.new()
		l.bbcode_enabled = true
		l.fit_content = true
		l.scroll_active = false
		l.autowrap_mode = TextServer.AUTOWRAP_OFF
		l.add_theme_font_override("normal_font", f_fig)
		l.add_theme_font_override("bold_font", f_syne)
		l.add_theme_font_size_override("normal_font_size", 20)
		l.add_theme_font_size_override("bold_font_size", 20)
		l.custom_minimum_size = Vector2(c[1], 0)
		if c[1] == 0:
			l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.text = c[0]
		h.add_child(l)
	body.add_child(p)

func _ranking() -> void:
	var W = G.world
	var list: Array = W.ranking()
	var mine = W.my_rank()
	for i in list.size():
		var p: Dictionary = list[i]
		# show the top 40, plus the rows around you
		if i >= 40 and abs(i + 1 - mine) > 3:
			continue
		var t = W.tier(p.r)
		var sp = " ".join(p.sp.map(func(s): return "[color=#%s]%s[/color]" % [G.SP[s].c.to_html(false), G.SP[s].n]))
		var arq = " · ".join(p.arq.map(func(a): return W.ARQ_NAME.get(a, a)))
		var name = "[b]%s[/b]" % p.n + ("  [color=#f0c35a]★ campeã mundial[/color]" if p.get("id", "") == "selene" else "")
		_row([["[b]%dº[/b]" % (i + 1), 60], [name, 0], [sp + ("  " + arq if arq != "" else ""), 360],
			["[color=#%s]%s[/color]" % [Color(t[2]).to_html(false), t[1]], 110], ["[b]%d[/b]" % p.r, 70], ["%dV %dD" % [p.w, p.l], 100]], p.get("me", false))

func _gazeta() -> void:
	var W = G.world
	body.add_child(_lab("GAZETA DO VÓRTICE", 30, GOLD, f_syne))
	for n in W.data.news:
		_row([["[color=#8a8298]dia %d[/color]" % n.day, 80], [n.t, 0]])

func _hall() -> void:
	var W = G.world
	body.add_child(_lab("Campeões Mundiais", 30, GOLD, f_syne))
	var list: Array = W.data.champions.duplicate()
	list.reverse()
	for c in list:
		_row([["[b]ano %d[/b]" % c[0], 110], ["[b]%s[/b]" % c[1], 0], [c[2], 380]], c == W.data.champions[-1])

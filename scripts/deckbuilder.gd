extends CanvasLayer
## Deck builder: your collection on the left (filter by species, type and cost), the card you touched in the
## middle with its rules, your 30-card deck on the right with its cost curve. Tap a card to add a copy,
## tap a line of the deck to take one out. Rules: exactly 30 cards, up to 3 copies (Lendárias: 1).
signal closed

const DECK_SIZE := 30
const GOLD := Color(0.94, 0.76, 0.35)
const INK := Color(0.95, 0.92, 0.98)
const DIM := Color(0.68, 0.63, 0.75)
const CRYSTAL := Color("#7fdcff")

var deck: Array = []
var f_syne: FontVariation
var f_syne_b: FontVariation
var f_fig: FontVariation
var grid: GridContainer
var grid_scroll: ScrollContainer
var deck_box: VBoxContainer
var count_lbl: Label
var info_lbl: Label
var curve: Control
var pv_tex: TextureRect
var pv_text: RichTextLabel
var warn: Label
var filt_sp := ""        # "" = all, species id, or "apoio"
var filt_cost := -1      # -1 = all, 0..6, 7 = 7+
var thumbs := {}
var tiles := {}          # id -> {node, badge}
var sp_btns := {}
var cost_btns := {}
var dirty = false

func _font(path: String, w: int) -> FontVariation:
	var f = FontVariation.new()
	f.base_font = load(path)
	f.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): w}
	return f

func open() -> void:
	layer = 15
	f_syne = _font("res://assets/fonts/Syne.ttf", 800)
	f_syne_b = _font("res://assets/fonts/Syne.ttf", 700)
	f_fig = _font("res://assets/fonts/Figtree.ttf", 500)
	deck = G.player_deck()
	_build()
	_refresh_grid()
	_refresh_deck()
	_preview(deck[0] if deck.size() > 0 else G.CARDS[0].id)

func _thumb(id: String) -> Texture2D:
	if not thumbs.has(id):
		thumbs[id] = load("res://assets/cards/thumb/%s.png" % id)
	return thumbs[id]

func _lab(t: String, size: int, col: Color, font: Font) -> Label:
	var l = Label.new()
	l.text = t
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

func _chip(t: String, col: Color) -> Button:
	var b = Button.new()
	b.text = t
	b.toggle_mode = true
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_override("font", f_syne_b)
	b.add_theme_font_size_override("font_size", 20)
	for st in ["normal", "hover", "pressed", "hover_pressed"]:
		var sb = StyleBoxFlat.new()
		var on = st.begins_with("pressed") or st == "hover_pressed"
		sb.bg_color = col if on else Color(col, 0.16 if st == "normal" else 0.3)
		sb.border_color = col
		sb.set_border_width_all(2)
		sb.set_corner_radius_all(20)
		sb.content_margin_left = 16
		sb.content_margin_right = 16
		sb.content_margin_top = 6
		sb.content_margin_bottom = 6
		b.add_theme_stylebox_override(st, sb)
	b.add_theme_color_override("font_color", INK)
	b.add_theme_color_override("font_pressed_color", Color(0.08, 0.05, 0.1))
	b.add_theme_color_override("font_hover_pressed_color", Color(0.08, 0.05, 0.1))
	return b

func _btn(t: String, primary := true) -> Button:
	var b = Button.new()
	b.text = t
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_override("font", f_syne_b)
	b.add_theme_font_size_override("font_size", 22)
	var sb = StyleBoxFlat.new()
	sb.bg_color = GOLD if primary else Color(0.26, 0.22, 0.34)
	sb.set_corner_radius_all(24)
	sb.content_margin_left = 22
	sb.content_margin_right = 22
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	b.add_theme_stylebox_override("normal", sb)
	var sh = sb.duplicate()
	sh.bg_color = sb.bg_color.lightened(0.15)
	b.add_theme_stylebox_override("hover", sh)
	b.add_theme_stylebox_override("pressed", sh)
	b.add_theme_color_override("font_color", Color(0.1, 0.06, 0.02) if primary else INK)
	b.add_theme_color_override("font_hover_color", Color(0.1, 0.06, 0.02) if primary else INK)
	return b

func _build() -> void:
	var root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(root)
	var bg = ColorRect.new()
	bg.color = Color(0.05, 0.035, 0.08, 0.97)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(bg)
	var m = MarginContainer.new()
	m.set_anchors_preset(Control.PRESET_FULL_RECT)
	for k in ["left", "right"]:
		m.add_theme_constant_override("margin_" + k, 28)
	m.add_theme_constant_override("margin_top", 18)
	m.add_theme_constant_override("margin_bottom", 18)
	root.add_child(m)
	var col = VBoxContainer.new()
	col.add_theme_constant_override("separation", 12)
	m.add_child(col)
	# header
	var head = HBoxContainer.new()
	head.add_theme_constant_override("separation", 18)
	col.add_child(head)
	head.add_child(_lab("Baralho", 44, GOLD, f_syne))
	count_lbl = _lab("", 30, INK, f_syne_b)
	count_lbl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(count_lbl)
	var sp = Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(sp)
	var have = G.collection().keys().size()
	var note = _lab("Coleção: %d de %d cartas" % [have, G.CARDS.size()], 20, DIM, f_fig)
	note.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(note)
	var auto = _btn("Completar", false)
	auto.pressed.connect(_auto_fill)
	head.add_child(auto)
	var clear = _btn("Limpar", false)
	clear.pressed.connect(func():
		deck.clear()
		dirty = true
		_refresh_deck()
		_refresh_grid())
	head.add_child(clear)
	var back = _btn("Salvar e voltar")
	back.pressed.connect(_close)
	head.add_child(back)
	# filters
	var fl = HBoxContainer.new()
	fl.add_theme_constant_override("separation", 8)
	col.add_child(fl)
	var all = _chip("Todas", INK)
	all.button_pressed = true
	all.pressed.connect(func(): _set_sp(""))
	sp_btns[""] = all
	fl.add_child(all)
	for s in G.ORDER:
		var b = _chip(G.SP[s].n, G.SP[s].c)
		b.pressed.connect(func(): _set_sp(s))
		sp_btns[s] = b
		fl.add_child(b)
	var ap = _chip("Apoio", Color("#a05aff"))
	ap.pressed.connect(func(): _set_sp("apoio"))
	sp_btns["apoio"] = ap
	fl.add_child(ap)
	var gap = Control.new()
	gap.custom_minimum_size = Vector2(18, 0)
	fl.add_child(gap)
	for c in range(-1, 8):
		var b2 = _chip("◆" if c < 0 else ("7+" if c == 7 else str(c)), CRYSTAL)
		if c < 0:
			b2.button_pressed = true
		b2.pressed.connect(func(): _set_cost(c))
		cost_btns[c] = b2
		fl.add_child(b2)
	# body: collection | preview | deck
	var body = HBoxContainer.new()
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 20)
	col.add_child(body)
	grid_scroll = ScrollContainer.new()
	grid_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid_scroll.size_flags_stretch_ratio = 2.6
	grid_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	grid_scroll.scroll_deadzone = 14
	body.add_child(grid_scroll)
	grid = GridContainer.new()
	grid.columns = 5
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	grid_scroll.add_child(grid)
	var mid = VBoxContainer.new()
	mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mid.size_flags_stretch_ratio = 1.0
	mid.add_theme_constant_override("separation", 8)
	body.add_child(mid)
	pv_tex = TextureRect.new()
	pv_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pv_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	pv_tex.custom_minimum_size = Vector2(0, 400)
	mid.add_child(pv_tex)
	pv_text = RichTextLabel.new()
	pv_text.bbcode_enabled = true
	pv_text.fit_content = true
	pv_text.scroll_active = false
	pv_text.add_theme_font_override("normal_font", f_fig)
	pv_text.add_theme_font_override("bold_font", f_syne_b)
	pv_text.add_theme_font_size_override("normal_font_size", 18)
	pv_text.add_theme_font_size_override("bold_font_size", 18)
	mid.add_child(pv_text)
	var right = VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.size_flags_stretch_ratio = 1.15
	right.add_theme_constant_override("separation", 8)
	body.add_child(right)
	info_lbl = _lab("", 18, DIM, f_fig)
	right.add_child(info_lbl)
	curve = Control.new()
	curve.custom_minimum_size = Vector2(0, 92)
	curve.draw.connect(_draw_curve)
	right.add_child(curve)
	warn = _lab("", 18, Color(1.0, 0.6, 0.5), f_fig)
	warn.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	right.add_child(warn)
	var ds = ScrollContainer.new()
	ds.size_flags_vertical = Control.SIZE_EXPAND_FILL
	ds.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	ds.scroll_deadzone = 14
	right.add_child(ds)
	deck_box = VBoxContainer.new()
	deck_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	deck_box.add_theme_constant_override("separation", 4)
	ds.add_child(deck_box)

func _set_sp(s: String) -> void:
	filt_sp = s
	for k in sp_btns:
		sp_btns[k].set_pressed_no_signal(k == s)
	_refresh_grid()
	grid_scroll.scroll_vertical = 0

func _set_cost(c: int) -> void:
	filt_cost = c
	for k in cost_btns:
		cost_btns[k].set_pressed_no_signal(k == c)
	_refresh_grid()
	grid_scroll.scroll_vertical = 0

func _visible_cards() -> Array:
	var out: Array = []
	for c in G.CARDS:
		if filt_sp == "apoio" and c.t == "ser":
			continue
		if filt_sp != "" and filt_sp != "apoio" and c.s != filt_sp:
			continue
		if filt_cost >= 0 and (c.c != filt_cost if filt_cost < 7 else c.c < 7):
			continue
		out.append(c)
	out.sort_custom(func(a, b): return [a.c, a.f, a.n] < [b.c, b.f, b.n])
	return out

func _max_copies(c: Dictionary) -> int:
	return min(1 if c.r == "L" else 3, G.owned(c.id))

func _rule_max(c: Dictionary) -> int:
	return 1 if c.r == "L" else 3

func _refresh_grid() -> void:
	for ch in grid.get_children():
		ch.queue_free()
	tiles.clear()
	for c in _visible_cards():
		var tile = Control.new()
		tile.custom_minimum_size = Vector2(160, 224)
		tile.mouse_filter = Control.MOUSE_FILTER_PASS
		var tr = TextureRect.new()
		tr.texture = _thumb(c.id)
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		tr.set_anchors_preset(Control.PRESET_FULL_RECT)
		tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tile.add_child(tr)
		var badge = _lab("", 22, INK, f_syne)
		badge.add_theme_constant_override("outline_size", 8)
		badge.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
		badge.position = Vector2(112, 186)
		tile.add_child(badge)
		var id: String = c.id
		tile.gui_input.connect(func(e): _tile_input(e, id))
		tile.mouse_entered.connect(func(): _preview(id))
		grid.add_child(tile)
		tiles[id] = {"node": tile, "img": tr, "badge": badge}
		_update_tile(id)

func _update_tile(id: String) -> void:
	if not tiles.has(id):
		return
	var n = deck.count(id)
	var c: Dictionary = G.by_id[id]
	var t: Dictionary = tiles[id]
	var own = G.owned(id)
	t.badge.text = "%d/%d" % [n, own] if own > 0 else ""
	t.badge.add_theme_color_override("font_color", GOLD if n >= _max_copies(c) else INK)
	if own == 0:
		t.img.modulate = Color(0.22, 0.2, 0.26)
	else:
		t.img.modulate = Color(1, 1, 1) if n < _max_copies(c) else Color(0.6, 0.6, 0.65)

var press_pos = Vector2.ZERO
func _tile_input(e: InputEvent, id: String) -> void:
	if (e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT) or e is InputEventScreenTouch:
		if e is InputEventMouseButton and e.device == -1 and G.main and G.main.touch_mode:
			return
		if e.pressed:
			press_pos = e.position
		elif e.position.distance_to(press_pos) < 14:
			_add(id)
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_RIGHT and e.pressed:
		_remove(id)

func _add(id: String) -> void:
	var c: Dictionary = G.by_id[id]
	_preview(id)
	if G.owned(id) == 0:
		warn.text = "Você ainda não tem %s. Consiga em boosters na Loja." % c.n
		G.sfx.play_pitch("ui", -6.0, 0.6)
		return
	if deck.count(id) >= _max_copies(c):
		if deck.count(id) < _rule_max(c):
			warn.text = "Você só tem %d de %s." % [G.owned(id), c.n]
		else:
			warn.text = "Máximo de %d %s de %s." % [_rule_max(c), "cópia" if _rule_max(c) == 1 else "cópias", c.n]
		G.sfx.play_pitch("ui", -6.0, 0.6)
		return
	if deck.size() >= DECK_SIZE:
		warn.text = "O baralho já tem %d cartas: tire uma antes (toque nela na lista)." % DECK_SIZE
		G.sfx.play_pitch("ui", -6.0, 0.6)
		return
	deck.append(id)
	dirty = true
	G.sfx.play("card_place", -8.0)
	_pop(tiles[id].node if tiles.has(id) else null)
	_update_tile(id)
	_refresh_deck()

func _remove(id: String) -> void:
	var i = deck.find(id)
	if i < 0:
		return
	deck.remove_at(i)
	dirty = true
	G.sfx.play("card_slide", -10.0)
	_update_tile(id)
	_refresh_deck()

func _pop(n: Control) -> void:
	if n == null:
		return
	n.pivot_offset = n.size * 0.5
	n.scale = Vector2.ONE * 1.08
	n.create_tween().tween_property(n, "scale", Vector2.ONE, 0.18).set_trans(Tween.TRANS_BACK)

func _refresh_deck() -> void:
	for ch in deck_box.get_children():
		ch.queue_free()
	var ids: Array = []
	for id in deck:
		if not ids.has(id):
			ids.append(id)
	ids.sort_custom(func(a, b): return [G.by_id[a].c, G.by_id[a].n] < [G.by_id[b].c, G.by_id[b].n])
	for id in ids:
		var c: Dictionary = G.by_id[id]
		var row = Button.new()
		row.focus_mode = Control.FOCUS_NONE
		row.custom_minimum_size = Vector2(0, 40)
		var colr: Color = G.SP[c.s].c if c.t == "ser" else Color("#a05aff")
		var sb = StyleBoxFlat.new()
		sb.bg_color = Color(colr.darkened(0.72), 0.95)
		sb.border_color = colr
		sb.border_width_left = 6
		sb.set_corner_radius_all(6)
		row.add_theme_stylebox_override("normal", sb)
		var sh = sb.duplicate()
		sh.bg_color = Color(colr.darkened(0.55), 0.95)
		row.add_theme_stylebox_override("hover", sh)
		row.add_theme_stylebox_override("pressed", sh)
		var h = HBoxContainer.new()
		h.set_anchors_preset(Control.PRESET_FULL_RECT)
		h.offset_left = 14
		h.offset_right = -10
		h.add_theme_constant_override("separation", 10)
		h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(h)
		var cl = _lab("◆%d" % c.c, 20, CRYSTAL, f_syne)
		cl.custom_minimum_size = Vector2(44, 0)
		cl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(cl)
		var nl = _lab(c.n, 19, INK, f_fig)
		nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		nl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		nl.clip_text = true
		h.add_child(nl)
		if c.t == "ser":
			var fl = _lab(str(c.f), 20, colr, f_syne)
			fl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			h.add_child(fl)
		var xl = _lab("×%d" % deck.count(id), 20, GOLD, f_syne_b)
		xl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(xl)
		row.pressed.connect(func():
			_preview(id)
			_remove(id))
		row.mouse_entered.connect(func(): _preview(id))
		deck_box.add_child(row)
	var n = deck.size()
	count_lbl.text = "%d/%d" % [n, DECK_SIZE]
	count_lbl.add_theme_color_override("font_color", Color(0.5, 1.0, 0.6) if n == DECK_SIZE else INK)
	var seres = deck.filter(func(x): return G.by_id[x].t == "ser").size()
	var sps: Array = G.deck_species(deck).map(func(s): return G.SP[s].n)
	info_lbl.text = "%d Seres · %d de apoio · %s" % [seres, n - seres, " e ".join(sps) if sps.size() > 0 else "sem espécie"]
	var cheap = deck.filter(func(x): return G.by_id[x].t == "ser" and G.by_id[x].c <= 2).size()
	if n < DECK_SIZE:
		warn.text = "Faltam %d cartas. Toque nas cartas à esquerda, ou em Completar." % (DECK_SIZE - n)
	elif cheap < 7:
		warn.text = "Dica: só %d Seres de custo 2 ou menos. Nas primeiras rodadas você pode ficar sem jogada." % cheap
	else:
		warn.text = ""
	curve.queue_redraw()

func _draw_curve() -> void:
	var counts = []
	counts.resize(8)
	counts.fill(0)
	for id in deck:
		counts[min(7, G.by_id[id].c)] += 1
	var mx = max(1, counts.max())
	var w = curve.size.x / 8.0
	for i in 8:
		var h = (curve.size.y - 26) * counts[i] / float(mx)
		var r = Rect2(i * w + 6, curve.size.y - 22 - h, w - 12, h)
		curve.draw_rect(r, Color(CRYSTAL, 0.85))
		if counts[i] > 0:
			curve.draw_string(f_syne_b, Vector2(i * w + 6, r.position.y - 3), str(counts[i]), HORIZONTAL_ALIGNMENT_CENTER, w - 12, 15, INK)
		curve.draw_string(f_fig, Vector2(i * w, curve.size.y - 3), "7+" if i == 7 else str(i), HORIZONTAL_ALIGNMENT_CENTER, w, 15, DIM)

func _preview(id: String) -> void:
	var c: Dictionary = G.by_id[id]
	pv_tex.texture = _thumb(id)
	var t = "[font_size=24][b]%s[/b][/font_size]\n" % c.n
	var rar = {"C": "Comum", "I": "Rara", "R": "Épica", "L": "Lendária"}[c.r]
	if c.t == "ser":
		t += "[color=#7fdcff]◆%d[/color] · Número [b]%d[/b] · [color=#%s]%s[/color] · %s\n" % [c.c, c.f, G.SP[c.s].c.to_html(false), G.SP[c.s].n, rar]
		var hl = G.hunts_list(c.s).map(func(s): return "[color=#%s]%s[/color]" % [G.SP[s].c.to_html(false), G.SP[s].n])
		t += "[color=#7dff8a]Caça:[/color] %s\n" % ", ".join(hl)
	else:
		t += "[color=#7fdcff]◆%d[/color] · %s · %s\n%s\n" % [c.c, G.TYPES[c.t], rar, c.get("txt", "")]
	for k in c.kw:
		var relic: bool = G.KW.get(k.split(":")[0], {}).get("relic", false)
		t += "[color=#%s][b]%s[/b][/color] — %s\n" % ["7fc0ff" if relic else "d8b6ff", G.kw_name(k), G.kw_text(k, true)]
	pv_text.text = t

## Fills the deck up to 30 with the best cards of the species already in it (or the starter species).
func _auto_fill() -> void:
	var sps: Array = G.deck_species(deck)
	if sps.is_empty():
		sps = G.STARTER.deck
	var arq: Array = []
	for id in deck:
		var a = G.by_id[id].get("arq", "")
		if a != "" and not arq.has(a):
			arq.append(a)
	var pool: Array = G.deck_of(sps, arq, randi())
	for id in pool:
		if deck.size() >= DECK_SIZE:
			break
		if deck.count(id) < _max_copies(G.by_id[id]):
			deck.append(id)
	# not enough of those? fill with the best cards you own
	if deck.size() < DECK_SIZE:
		var mine: Array = G.collection().keys()
		mine.sort_custom(func(a, b): return G.by_id[a].f > G.by_id[b].f)
		for id in mine:
			while deck.size() < DECK_SIZE and deck.count(id) < _max_copies(G.by_id[id]):
				deck.append(id)
	dirty = true
	G.sfx.play("shuffle", -6.0)
	_refresh_deck()
	_refresh_grid()

func _close() -> void:
	if deck.size() != DECK_SIZE:
		warn.text = "O baralho precisa ter exatamente %d cartas para jogar. Use Completar ou adicione cartas." % DECK_SIZE
		G.sfx.play_pitch("ui", -6.0, 0.6)
		return
	G.save.deck = deck.duplicate()
	G.persist()
	closed.emit()
	queue_free()

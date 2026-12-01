extends CanvasLayer
## New game: choose your first deck. Six ready-made decks, each a different way to play.
## The chosen deck becomes your whole collection; everything else comes from boosters, prizes and trades.
signal chosen

const GOLD := Color(0.94, 0.76, 0.35)
const INK := Color(0.95, 0.92, 0.98)
const DIM := Color(0.72, 0.67, 0.8)

const DECKS := [
	{"n": "Guarda do Porto", "sp": ["hum", "vae"], "arq": ["guarda", "prisma"], "hero": "doran",
	 "d": "Defesa. Escudos e Relíquias que protegem seus Humanos da caça. Vence pela paciência."},
	{"n": "Mercadores do Brejo", "sp": ["hum", "mur"], "arq": ["mercadores", "ladroes"], "hero": "grux",
	 "d": "Vantagem. Compra cartas extras e rouba pontos de quem está na frente."},
	{"n": "Enxame Âmbar", "sp": ["oss", "mur"], "arq": ["enxame", "mineradores"], "hero": "kherra",
	 "d": "Crescimento. Cada Relíquia Ossari deixa o enxame mais forte."},
	{"n": "Fúria da Caldeira", "sp": ["pyr", "oss"], "arq": ["furia", "demolicao"], "hero": "magmor",
	 "d": "Ataque. Fica mais forte quando está perdendo e derruba Relíquias rivais."},
	{"n": "Eclipse do Vazio", "sp": ["nhu", "pyr"], "arq": ["eclipse", "silencio"], "hero": "leviata",
	 "d": "Controle. Faz o menor número vencer e cala as habilidades do rival."},
	{"n": "Espelhos de Cristal", "sp": ["vae", "nhu"], "arq": ["espelhos", "visao"], "hero": "seraphel",
	 "d": "Truques. Copia o maior número da mesa e enxerga a mão do rival."},
]

var f_syne: FontVariation
var f_fig: FontVariation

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
	col.add_theme_constant_override("separation", 14)
	m.add_child(col)
	col.add_child(_lab("Escolha seu primeiro baralho", 44, GOLD, f_syne))
	col.add_child(_lab("Cada baralho é um jeito diferente de jogar. As outras cartas você consegue em boosters, torneios e trocas.", 20, DIM, f_fig))
	var grid = GridContainer.new()
	grid.columns = 3
	grid.size_flags_vertical = Control.SIZE_EXPAND_FILL
	grid.add_theme_constant_override("h_separation", 18)
	grid.add_theme_constant_override("v_separation", 18)
	col.add_child(grid)
	for d in DECKS:
		grid.add_child(_option(d))
	if Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--autotest")):
		get_tree().create_timer(1.5).timeout.connect(func(): _choose(DECKS[0]))

func _lab(t: String, size: int, c: Color, font: Font) -> Label:
	var l = Label.new()
	l.text = t
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", c)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

func _option(d: Dictionary) -> Control:
	var b = Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.size_flags_vertical = Control.SIZE_EXPAND_FILL
	b.custom_minimum_size = Vector2(0, 230)
	var c1: Color = G.SP[d.sp[0]].c
	var sb = StyleBoxFlat.new()
	sb.bg_color = Color(c1.darkened(0.82), 0.95)
	sb.border_color = c1
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(18)
	b.add_theme_stylebox_override("normal", sb)
	var sh = sb.duplicate()
	sh.bg_color = Color(c1.darkened(0.68), 0.95)
	sh.border_color = GOLD
	b.add_theme_stylebox_override("hover", sh)
	b.add_theme_stylebox_override("pressed", sh)
	var h = HBoxContainer.new()
	h.set_anchors_preset(Control.PRESET_FULL_RECT)
	h.offset_left = 14
	h.offset_top = 14
	h.offset_right = -14
	h.offset_bottom = -14
	h.add_theme_constant_override("separation", 14)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(h)
	var tr = TextureRect.new()
	tr.texture = load("res://assets/cards/thumb/%s.png" % d.hero)
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.custom_minimum_size = Vector2(140, 196)
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(tr)
	var v = VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 6)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(v)
	v.add_child(_lab(d.n, 26, INK, f_syne))
	var sp = RichTextLabel.new()
	sp.bbcode_enabled = true
	sp.fit_content = true
	sp.scroll_active = false
	sp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sp.add_theme_font_override("normal_font", f_syne)
	sp.add_theme_font_size_override("normal_font_size", 18)
	sp.text = " · ".join(d.sp.map(func(s): return "[color=#%s]%s[/color]" % [G.SP[s].c.to_html(false), G.SP[s].n]))
	v.add_child(sp)
	v.add_child(_lab(d.d, 18, DIM, f_fig))
	b.pressed.connect(func(): _choose(d))
	b.mouse_entered.connect(func(): G.sfx.play("hover", -10.0))
	return b

func _choose(d: Dictionary) -> void:
	G.sfx.play("relic", -2.0, 0.0)
	var deck: Array = G.deck_of(d.sp, d.arq, randi())
	var col = {}
	for id in deck:
		col[id] = col.get(id, 0) + 1
	G.save.deck = deck
	G.save.collection = col
	G.save.amber = 300
	G.save.wins = 0
	G.save.losses = 0
	G.save.starter = d.n
	G.world.setup(null)
	G.save.world = G.world.data
	G.persist()
	chosen.emit()
	queue_free()

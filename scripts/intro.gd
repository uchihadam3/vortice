extends Node
## Opening sequence: Uchihadam Production logo ("apresenta") → cinematic over planet Auren → Vórtice logo.
## Everything is built in code: a starry sky, the planet with its atmosphere and two moons, the Vórtice in orbit
## and real cards spiralling out of it. Any tap skips ahead.
signal done

var layer: CanvasLayer
var black: ColorRect
var studio: Control
var s_logo: TextureRect
var s_sub: Label
var s_glow: TextureRect
var dust: CPUParticles2D
var caption: Label
var caption2: Label
var title_root: Control
var t_logo: TextureRect
var t_hint: Label
var flash: ColorRect

var world: Node3D
var cam: Camera3D
var planet: MeshInstance3D
var vortex: MeshInstance3D
var vortex_mat: ShaderMaterial
var cards: Array = []
var t = 0.0
var phase = "studio"
var skip_req = false
var finished = false
var f_syne: FontVariation
var f_fig: FontVariation

const ORIGIN := Vector3(0, 400, 0)   # far from the cantina, so nothing of it shows
const HERO := ["doran", "sirena", "kherra", "gulo", "ignar", "medusa", "aurelion", "leviata", "magmor", "seraphel", "grux", "nyxthal"]

func _font(path: String, w: int, spacing := 0) -> FontVariation:
	var f = FontVariation.new()
	f.base_font = load(path)
	f.variation_opentype = {"wght": w}
	f.spacing_glyph = spacing
	return f

func start() -> void:
	f_syne = _font("res://assets/fonts/Syne.ttf", 700, 6)
	f_fig = _font("res://assets/fonts/Figtree.ttf", 500, 1)
	_build_world()
	_build_ui()
	_run()

# ---------------------------------------------------------------- 3D
func _build_world() -> void:
	world = Node3D.new()
	add_child(world)
	world.position = ORIGIN
	cam = Camera3D.new()
	cam.fov = 48
	cam.far = 4000
	world.add_child(cam)
	var env = Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky = Sky.new()
	var sm = PanoramaSkyMaterial.new()
	sm.panorama = load("res://assets/intro/sky.png")
	sm.energy_multiplier = 1.0
	sky.sky_material = sm
	env.sky = sky
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.glow_enabled = true
	env.glow_intensity = 1.1
	env.glow_bloom = 0.12
	env.glow_hdr_threshold = 0.9
	cam.environment = env
	# planet Auren, its atmosphere and two moons
	planet = _sphere(60.0, _shader(PLANET))
	planet.material_override.set_shader_parameter("albedo", load("res://assets/intro/auren.png"))
	planet.material_override.set_shader_parameter("fx", load("res://assets/intro/auren_fx.png"))
	planet.position = Vector3(48, -52, -150)
	world.add_child(planet)
	var atmo = _sphere(64.5, _shader(ATMO))
	planet.add_child(atmo)
	for m in [[Vector3(-70, 34, -260), 7.0, Color(0.85, 0.8, 0.95)], [Vector3(-28, 52, -330), 3.6, Color(1.0, 0.75, 0.55)]]:
		var mm = ShaderMaterial.new()
		mm.shader = _shader(MOON)
		mm.set_shader_parameter("tint", m[2])
		mm.set_shader_parameter("tex", load("res://assets/intro/moon.png"))
		var moon = _sphere(m[1], null)
		moon.material_override = mm
		moon.position = m[0]
		world.add_child(moon)
	# the Vórtice: a slow golden spiral hanging over the planet's edge
	vortex = MeshInstance3D.new()
	var q = QuadMesh.new()
	q.size = Vector2(90, 90)
	vortex.mesh = q
	vortex_mat = ShaderMaterial.new()
	vortex_mat.shader = _shader(VORTEX)
	vortex.material_override = vortex_mat
	vortex.position = Vector3(-8, 14, -120)
	vortex.rotation = Vector3(deg_to_rad(-62), deg_to_rad(8), 0)
	world.add_child(vortex)
	# cards that will pour out of it
	var back: Texture2D = load("res://assets/cards/back.png")
	for i in 36:
		var id: String = HERO[i % HERO.size()]
		var n = Node3D.new()
		var front = MeshInstance3D.new()
		var qm = QuadMesh.new()
		qm.size = Vector2(1.65, 2.31)
		front.mesh = qm
		front.material_override = _card_mat(load("res://assets/cards/%s.png" % id))
		n.add_child(front)
		var bk = MeshInstance3D.new()
		bk.mesh = qm
		bk.material_override = _card_mat(back)
		bk.rotation.y = PI
		n.add_child(bk)
		n.visible = false
		world.add_child(n)
		cards.append({"n": n, "t0": 9.0 + i * 0.16 + randf() * 0.1, "a": randf() * TAU, "spin": randf_range(-2.0, 2.0), "side": randf_range(-1, 1), "hero": i < HERO.size()})

func _card_mat(tex: Texture2D) -> StandardMaterial3D:
	var m = StandardMaterial3D.new()
	m.albedo_texture = tex
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	m.alpha_scissor_threshold = 0.5
	return m

func _sphere(r: float, sh: Shader) -> MeshInstance3D:
	var mi = MeshInstance3D.new()
	var s = SphereMesh.new()
	s.radius = r
	s.height = r * 2
	s.radial_segments = 96
	s.rings = 48
	mi.mesh = s
	if sh:
		var m = ShaderMaterial.new()
		m.shader = sh
		mi.material_override = m
	return mi

func _shader(code: String) -> Shader:
	var s = Shader.new()
	s.code = code
	return s

# ---------------------------------------------------------------- 2D
func _build_ui() -> void:
	layer = CanvasLayer.new()
	layer.layer = 20
	add_child(layer)
	black = ColorRect.new()
	black.color = Color.BLACK
	black.set_anchors_preset(Control.PRESET_FULL_RECT)
	black.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(black)
	# studio logo
	studio = Control.new()
	studio.set_anchors_preset(Control.PRESET_FULL_RECT)
	studio.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(studio)
	s_glow = TextureRect.new()
	s_glow.texture = _radial(Color(1.0, 0.72, 0.35))
	s_glow.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	s_glow.set_anchors_preset(Control.PRESET_CENTER)
	s_glow.custom_minimum_size = Vector2(1100, 1100)
	s_glow.position = Vector2(-550, -600)
	s_glow.modulate.a = 0.0
	studio.add_child(s_glow)
	dust = CPUParticles2D.new()
	dust.amount = 70
	dust.lifetime = 7.0
	dust.preprocess = 4.0
	dust.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	dust.emission_rect_extents = Vector2(900, 500)
	dust.gravity = Vector2(0, -6)
	dust.initial_velocity_min = 4
	dust.initial_velocity_max = 14
	dust.spread = 180
	dust.scale_amount_min = 1.0
	dust.scale_amount_max = 3.2
	dust.color = Color(1.0, 0.82, 0.5, 0.55)
	var ramp = Gradient.new()
	ramp.set_color(0, Color(1, 1, 1, 0))
	ramp.add_point(0.3, Color(1, 1, 1, 1))
	ramp.set_color(ramp.get_point_count() - 1, Color(1, 1, 1, 0))
	dust.color_ramp = ramp
	studio.add_child(dust)
	s_logo = TextureRect.new()
	s_logo.texture = load("res://assets/logo-uchihadam.png")
	s_logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	s_logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	s_logo.set_anchors_preset(Control.PRESET_CENTER)
	s_logo.size = Vector2(560, 433)
	s_logo.position = Vector2(-280, -270)
	s_logo.pivot_offset = s_logo.size * 0.5
	var lm = ShaderMaterial.new()
	lm.shader = _shader(SHEEN)
	s_logo.material = lm
	s_logo.modulate.a = 0.0
	studio.add_child(s_logo)
	s_sub = Label.new()
	s_sub.text = "apresenta"
	s_sub.add_theme_font_override("font", _font("res://assets/fonts/Figtree.ttf", 400, 10))
	s_sub.add_theme_font_size_override("font_size", 30)
	s_sub.add_theme_color_override("font_color", Color(0.9, 0.85, 0.78))
	s_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	s_sub.set_anchors_preset(Control.PRESET_CENTER)
	s_sub.size = Vector2(600, 50)
	s_sub.position = Vector2(-300, 186)
	s_sub.visible_ratio = 0.0
	studio.add_child(s_sub)
	# captions of the cinematic
	caption = _caption(84, f_syne, Color(1.0, 0.88, 0.6), 0.40)
	caption2 = _caption(38, f_fig, Color(0.92, 0.9, 1.0), 0.52)
	# the game logo
	title_root = Control.new()
	title_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	title_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	title_root.visible = false
	layer.add_child(title_root)
	var vig = TextureRect.new()
	vig.texture = _radial(Color(0.02, 0.0, 0.05))
	vig.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	vig.anchor_left = -0.1
	vig.anchor_right = 1.1
	vig.anchor_top = -0.25
	vig.anchor_bottom = 1.15
	vig.modulate = Color(1, 1, 1, 1.6)
	vig.mouse_filter = Control.MOUSE_FILTER_IGNORE
	title_root.add_child(vig)
	t_logo = TextureRect.new()
	t_logo.texture = load("res://assets/logo-vortice.png")
	t_logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t_logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t_logo.anchor_left = 0.1
	t_logo.anchor_right = 0.9
	t_logo.anchor_top = 0.16
	t_logo.anchor_bottom = 0.72
	t_logo.material = ShaderMaterial.new()
	t_logo.material.shader = _shader(SHEEN)
	title_root.add_child(t_logo)
	t_hint = Label.new()
	t_hint.text = "toque para começar"
	t_hint.add_theme_font_override("font", _font("res://assets/fonts/Figtree.ttf", 500, 6))
	t_hint.add_theme_font_size_override("font_size", 30)
	t_hint.add_theme_color_override("font_color", Color(0.95, 0.9, 1.0))
	t_hint.add_theme_constant_override("outline_size", 8)
	t_hint.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	t_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t_hint.anchor_left = 0.0
	t_hint.anchor_right = 1.0
	t_hint.anchor_top = 0.82
	t_hint.anchor_bottom = 0.82
	t_hint.modulate.a = 0.0
	title_root.add_child(t_hint)
	flash = ColorRect.new()
	flash.color = Color(1, 0.96, 0.9, 0)
	flash.set_anchors_preset(Control.PRESET_FULL_RECT)
	flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(flash)

func _caption(size: int, font: Font, col: Color, y: float) -> Label:
	var l = Label.new()
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_constant_override("outline_size", 14)
	l.add_theme_color_override("font_outline_color", Color(0.02, 0.0, 0.05, 0.75))
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.anchor_left = 0.08
	l.anchor_right = 0.92
	l.anchor_top = y
	l.anchor_bottom = y
	l.modulate.a = 0.0
	layer.add_child(l)
	return l

func _radial(col: Color) -> Texture2D:
	var g = Gradient.new()
	g.set_color(0, Color(col, 0.55))
	g.add_point(0.35, Color(col, 0.16))
	g.set_color(g.get_point_count() - 1, Color(col, 0.0))
	var gt = GradientTexture2D.new()
	gt.gradient = g
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.5, 0.5)
	gt.fill_to = Vector2(1.0, 0.5)
	gt.width = 512
	gt.height = 512
	return gt

# ---------------------------------------------------------------- timeline
func _wait(sec: float) -> bool:
	var e = 0.0
	while e < sec:
		if skip_req:
			return false
		await get_tree().process_frame
		e += get_process_delta_time()
	return true

func _say(a: String, b: String, hold: float) -> void:
	caption.text = a
	caption2.text = b
	var tw = create_tween().set_parallel(true)
	tw.tween_property(caption, "modulate:a", 1.0, 1.0)
	tw.tween_property(caption2, "modulate:a", 1.0, 1.0).set_delay(0.5)
	tw.chain().tween_interval(hold)
	tw.chain().tween_property(caption, "modulate:a", 0.0, 0.8)
	tw.parallel().tween_property(caption2, "modulate:a", 0.0, 0.8)

func _run() -> void:
	# ---- 1 · studio: a warm light slowly reveals the logo, a sheen sweeps across it
	G.sfx.play("studio", -3.0, 0.0)
	var tw = create_tween().set_parallel(true)
	tw.tween_property(s_glow, "modulate:a", 1.0, 2.6).set_trans(Tween.TRANS_SINE)
	tw.tween_property(s_logo, "modulate:a", 1.0, 2.4).set_delay(0.5).set_trans(Tween.TRANS_SINE)
	s_logo.scale = Vector2.ONE * 0.94
	tw.tween_property(s_logo, "scale", Vector2.ONE, 6.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tw.tween_method(func(v): s_logo.material.set_shader_parameter("sweep", v), -0.4, 1.4, 1.6).set_delay(2.4).set_trans(Tween.TRANS_SINE)
	tw.tween_property(s_sub, "visible_ratio", 1.0, 1.2).set_delay(3.0)
	if not await _wait(6.6):
		return _to_title(true)
	var out = create_tween()
	out.tween_property(studio, "modulate:a", 0.0, 1.3).set_trans(Tween.TRANS_SINE)
	if not await _wait(1.6):
		return _to_title(true)
	studio.visible = false
	# ---- 2 · cinematic over Auren
	phase = "cine"
	t = 0.0
	cam.current = true
	G.sfx.play("cine", -2.0, 0.0)
	var fb = create_tween()
	fb.tween_property(black, "color:a", 0.0, 2.2).set_trans(Tween.TRANS_SINE)
	if not await _wait(1.6):
		return _to_title(true)
	_say("Auren", "um mundo, seis povos", 2.6)
	if not await _wait(5.4):
		return _to_title(true)
	_say("O Vórtice", "há mil anos, ele espalhou as cartas pelo planeta", 2.6)
	if not await _wait(5.6):
		return _to_title(true)
	_say("", "quem domina as cartas... domina o destino", 2.2)
	if not await _wait(4.2):
		return _to_title(true)
	_to_title(false)

## The title hit: a flash, the Vórtice logo over the spiral, and the invitation to start.
func _to_title(skipped: bool) -> void:
	if phase == "title":
		return
	phase = "title"
	skip_req = false
	studio.visible = false
	cam.current = true
	if t < 15.0:
		t = 15.0
	caption.modulate.a = 0.0
	caption2.modulate.a = 0.0
	black.color.a = 0.0
	G.sfx.play("title_hit", -1.0, 0.0)
	flash.color.a = 1.0 if not skipped else 0.8
	create_tween().tween_property(flash, "color:a", 0.0, 1.1).set_trans(Tween.TRANS_SINE)
	title_root.visible = true
	t_logo.pivot_offset = t_logo.size * 0.5
	t_logo.scale = Vector2.ONE * 1.12
	t_logo.modulate.a = 0.0
	var tw = create_tween().set_parallel(true)
	tw.tween_property(t_logo, "scale", Vector2.ONE, 1.6).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw.tween_property(t_logo, "modulate:a", 1.0, 0.5)
	tw.tween_method(func(v): t_logo.material.set_shader_parameter("sweep", v), -0.4, 1.4, 1.4).set_delay(0.8)
	tw.tween_property(t_hint, "modulate:a", 1.0, 0.8).set_delay(1.6)
	await get_tree().create_timer(1.2).timeout
	phase = "wait"

func _input(e: InputEvent) -> void:
	var pressed = (e is InputEventKey or e is InputEventMouseButton or e is InputEventScreenTouch or e is InputEventJoypadButton) and e.is_pressed()
	if not pressed or finished:
		return
	get_viewport().set_input_as_handled()
	if phase in ["studio", "cine"]:
		skip_req = true
		_to_title(true)
	elif phase == "wait":
		_finish()

func _finish() -> void:
	if finished:
		return
	finished = true
	var tw = create_tween()
	tw.tween_property(black, "color:a", 1.0, 0.6)
	await tw.finished
	done.emit()

func _process(delta: float) -> void:
	if phase == "studio":
		return
	t += delta
	# camera: a slow drift toward Auren, then a turn to face the Vórtice as the cards pour out
	var k = clamp(t / 16.0, 0.0, 1.0)
	var e = k * k * (3.0 - 2.0 * k)
	var pos = Vector3(lerp(-6.0, 4.0, e), lerp(6.0, 2.0, e), lerp(40.0, -10.0, e))
	var look = Vector3(lerp(30.0, -6.0, e), lerp(-20.0, 10.0, e), -140.0)
	cam.position = pos + Vector3(sin(t * 0.4) * 0.3, sin(t * 0.33) * 0.2, 0)
	cam.look_at(world.global_position + look, Vector3.UP)
	cam.rotate_object_local(Vector3.FORWARD, sin(t * 0.2) * 0.03)
	planet.rotation.y = t * 0.012
	var vi = clamp((t - 5.5) / 3.5, 0.0, 1.0)
	vortex_mat.set_shader_parameter("intensity", vi * (1.0 + 0.15 * sin(t * 2.3)))
	vortex.rotation.z = -t * 0.06
	if phase == "wait":
		var p = 0.75 + 0.25 * sin(Time.get_ticks_msec() / 500.0)
		t_hint.modulate.a = p
	# cards spiral out of the Vórtice and sweep past the camera
	var vc: Vector3 = vortex.position
	for c in cards:
		var u = (t - c.t0) / 6.0
		if u <= 0.0 or u >= 1.0:
			c.n.visible = false
			continue
		c.n.visible = true
		var a = c.a + u * 5.0
		var r = 2.0 + u * 26.0
		var spiral = vc + Vector3(cos(a) * r, sin(a) * r * 0.6, 0)
		var target = cam.position + Vector3(c.side * 7.0, sin(c.a) * 3.0, -6.0)
		var p2 = spiral.lerp(target, pow(u, 2.2))
		if phase in ["title", "wait"] and u > 0.45:
			c.n.visible = false
			continue
		c.n.position = p2
		c.n.look_at(world.global_position + p2 * 2.0 - cam.position, Vector3.UP)
		c.n.rotate_object_local(Vector3.FORWARD, c.spin * u)
		c.n.rotate_object_local(Vector3.UP, sin(u * PI * 2.0 + c.a) * 0.5)
		var s = 0.4 + u * 1.2
		c.n.scale = Vector3.ONE * s

# ---------------------------------------------------------------- shaders
const PLANET := """
shader_type spatial;
render_mode unshaded;
uniform sampler2D albedo : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D fx : filter_linear_mipmap, repeat_enable;
uniform vec3 sun = vec3(-0.95, 0.3, -0.35);
void fragment() {
	vec3 col = texture(albedo, UV).rgb;
	float cl = texture(fx, UV + vec2(TIME * 0.0015, 0.0)).r;
	float city = texture(fx, UV).g;
	col = mix(col, vec3(1.0, 0.97, 0.94), smoothstep(0.3, 0.85, cl) * 0.8);
	vec3 wn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float d = dot(wn, normalize(sun));
	float l = smoothstep(-0.12, 0.6, d);
	float night = 1.0 - smoothstep(-0.05, 0.2, d);
	float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	vec3 o = col * (0.02 + 1.2 * l);
	o += vec3(1.0, 0.66, 0.28) * city * night * (1.0 - cl) * 2.2;
	o += vec3(0.45, 0.55, 1.0) * fres * (0.12 + 1.2 * l);
	ALBEDO = o;
}
"""

const ATMO := """
shader_type spatial;
render_mode unshaded, blend_add, cull_back, depth_draw_never;
uniform vec3 sun = vec3(-0.95, 0.3, -0.35);
void fragment() {
	vec3 wn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float l = clamp(dot(wn, normalize(sun)) + 0.35, 0.0, 1.0);
	float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.2);
	ALBEDO = mix(vec3(0.35, 0.45, 1.0), vec3(1.0, 0.6, 0.35), pow(1.0 - l, 2.0) * 0.7) * pow(fres, 1.6) * l * 1.3;
}
"""

const MOON := """
shader_type spatial;
render_mode unshaded;
uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D tex : filter_linear_mipmap, repeat_enable;
uniform vec3 sun = vec3(-0.95, 0.3, -0.35);
void fragment() {
	float c = texture(tex, UV).r;
	vec3 wn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float l = clamp(dot(wn, normalize(sun)) * 1.1, 0.0, 1.0);
	ALBEDO = tint.rgb * c * (0.02 + l * 1.25);
}
"""

const VORTEX := """
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never;
uniform float intensity = 0.0;
void fragment() {
	vec2 uv = UV * 2.0 - 1.0;
	float r = length(uv);
	float a = atan(uv.y, uv.x);
	float arms = 0.5 + 0.5 * sin(a * 3.0 + log(r + 0.02) * 9.0 - TIME * 1.6);
	float fine = 0.5 + 0.5 * sin(a * 7.0 + log(r + 0.02) * 15.0 - TIME * 2.4);
	float core = exp(-r * 7.0);
	float fade = smoothstep(1.0, 0.45, r);
	vec3 col = mix(vec3(0.62, 0.40, 1.0), vec3(1.0, 0.80, 0.42), smoothstep(0.7, 0.05, r));
	float v = (pow(arms, 4.0) * 0.9 + pow(fine, 8.0) * 0.35) * fade + core * 3.0;
	ALBEDO = col * v * intensity;
}
"""

const SHEEN := """
shader_type canvas_item;
uniform float sweep = -1.0;
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float d = abs((UV.x + UV.y * 0.35) - sweep * 1.35);
	float s = smoothstep(0.12, 0.0, d) * c.a;
	COLOR = vec4(c.rgb + vec3(1.0, 0.95, 0.85) * s * 0.85, c.a) * COLOR;
}
"""

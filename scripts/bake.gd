extends Node
## Offline baker: renders a 3D portrait for every card without painted art, then composes all card faces.
## Run: godot --path . res://scenes/bake.tscn  (needs a GPU or lavapipe)
const Alien := preload("res://scripts/alien.gd")
const ART_W := 600
const ART_H := 800
const FACE_W := 512
const FACE_H := 716

const BG := {
	"dock": {"sky": ["#2a1a3a", "#ff9a50"], "ground": "#1a1418", "pieces": "pier", "accent": "#ffb060", "moons": 2},
	"city": {"sky": ["#1a1030", "#ff7a50"], "ground": "#201820", "pieces": "buildings", "accent": "#ffcf6a", "moons": 1},
	"market": {"sky": ["#3a2a20", "#f0c080"], "ground": "#3a2a1a", "pieces": "stalls", "accent": "#ff6a4a", "moons": 0},
	"neon": {"sky": ["#0a0618", "#40104a"], "ground": "#101018", "pieces": "buildings", "accent": "#ff3fb0", "moons": 0},
	"fogdock": {"sky": ["#101a2a", "#40506a"], "ground": "#141820", "pieces": "pier", "accent": "#e0d0a0", "moons": 1, "fog": 0.06},
	"prism": {"sky": ["#040a20", "#1a4a7a"], "ground": "#0a1a30", "pieces": "crystals", "accent": "#7ff0ff", "moons": 0},
	"crystal": {"sky": ["#200a30", "#5a2a7a"], "ground": "#1a1030", "pieces": "crystals", "accent": "#ff9ad8", "moons": 1},
	"beams": {"sky": ["#020818", "#0a2a5a"], "ground": "#0a1020", "pieces": "beams", "accent": "#a0e0ff", "moons": 0},
	"cave": {"sky": ["#000408", "#06202a"], "ground": "#061018", "pieces": "crystals", "accent": "#40d8ff", "moons": 0, "fog": 0.05},
	"icefield": {"sky": ["#6a8aa8", "#d8f0ff"], "ground": "#c0d8e8", "pieces": "pillars", "accent": "#ffffff", "moons": 2},
	"throne": {"sky": ["#1a0a04", "#6a3a10"], "ground": "#2a1404", "pieces": "hexwall", "accent": "#ffc040", "moons": 0},
	"mine": {"sky": ["#0a0604", "#2a1a0a"], "ground": "#2a1a10", "pieces": "rocks", "accent": "#40ffd0", "moons": 0, "fog": 0.04},
	"hive": {"sky": ["#1a0a02", "#5a2a08"], "ground": "#2a1408", "pieces": "hexwall", "accent": "#ff9a30", "moons": 0},
	"tunnel": {"sky": ["#040302", "#1a120a"], "ground": "#1a120a", "pieces": "rails", "accent": "#ffd090", "moons": 0, "fog": 0.05},
	"rail": {"sky": ["#2a1a0a", "#a06a2a"], "ground": "#3a2410", "pieces": "rails", "accent": "#ffc060", "moons": 1},
	"swamp": {"sky": ["#061a12", "#2a5a3a"], "ground": "#0a2a20", "pieces": "reeds", "accent": "#a0ff60", "moons": 1, "fog": 0.05, "water": true},
	"market2": {"sky": ["#1a0a1a", "#7a3a2a"], "ground": "#2a1a14", "pieces": "stalls", "accent": "#ffd080", "moons": 0},
	"fireflies": {"sky": ["#020a10", "#0a2a2a"], "ground": "#061a14", "pieces": "reeds", "accent": "#e0ff80", "moons": 1, "water": true},
	"bog_throne": {"sky": ["#0a1408", "#1a3a1a"], "ground": "#101a08", "pieces": "pillars", "accent": "#c0ff90", "moons": 0, "fog": 0.04, "water": true},
	"rain": {"sky": ["#1a2030", "#4a5a70"], "ground": "#1a2028", "pieces": "stalls", "accent": "#b0d0ff", "moons": 0, "water": true},
	"forge": {"sky": ["#1a0402", "#6a1a04"], "ground": "#1a0a06", "pieces": "lava", "accent": "#ffa040", "moons": 0},
	"ash": {"sky": ["#141014", "#3a2a2a"], "ground": "#2a2428", "pieces": "rocks", "accent": "#ff7040", "moons": 1, "fog": 0.05},
	"lava": {"sky": ["#2a0402", "#ff4a10"], "ground": "#140606", "pieces": "lava", "accent": "#ff6020", "moons": 2},
	"eruption": {"sky": ["#0a0204", "#a01a04"], "ground": "#100404", "pieces": "volcano", "accent": "#ff4010", "moons": 0},
	"basalt": {"sky": ["#2a1a1a", "#8a4a3a"], "ground": "#1a1414", "pieces": "pillars", "accent": "#ff9060", "moons": 1},
	"void": {"sky": ["#000002", "#0a0420"], "ground": "#000000", "pieces": "stars", "accent": "#d0a0ff", "moons": 0, "noground": true},
	"nebula": {"sky": ["#100420", "#a040a0"], "ground": "#000000", "pieces": "stars", "accent": "#ffd0ff", "moons": 1, "noground": true},
	"dream": {"sky": ["#0a1040", "#6a80d0"], "ground": "#203060", "pieces": "stars", "accent": "#a0c0ff", "moons": 2, "noground": true},
	"abyss": {"sky": ["#000004", "#100830"], "ground": "#020008", "pieces": "pillars", "accent": "#9060ff", "moons": 0, "fog": 0.05},
	"grid": {"sky": ["#04020a", "#20104a"], "ground": "#0a0418", "pieces": "grid", "accent": "#c0a0ff", "moons": 0},
}

var rng = RandomNumberGenerator.new()
var syne: FontVariation
var syne_b: FontVariation
var fig: FontVariation

func _ready() -> void:
	syne = _var("res://assets/fonts/Syne.ttf", 800)
	syne_b = _var("res://assets/fonts/Syne.ttf", 700)
	fig = _var("res://assets/fonts/Figtree.ttf", 600)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://assets/art"))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://assets/cards"))
	var only = ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			only = a.substr(7)
	for c in G.CARDS:
		if only != "" and not only.split(",").has(c.id):
			continue
		var painted = "res://assets/art/%s_raw.png" % c.id
		var art_path = "res://assets/art/%s.png" % c.id
		var img: Image
		if FileAccess.file_exists(art_path) and not OS.get_cmdline_user_args().has("--rerender") and not FileAccess.file_exists(painted):
			img = Image.load_from_file(ProjectSettings.globalize_path(art_path))
		elif FileAccess.file_exists(painted):
			img = Image.load_from_file(ProjectSettings.globalize_path(painted))
		else:
			img = await _provisional(c)
			print("[bake] arte provisória: ", c.id)
		img = _cover(img, FACE_W, FACE_H)
		img.save_png(ProjectSettings.globalize_path(art_path))
		var face: Image = await _compose(c, img)
		face.save_png(ProjectSettings.globalize_path("res://assets/cards/%s.png" % c.id))
		print("[bake] ", c.id)
	var back: Image = await _back()
	back.save_png(ProjectSettings.globalize_path("res://assets/cards/back.png"))
	print("[bake] done")
	get_tree().quit()

func _var(path: String, w: int) -> FontVariation:
	var f = FontVariation.new()
	f.base_font = load(path)
	f.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): w}
	return f

func _cover(img: Image, w: int, h: int) -> Image:
	var s: float = max(float(w) / img.get_width(), float(h) / img.get_height())
	var nw = int(ceil(img.get_width() * s))
	var nh = int(ceil(img.get_height() * s))
	img.resize(nw, nh, Image.INTERPOLATE_LANCZOS)
	return img.get_region(Rect2i((nw - w) / 2, (nh - h) / 2, w, h))

# ---------------- 3D portrait ----------------
func _m(c: Color, emit := 0.0, rough := 0.6, metal := 0.0) -> StandardMaterial3D:
	var m = StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	m.metallic = metal
	if emit > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = emit
	return m

func _add(root: Node3D, mesh: Mesh, m: Material, pos: Vector3, rot := Vector3.ZERO, scl := Vector3.ONE) -> MeshInstance3D:
	var mi = MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = m
	mi.position = pos
	mi.rotation = rot
	mi.scale = scl
	root.add_child(mi)
	return mi

func _render_art(c: Dictionary) -> Image:
	rng.seed = hash(c.id)
	var vp = SubViewport.new()
	vp.size = Vector2i(ART_W, ART_H)
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var root = Node3D.new()
	vp.add_child(root)
	var b: Dictionary = BG[c.bg]
	var acc = Color(b.accent)
	# environment: painted sky gradient, glow and depth fog
	var env = Environment.new()
	var sky = Sky.new()
	var sm = ProceduralSkyMaterial.new()
	sm.sky_top_color = Color(b.sky[0])
	sm.sky_horizon_color = Color(b.sky[1])
	sm.ground_horizon_color = Color(b.sky[1]).darkened(0.3)
	sm.ground_bottom_color = Color(b.ground)
	sm.sun_angle_max = 0.0
	sky.sky_material = sm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.7
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.2
	env.glow_enabled = true
	env.glow_intensity = 0.9
	env.glow_bloom = 0.08
	env.glow_hdr_threshold = 0.9
	env.fog_enabled = true
	env.fog_light_color = Color(b.sky[1]).darkened(0.2)
	env.fog_density = b.get("fog", 0.02)
	env.fog_aerial_perspective = 0.5
	env.ssao_enabled = true
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.15
	env.adjustment_contrast = 1.08
	var we = WorldEnvironment.new()
	we.environment = env
	root.add_child(we)
	if not b.get("noground", false):
		var pm = PlaneMesh.new()
		pm.size = Vector2(60, 60)
		var gm = _m(Color(b.ground), 0.0, 0.12 if b.get("water", false) else 0.8, 0.5 if b.get("water", false) else 0.0)
		_add(root, pm, gm, Vector3.ZERO)
	_pieces(root, b, acc)
	for i in int(b.get("moons", 0)):
		var s = SphereMesh.new()
		s.radius = 1.6 - i * 0.7
		s.height = s.radius * 2.0
		_add(root, s, _m(Color("#f6e0c0").lerp(acc, 0.25), 1.6), Vector3(-6 + i * 13, 9 + i * 2.5, -30))
	# the character
	var al = Alien.new()
	root.add_child(al)
	al.build(c, false)
	al.rotation.y = rng.randf_range(-0.45, 0.45)
	var pose: Array = c.pose
	al.pose(pose[0], pose[1])
	if c.s == "nhu":
		al.model.position.y = 0.25
	# lights: key from the front side, coloured rim from behind, fill from the accent
	var key = DirectionalLight3D.new()
	key.light_color = Color(c.key)
	key.light_energy = 1.6
	key.rotation_degrees = Vector3(-35, rng.randf_range(20, 50) * (1 if rng.randf() < 0.5 else -1), 0)
	key.shadow_enabled = true
	root.add_child(key)
	var rim = OmniLight3D.new()
	rim.light_color = G.SP[c.s].c
	rim.light_energy = 6.0
	rim.omni_range = 6.0
	rim.position = Vector3(rng.randf_range(-1.2, 1.2), 2.4, -1.6)
	root.add_child(rim)
	var fill = OmniLight3D.new()
	fill.light_color = acc
	fill.light_energy = 1.8
	fill.omni_range = 7.0
	fill.position = Vector3(rng.randf_range(-2, 2), 0.6, 2.5)
	root.add_child(fill)
	# camera framing
	var sc: float = c.get("scale", 1.0)
	var cam = Camera3D.new()
	cam.fov = 34
	root.add_child(cam)
	var look = Vector3(0, 1.25 * sc, 0)
	var pos = Vector3(0.4, 1.4 * sc, 3.2 * sc)
	match c.cam:
		"close":
			look = Vector3(0, 1.62 * sc, 0)
			pos = Vector3(0.25, 1.68 * sc, 1.25 * sc)
		"mid":
			look = Vector3(0, 1.3 * sc, 0)
			pos = Vector3(0.5, 1.45 * sc, 2.4 * sc)
		"full":
			look = Vector3(0, 0.95 * sc, 0)
			pos = Vector3(0.6, 1.2 * sc, 4.1 * sc)
		"low":
			look = Vector3(0, 1.35 * sc, 0)
			pos = Vector3(0.7, 0.35, 3.0 * sc)
		"high":
			look = Vector3(0, 0.6 * sc, 0)
			pos = Vector3(0.4, 2.4 * sc, 2.4 * sc)
	if c.s == "nhu":
		look.y += 0.2
	cam.position = pos
	cam.look_at(look, Vector3.UP)
	cam.current = true
	for i in 6:
		await RenderingServer.frame_post_draw
	var img = vp.get_texture().get_image()
	vp.queue_free()
	return img

func _pieces(root: Node3D, b: Dictionary, acc: Color) -> void:
	match b.pieces:
		"crystals":
			for i in 22:
				var cm = CylinderMesh.new()
				cm.radial_segments = 6
				cm.top_radius = 0.0
				cm.bottom_radius = rng.randf_range(0.15, 0.5)
				cm.height = rng.randf_range(1.0, 4.5)
				var x = rng.randf_range(-7, 7)
				var z = rng.randf_range(-12, -1.5)
				_add(root, cm, _m(acc.lerp(Color.WHITE, rng.randf() * 0.4), rng.randf_range(0.8, 3.0), 0.1, 0.5), Vector3(x, cm.height * 0.4, z), Vector3(rng.randf_range(-0.3, 0.3), 0, rng.randf_range(-0.3, 0.3)))
		"beams":
			for i in 9:
				var bm = BoxMesh.new()
				bm.size = Vector3(0.08, 18, 0.08)
				_add(root, bm, _m(acc, 4.0), Vector3(rng.randf_range(-6, 6), 6, rng.randf_range(-12, -3)), Vector3(0, 0, rng.randf_range(-0.6, 0.6)))
			for i in 10:
				var cm2 = CylinderMesh.new()
				cm2.radial_segments = 3
				cm2.top_radius = 0.0
				cm2.bottom_radius = 0.3
				cm2.height = 0.6
				_add(root, cm2, _m(acc.lightened(0.3), 2.0, 0.1, 0.5), Vector3(rng.randf_range(-4, 4), rng.randf_range(1.5, 4.5), rng.randf_range(-6, -2)), Vector3(rng.randf() * 3, rng.randf() * 3, 0))
		"hexwall":
			for row in 9:
				for col in 13:
					var cm3 = CylinderMesh.new()
					cm3.radial_segments = 6
					cm3.top_radius = 0.55
					cm3.bottom_radius = 0.55
					cm3.height = 0.4
					var lit = rng.randf() < 0.35
					_add(root, cm3, _m(acc if lit else Color(b.ground).lightened(0.15), 2.5 if lit else 0.0, 0.5), Vector3((col - 6) * 0.98 + (row % 2) * 0.49, row * 0.85 + 0.4, -4.5 - rng.randf() * 0.2), Vector3(PI / 2, 0, 0))
		"reeds":
			for i in 60:
				var cm4 = CylinderMesh.new()
				cm4.top_radius = 0.01
				cm4.bottom_radius = 0.03
				cm4.height = rng.randf_range(0.8, 2.6)
				_add(root, cm4, _m(Color(b.ground).lightened(0.25)), Vector3(rng.randf_range(-6, 6), cm4.height * 0.5, rng.randf_range(-9, -1.5)), Vector3(rng.randf_range(-0.2, 0.2), 0, rng.randf_range(-0.2, 0.2)))
			for i in 40:
				var s = SphereMesh.new()
				s.radius = 0.03
				s.height = 0.06
				_add(root, s, _m(acc, 8.0), Vector3(rng.randf_range(-5, 5), rng.randf_range(0.4, 3.0), rng.randf_range(-7, 1)))
		"buildings":
			for i in 16:
				var bm2 = BoxMesh.new()
				bm2.size = Vector3(rng.randf_range(1.2, 3), rng.randf_range(3, 12), 1.5)
				var bx = (i - 8) * 1.9 + rng.randf_range(-0.3, 0.3)
				_add(root, bm2, _m(Color(b.ground).lightened(0.1), 0.0, 0.7), Vector3(bx, bm2.size.y * 0.5, -9 - rng.randf() * 4))
				for w in 8:
					var wm = BoxMesh.new()
					wm.size = Vector3(0.22, 0.3, 0.05)
					_add(root, wm, _m(acc if rng.randf() < 0.7 else Color("#80e0ff"), 3.0), Vector3(bx + rng.randf_range(-bm2.size.x * 0.4, bm2.size.x * 0.4), rng.randf_range(0.6, bm2.size.y - 0.5), -8.2 - rng.randf() * 0.1))
		"stalls":
			for i in 6:
				var x2 = (i - 2.5) * 2.4
				var bm3 = BoxMesh.new()
				bm3.size = Vector3(2.0, 1.0, 1.0)
				_add(root, bm3, _m(Color(b.ground).lightened(0.2)), Vector3(x2, 0.5, -5.5))
				var aw = BoxMesh.new()
				aw.size = Vector3(2.2, 0.08, 1.4)
				_add(root, aw, _m(Color.from_hsv(rng.randf(), 0.7, 0.8)), Vector3(x2, 2.1, -5.3), Vector3(0.25, 0, 0))
			for i in 24:
				var s2 = SphereMesh.new()
				s2.radius = 0.06
				s2.height = 0.12
				_add(root, s2, _m(acc, 6.0), Vector3((i - 12) * 0.6, 2.8 + sin(i * 0.8) * 0.2, -4.8))
		"pier":
			var water = PlaneMesh.new()
			water.size = Vector2(60, 40)
			_add(root, water, _m(Color(b.sky[1]).darkened(0.6), 0.0, 0.05, 0.6), Vector3(0, 0.02, -22))
			for i in 7:
				var bm4 = BoxMesh.new()
				bm4.size = Vector3(0.25, 2.5, 0.25)
				_add(root, bm4, _m(Color("#3a2a20")), Vector3((i - 3) * 1.6, 0.6, -3.5))
			for i in 3:
				var ship = BoxMesh.new()
				ship.size = Vector3(4, 1.2, 1.4)
				_add(root, ship, _m(Color("#2a2030"), 0.0, 0.4, 0.6), Vector3(-6 + i * 6, 1.4 + i * 0.8, -14 - i * 3), Vector3(0, 0.2, 0.05))
				var l = SphereMesh.new()
				l.radius = 0.12
				l.height = 0.24
				_add(root, l, _m(acc, 8.0), Vector3(-6 + i * 6 + 1.8, 1.6 + i * 0.8, -13.3 - i * 3))
		"rocks":
			for i in 20:
				var s3 = SphereMesh.new()
				s3.radius = rng.randf_range(0.5, 1.8)
				s3.height = s3.radius * 1.6
				_add(root, s3, _m(Color(b.ground).lightened(0.12), 0.0, 0.9), Vector3(rng.randf_range(-7, 7), s3.radius * 0.3, rng.randf_range(-10, -2)))
			for i in 14:
				var cm5 = CylinderMesh.new()
				cm5.radial_segments = 5
				cm5.top_radius = 0.0
				cm5.bottom_radius = 0.12
				cm5.height = 0.5
				_add(root, cm5, _m(acc, 4.0), Vector3(rng.randf_range(-5, 5), rng.randf_range(0.1, 2.0), rng.randf_range(-7, -2)), Vector3(rng.randf(), 0, rng.randf()))
		"rails":
			for i in 2:
				var bm5 = BoxMesh.new()
				bm5.size = Vector3(0.08, 0.08, 30)
				_add(root, bm5, _m(Color("#8a8a90"), 0.0, 0.3, 1.0), Vector3(-0.6 + i * 1.2 + 2.5, 0.05, -12))
			for i in 8:
				var arch = TorusMesh.new()
				arch.inner_radius = 2.6
				arch.outer_radius = 2.9
				_add(root, arch, _m(Color(b.ground).lightened(0.2)), Vector3(2.5, 0, -2 - i * 3), Vector3(0, 0, 0))
				var lamp = SphereMesh.new()
				lamp.radius = 0.08
				lamp.height = 0.16
				_add(root, lamp, _m(acc, 8.0), Vector3(2.5, 2.7, -2 - i * 3))
		"lava":
			for i in 7:
				var bm6 = BoxMesh.new()
				bm6.size = Vector3(rng.randf_range(0.4, 1.2), 0.05, 30)
				_add(root, bm6, _m(Color("#ff6a10"), 5.0), Vector3(rng.randf_range(-8, 8), 0.03, -14), Vector3(0, rng.randf_range(-0.4, 0.4), 0))
			for i in 8:
				var cm6 = CylinderMesh.new()
				cm6.radial_segments = 6
				cm6.top_radius = rng.randf_range(0.1, 0.4)
				cm6.bottom_radius = 0.8
				cm6.height = rng.randf_range(2, 6)
				_add(root, cm6, _m(Color("#1a0c0a"), 0.0, 0.9), Vector3(rng.randf_range(-8, 8), cm6.height * 0.5, rng.randf_range(-12, -4)))
			_embers(root, acc)
		"volcano":
			var cm7 = CylinderMesh.new()
			cm7.top_radius = 1.5
			cm7.bottom_radius = 12
			cm7.height = 9
			_add(root, cm7, _m(Color("#140606"), 0.0, 0.9), Vector3(2, 4.5, -24))
			var bm7 = BoxMesh.new()
			bm7.size = Vector3(0.6, 9, 0.6)
			_add(root, bm7, _m(Color("#ff5a10"), 6.0), Vector3(2.5, 4.5, -19), Vector3(0, 0, 0.3))
			_embers(root, acc)
		"pillars":
			for i in 8:
				var cm8 = CylinderMesh.new()
				cm8.radial_segments = 6
				cm8.top_radius = 0.5
				cm8.bottom_radius = 0.5
				cm8.height = rng.randf_range(2, 7)
				var x3 = (i - 3.5) * 2.0
				_add(root, cm8, _m(Color(b.ground).lightened(0.18), 0.0, 0.7), Vector3(x3, cm8.height * 0.5, -6 - rng.randf() * 3))
				var cap = CylinderMesh.new()
				cap.radial_segments = 6
				cap.top_radius = 0.52
				cap.bottom_radius = 0.52
				cap.height = 0.06
				_add(root, cap, _m(acc, 3.0), Vector3(x3, cm8.height * 0.75, -6.0))
		"stars":
			for i in 160:
				var s4 = SphereMesh.new()
				s4.radius = rng.randf_range(0.02, 0.08)
				s4.height = s4.radius * 2.0
				_add(root, s4, _m(acc.lerp(Color.WHITE, rng.randf()), rng.randf_range(3, 10)), Vector3(rng.randf_range(-14, 14), rng.randf_range(-4, 12), rng.randf_range(-20, -4)))
			for i in 3:
				var tm = TorusMesh.new()
				tm.inner_radius = 2.0 + i * 1.3
				tm.outer_radius = 2.05 + i * 1.3
				_add(root, tm, _m(acc, 1.5), Vector3(0, 1.4, -2.5), Vector3(PI / 2 - 0.3, 0, 0))
		"grid":
			for i in 21:
				var bm8 = BoxMesh.new()
				bm8.size = Vector3(0.03, 0.01, 40)
				_add(root, bm8, _m(acc, 3.0), Vector3((i - 10) * 1.0, 0.01, -18))
				var bm9 = BoxMesh.new()
				bm9.size = Vector3(40, 0.01, 0.03)
				_add(root, bm9, _m(acc, 3.0), Vector3(0, 0.01, -i * 1.0 + 1))

func _embers(root: Node3D, acc: Color) -> void:
	for i in 50:
		var s = SphereMesh.new()
		s.radius = 0.02
		s.height = 0.04
		_add(root, s, _m(acc.lightened(0.2), 8.0), Vector3(rng.randf_range(-4, 4), rng.randf_range(0.2, 4), rng.randf_range(-6, 1)))

# ---------------- card face ----------------
const TYPE_COL := {"tatica": Color("#a05aff"), "artefato": Color("#f0b84a"), "local": Color("#4ad0a0")}
const TYPE_DARK := {"tatica": Color("#2a1050"), "artefato": Color("#4a3008"), "local": Color("#0a3a2a")}
const KW_ICON := {"veneno": "ven", "aura": "aur", "eclipse": "ecl", "espelho": "esp", "eco": "eco", "renascer": "eco",
	"derrubar": "der", "escudo": "esc", "guardiao": "esc", "protege": "esc", "bencao": "for", "forca": "for", "furia": "for",
	"iniciativa": "pri", "emboscada": "pri", "visao": "pri", "ressonancia": "aur", "vinculo": "dip", "enxame": "col",
	"roubo": "lad", "saque": "lad", "fortuna": "lad", "local_saque": "lad", "local_veneno": "ven", "local_forca": "for",
	"sacrificio": "brj", "tributo": "brj", "despertar": "aur", "tempo": "aur", "silencio": "ecl", "anula_reliquias": "ecl",
	"furtiva": "dip", "camuflagem": "dip", "disfarce": "dip", "tregua": "esc", "predador": "der", "contracaca": "der",
	"ponto_extra": "col", "vigia": "pri"}

## Provisional art for cards that have no painted art yet: the species (or type) colours, a soft sky and its glyph.
func _provisional(c: Dictionary) -> Image:
	var vp = SubViewport.new()
	vp.size = Vector2i(FACE_W, FACE_H)
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var col: Color = G.SP[c.s].c if c.s != "" else TYPE_COL[c.t]
	var dark: Color = G.SP[c.s].d if c.s != "" else TYPE_DARK[c.t]
	var r2 = RandomNumberGenerator.new()
	r2.seed = hash(c.id)
	var cv = Control.new()
	cv.size = Vector2(FACE_W, FACE_H)
	vp.add_child(cv)
	cv.draw.connect(func():
		for i in FACE_H / 4:
			var t = float(i) / (FACE_H / 4.0)
			cv.draw_rect(Rect2(0, i * 4, FACE_W, 4), dark.darkened(0.55).lerp(col.darkened(0.25), pow(t, 1.6)))
		for i in 60:
			var p = Vector2(r2.randf() * FACE_W, r2.randf() * FACE_H * 0.6)
			cv.draw_circle(p, r2.randf_range(0.8, 2.4), Color(1, 1, 1, r2.randf_range(0.2, 0.8)))
		var mc = Vector2(FACE_W * 0.5, FACE_H * 0.47)
		for i in 10:
			cv.draw_circle(mc, 210 - i * 14, Color(col, 0.035 + i * 0.012))
		if c.s != "":
			_glyph(cv, c.s, mc, 120, Color(col.lightened(0.35), 0.9))
		else:
			_type_icon(cv, c.t, mc, 120, Color(col.lightened(0.35), 0.9))
		# ground silhouette
		var pts = PackedVector2Array([Vector2(0, FACE_H)])
		for k in 17:
			pts.append(Vector2(k * FACE_W / 16.0, FACE_H * 0.72 + sin(k * 1.3 + r2.randf() * 2.0) * 22))
		pts.append(Vector2(FACE_W, FACE_H))
		cv.draw_colored_polygon(pts, dark.darkened(0.6)))
	for i in 3:
		await RenderingServer.frame_post_draw
	var img = vp.get_texture().get_image()
	vp.queue_free()
	return img

static func _type_icon(cv: Control, t: String, c: Vector2, r: float, col: Color) -> void:
	match t:
		"tatica":  # a lightning card: sudden, one-round effect
			cv.draw_colored_polygon(PackedVector2Array([c + Vector2(r * 0.15, -r), c + Vector2(-r * 0.55, r * 0.1), c + Vector2(-r * 0.05, r * 0.1), c + Vector2(-r * 0.2, r), c + Vector2(r * 0.55, -r * 0.15), c + Vector2(r * 0.05, -r * 0.15)]), col)
		"artefato":  # a cut gem: something that stays
			cv.draw_colored_polygon(PackedVector2Array([c + Vector2(-r * 0.8, -r * 0.3), c + Vector2(-r * 0.45, -r * 0.75), c + Vector2(r * 0.45, -r * 0.75), c + Vector2(r * 0.8, -r * 0.3), c + Vector2(0, r)]), col)
			cv.draw_line(c + Vector2(-r * 0.8, -r * 0.3), c + Vector2(r * 0.8, -r * 0.3), Color(0, 0, 0, 0.35), r * 0.06)
		"local":  # a mountain and a tower
			cv.draw_colored_polygon(PackedVector2Array([c + Vector2(-r, r * 0.7), c + Vector2(-r * 0.2, -r * 0.6), c + Vector2(r * 0.35, r * 0.1), c + Vector2(r * 0.6, -r * 0.2), c + Vector2(r, r * 0.7)]), col)
			cv.draw_rect(Rect2(c + Vector2(r * 0.45, -r * 0.95), Vector2(r * 0.25, r * 0.8)), col)

func _cost(cv: Control, p: Vector2, v: int, big := false) -> void:
	var r = 38.0 if big else 30.0
	var pts = PackedVector2Array([p + Vector2(0, -r), p + Vector2(r * 0.8, 0), p + Vector2(0, r), p + Vector2(-r * 0.8, 0)])
	cv.draw_colored_polygon(pts, Color("#0e3a5a"))
	var inner = PackedVector2Array()
	for q in pts:
		inner.append(p + (q - p) * 0.78)
	cv.draw_colored_polygon(inner, Color("#3fc8ff"))
	cv.draw_colored_polygon(PackedVector2Array([inner[0], inner[1], p]), Color("#9ff0ff"))
	pts.append(pts[0])
	cv.draw_polyline(pts, Color("#e6fbff"), 3.0, true)
	var fs = 44 if big else 36
	var w = syne.get_string_size(str(v), HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	cv.draw_string_outline(syne, p + Vector2(-w / 2.0, fs * 0.36), str(v), HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 8, Color("#062030"))
	cv.draw_string(syne, p + Vector2(-w / 2.0, fs * 0.36), str(v), HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1, 1, 1))

func _compose(c: Dictionary, art: Image) -> Image:
	var vp = SubViewport.new()
	vp.size = Vector2i(FACE_W, FACE_H)
	vp.transparent_bg = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var is_ser: bool = c.t == "ser"
	var col: Color = G.SP[c.s].c if is_ser else TYPE_COL[c.t]
	var dark: Color = G.SP[c.s].d if is_ser else TYPE_DARK[c.t]
	var kws: Array = c.kw
	var cv = Control.new()
	cv.size = Vector2(FACE_W, FACE_H)
	vp.add_child(cv)
	var tex = ImageTexture.create_from_image(art)
	cv.draw.connect(func():
		cv.draw_texture_rect(tex, Rect2(0, 0, FACE_W, FACE_H), false)
		for i in 60:
			cv.draw_rect(Rect2(0, i * 3, FACE_W, 3), Color(0, 0, 0, 0.55 * (1.0 - i / 60.0)))
		var lines = kws.size() if is_ser else 2
		var shade_h = 330 if lines >= 2 else (270 if lines == 1 else 200)
		for i in 110:
			var y = FACE_H - shade_h + i * shade_h / 110.0
			cv.draw_rect(Rect2(0, y, FACE_W, shade_h / 110.0 + 1), Color(0, 0, 0, 0.93 * pow(i / 110.0, 1.1)))
		if is_ser:
			# strength: the big number that fights
			var fs = 132 if c.f < 10 else 112
			cv.draw_string_outline(syne, Vector2(30, 140), str(c.f), HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 22, dark)
			cv.draw_string(syne, Vector2(30, 140), str(c.f), HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1, 1, 1))
			_cost(cv, Vector2(66, 196), c.c)
			# species badge and the two species it hunts
			var bc = Vector2(FACE_W - 64, 66)
			cv.draw_circle(bc, 40, dark)
			cv.draw_arc(bc, 40, 0, TAU, 48, col, 5, true)
			_glyph(cv, c.s, bc, 24, col)
			var hs: Array = G.hunts_list(c.s)
			cv.draw_colored_polygon(PackedVector2Array([bc + Vector2(-7, 46), bc + Vector2(7, 46), bc + Vector2(0, 56)]), col)
			for k in 2:
				var pc = bc + Vector2(-21 + k * 42, 80)
				var hsp: Dictionary = G.SP[hs[k]]
				cv.draw_circle(pc, 18, hsp.d)
				cv.draw_arc(pc, 18, 0, TAU, 32, hsp.c, 3, true)
				_glyph(cv, hs[k], pc, 10, hsp.c)
		else:
			_cost(cv, Vector2(62, 66), c.c, true)
			var bc2 = Vector2(FACE_W - 64, 66)
			cv.draw_circle(bc2, 40, dark)
			cv.draw_arc(bc2, 40, 0, TAU, 48, col, 5, true)
			_type_icon(cv, c.t, bc2, 26, col)
			# type ribbon
			var label: String = G.TYPES[c.t].to_upper()
			var lw = syne_b.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x
			var rb = Rect2(FACE_W / 2.0 - lw / 2.0 - 22, 40, lw + 44, 44)
			cv.draw_rect(rb, dark)
			cv.draw_rect(rb, col, false, 3)
			cv.draw_string(syne_b, Vector2(rb.position.x + 22, 72), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, col.lightened(0.4))
		# name
		var name_y = FACE_H - (62 + 58 * lines)
		var ns = 44 if c.n.length() <= 14 else (38 if c.n.length() <= 18 else 32)
		cv.draw_string_outline(syne_b, Vector2(32, name_y), c.n, HORIZONTAL_ALIGNMENT_LEFT, FACE_W - 64, ns, 8, Color(0, 0, 0, 0.6))
		cv.draw_string(syne_b, Vector2(32, name_y), c.n, HORIZONTAL_ALIGNMENT_LEFT, FACE_W - 64, ns, Color(1, 1, 1))
		if is_ser:
			# keywords: round icon = works when played; square = works as a Relíquia
			for k in kws.size():
				var kw: String = kws[k]
				var kname: String = kw.split(":")[0]
				var relic: bool = G.KW.get(kname, {}).get("relic", false)
				var y = FACE_H - 58 - 58 * (kws.size() - 1 - k)
				var ic = Vector2(56, y - 4)
				if relic:
					cv.draw_rect(Rect2(ic - Vector2(24, 24), Vector2(48, 48)), Color("#2f5a9a"))
					cv.draw_rect(Rect2(ic - Vector2(24, 24), Vector2(48, 48)), Color("#9fc8ff"), false, 2)
				else:
					cv.draw_circle(ic, 24, Color("#6a3aa8"))
					cv.draw_arc(ic, 24, 0, TAU, 32, Color("#d8b8ff"), 2, true)
				_ab_icon(cv, KW_ICON.get(kname, "aur"), ic, 13, Color(1, 1, 1))
				var nm: String = G.kw_name(kw)
				var tx: String = G.kw_text(kw)
				var nfs = 28
				var tfs = 26
				var avail = FACE_W - 96 - 52
				while nfs > 18 and syne_b.get_string_size(nm + "  ", HORIZONTAL_ALIGNMENT_LEFT, -1, nfs).x + fig.get_string_size(tx, HORIZONTAL_ALIGNMENT_LEFT, -1, tfs).x > avail:
					nfs -= 1
					tfs -= 1
				var nw = syne_b.get_string_size(nm + "  ", HORIZONTAL_ALIGNMENT_LEFT, -1, nfs).x
				cv.draw_string(syne_b, Vector2(94, y + 6), nm, HORIZONTAL_ALIGNMENT_LEFT, -1, nfs, Color("#ffd98a") if not relic else Color("#a8d4ff"))
				cv.draw_string(fig, Vector2(94 + nw, y + 6), tx, HORIZONTAL_ALIGNMENT_LEFT, -1, tfs, Color("#f2ecfa"))
		else:
			# support cards: their rule in plain words, up to two lines
			var txt: String = c.get("txt", "")
			var tfs2 = 30
			cv.draw_multiline_string(fig, Vector2(34, FACE_H - 112), txt, HORIZONTAL_ALIGNMENT_LEFT, FACE_W - 96, tfs2, 2, Color("#f2ecfa"))
		# rarity gem
		var rc = {"C": Color("#9a92a8"), "I": Color("#d0daf0"), "R": Color("#f0c35a"), "L": Color("#ff8de0")}[c.r]
		var gp = Vector2(FACE_W - 40, FACE_H - 40)
		cv.draw_colored_polygon(PackedVector2Array([gp + Vector2(0, -14), gp + Vector2(11, 0), gp + Vector2(0, 14), gp + Vector2(-11, 0)]), rc)
		_frame(cv, c, col))

	for i in 3:
		await RenderingServer.frame_post_draw
	var img = vp.get_texture().get_image()
	vp.queue_free()
	_round_corners(img, 30)
	return img

## The frame tells the rarity at a glance: Comum plain, Rara silver, Épica ornate gold, Lendária prismatic.
func _frame(cv: Control, c: Dictionary, col: Color) -> void:
	var r = Rect2(0, 0, FACE_W, FACE_H)
	match c.r:
		"C":
			cv.draw_rect(r.grow(-6), col, false, 12)
			cv.draw_rect(r.grow(-14), Color(0, 0, 0, 0.35), false, 3)
		"I":
			_metal(cv, 16, [Color("#5a6070"), Color("#f4f8ff"), Color("#9aa4b8"), Color("#e0e8f4"), Color("#4a5060")])
			cv.draw_rect(r.grow(-19), col, false, 3)
			for p in [Vector2(22, 22), Vector2(FACE_W - 22, 22), Vector2(22, FACE_H - 22), Vector2(FACE_W - 22, FACE_H - 22)]:
				_gem(cv, p, 9, Color("#f4f8ff"), Color("#6a7488"))
		"R":
			# soft golden glow inside the frame
			for i in 10:
				cv.draw_rect(r.grow(-22 - i * 3), Color(1.0, 0.8, 0.35, 0.09 - i * 0.008), false, 3)
			_metal(cv, 20, [Color("#6a3a08"), Color("#fff0a0"), Color("#d89a28"), Color("#ffe080"), Color("#7a4a0a")])
			cv.draw_rect(r.grow(-23), col, false, 3)
			for k in 4:
				var p = Vector2(32 if k % 2 == 0 else FACE_W - 32, 32 if k < 2 else FACE_H - 32)
				var sx = 1.0 if k % 2 == 0 else -1.0
				var sy = 1.0 if k < 2 else -1.0
				for a in 3:
					cv.draw_arc(p + Vector2(sx * 14, sy * 14), 18.0 + a * 9.0, 0, TAU, 32, Color(1.0, 0.85, 0.4, 0.55 - a * 0.15), 2.0, true)
				_gem(cv, p, 14, Color("#fff0a0"), Color("#a86a10"))
				_gem(cv, p, 6, col.lightened(0.3), col.darkened(0.4))
			for x in [FACE_W / 2.0]:
				_gem(cv, Vector2(x, 10), 9, Color("#fff0a0"), Color("#a86a10"))
				_gem(cv, Vector2(x, FACE_H - 10), 9, Color("#fff0a0"), Color("#a86a10"))
		"L":
			# holographic sheen bands across the art and starlight
			for k in 3:
				var x0 = -200 + k * 260
				cv.draw_colored_polygon(PackedVector2Array([Vector2(x0, FACE_H), Vector2(x0 + 70, FACE_H), Vector2(x0 + 70 + FACE_H * 0.6, 0), Vector2(x0 + FACE_H * 0.6, 0)]), Color(1, 1, 1, 0.05))
			var rng2 = RandomNumberGenerator.new()
			rng2.seed = hash(c.id)
			for i in 40:
				var p2 = Vector2(rng2.randf_range(30, FACE_W - 30), rng2.randf_range(30, FACE_H - 300))
				var rr = rng2.randf_range(1.5, 4.5)
				cv.draw_line(p2 - Vector2(rr * 2, 0), p2 + Vector2(rr * 2, 0), Color(1, 1, 1, 0.7), 1.2, true)
				cv.draw_line(p2 - Vector2(0, rr * 2), p2 + Vector2(0, rr * 2), Color(1, 1, 1, 0.7), 1.2, true)
				cv.draw_circle(p2, rr * 0.5, Color(1, 1, 1, 0.9))
			# prismatic frame: the colour runs around the card through the whole rainbow
			var w = 22
			var n = 120
			var per = 2.0 * (FACE_W + FACE_H)
			for i in n:
				var t0 = per * i / n
				var t1 = per * (i + 1) / n
				var hue = fmod(float(i) / n + 0.08, 1.0)
				var cc = Color.from_hsv(hue, 0.55, 1.0)
				_border_seg(cv, t0, t1, w, cc)
			cv.draw_rect(r.grow(-w), Color(1, 1, 1, 0.9), false, 2)
			cv.draw_rect(r.grow(-w - 4), Color(1.0, 0.55, 0.9, 0.8), false, 2)
			for p in [Vector2(30, 30), Vector2(FACE_W - 30, 30), Vector2(30, FACE_H - 30), Vector2(FACE_W - 30, FACE_H - 30)]:
				_star(cv, p, 22, Color(1, 1, 1))
				_star(cv, p, 12, Color("#ff8de0"))

func _metal(cv: Control, w: int, ramp: Array) -> void:
	# a bevelled metal band: colour changes across its width
	for i in w:
		var t = float(i) / (w - 1)
		var k = t * (ramp.size() - 1)
		var a = int(min(k, ramp.size() - 2))
		var cc: Color = ramp[a].lerp(ramp[a + 1], k - a)
		cv.draw_rect(Rect2(i + 0.5, i + 0.5, FACE_W - 2 * i - 1, FACE_H - 2 * i - 1), cc, false, 1.0)

func _gem(cv: Control, p: Vector2, r: float, light: Color, dark: Color) -> void:
	cv.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -r), p + Vector2(r, 0), p + Vector2(0, r), p + Vector2(-r, 0)]), dark)
	cv.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -r * 0.8), p + Vector2(r * 0.8, 0), p, p + Vector2(-r * 0.8, 0)]), light)

func _star(cv: Control, p: Vector2, r: float, col: Color) -> void:
	var pts = PackedVector2Array()
	for k in 8:
		var a = k * TAU / 8.0 - PI / 2
		var rr = r if k % 2 == 0 else r * 0.3
		pts.append(p + Vector2(cos(a), sin(a)) * rr)
	cv.draw_colored_polygon(pts, col)

## One piece of the border, from perimeter distance t0 to t1 (clockwise from the top-left corner).
func _border_seg(cv: Control, t0: float, t1: float, w: float, col: Color) -> void:
	var W = float(FACE_W)
	var H = float(FACE_H)
	var segs = [[0.0, W], [W, W + H], [W + H, 2 * W + H], [2 * W + H, 2 * W + 2 * H]]
	for i in 4:
		var a = max(t0, segs[i][0])
		var b = min(t1, segs[i][1])
		if b <= a:
			continue
		var u0 = a - segs[i][0]
		var u1 = b - segs[i][0]
		match i:
			0: cv.draw_rect(Rect2(u0, 0, u1 - u0 + 0.5, w), col)
			1: cv.draw_rect(Rect2(W - w, u0, w, u1 - u0 + 0.5), col)
			2: cv.draw_rect(Rect2(W - u1, H - w, u1 - u0 + 0.5, w), col)
			3: cv.draw_rect(Rect2(0, H - u1, w, u1 - u0 + 0.5), col)

func _round_corners(img: Image, r: int) -> void:
	img.convert(Image.FORMAT_RGBA8)
	var w = img.get_width()
	var h = img.get_height()
	for y in r:
		for x in r:
			var d = Vector2(r - x - 0.5, r - y - 0.5).length()
			if d > r:
				for p in [Vector2i(x, y), Vector2i(w - 1 - x, y), Vector2i(x, h - 1 - y), Vector2i(w - 1 - x, h - 1 - y)]:
					img.set_pixelv(p, Color(0, 0, 0, 0))

static func _glyph(cv: Control, s: String, c: Vector2, r: float, col: Color) -> void:
	match s:
		"hum":
			cv.draw_circle(c, r * 0.45, col)
			for i in 8:
				var a = i * TAU / 8.0
				cv.draw_line(c + Vector2(cos(a), sin(a)) * r * 0.62, c + Vector2(cos(a), sin(a)) * r * 0.95, col, 4.0, true)
		"vae":
			cv.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r), c + Vector2(r * 0.9, r * 0.75), c + Vector2(-r * 0.9, r * 0.75)]), col)
		"oss":
			var pts = PackedVector2Array()
			for i in 6:
				var a = i * TAU / 6.0 - PI / 2
				pts.append(c + Vector2(cos(a), sin(a)) * r)
			cv.draw_colored_polygon(pts, col)
		"mur":
			var pts2 = PackedVector2Array([c + Vector2(0, -r)])
			for i in 21:
				var a = -PI / 2 + 0.7 + i * (TAU - 1.4) / 20.0
				pts2.append(c + Vector2(cos(a) * r * 0.7, sin(a) * r * 0.7 + r * 0.2))
			cv.draw_colored_polygon(pts2, col)
		"pyr":
			cv.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r), c + Vector2(r * 0.55, -r * 0.1), c + Vector2(r * 0.7, r * 0.45), c + Vector2(0, r), c + Vector2(-r * 0.7, r * 0.45), c + Vector2(-r * 0.55, -r * 0.1), c + Vector2(-r * 0.15, -r * 0.4)]), col)
		"nhu":
			var prev = c
			for i in 40:
				var t = i / 40.0
				var a = t * TAU * 2.2
				var p = c + Vector2(cos(a), sin(a)) * r * t
				cv.draw_line(prev, p, col, 4.0, true)
				prev = p

static func _ab_icon(cv: Control, a: String, c: Vector2, r: float, col: Color) -> void:
	match a:
		"ven":
			cv.draw_circle(c + Vector2(0, r * 0.25), r * 0.65, col)
			cv.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r), c + Vector2(r * 0.55, 0), c + Vector2(-r * 0.55, 0)]), col)
		"ecl":
			cv.draw_circle(c, r, col)
			cv.draw_circle(c + Vector2(r * 0.45, -r * 0.2), r * 0.85, Color("#6a3aa8"))
		"esp":
			cv.draw_colored_polygon(PackedVector2Array([c + Vector2(-r, -r), c + Vector2(-r * 0.1, 0), c + Vector2(-r, r)]), col)
			cv.draw_colored_polygon(PackedVector2Array([c + Vector2(r, -r), c + Vector2(r * 0.1, 0), c + Vector2(r, r)]), Color(col, 0.55))
		"eco":
			cv.draw_arc(c, r * 0.8, 0.6, TAU - 0.3, 24, col, 4.0, true)
			cv.draw_colored_polygon(PackedVector2Array([c + Vector2(r * 0.9, -r * 0.1), c + Vector2(r * 0.4, -r * 0.7), c + Vector2(r * 1.15, -r * 0.75)]), col)
		"der":
			cv.draw_line(c + Vector2(-r, r), c + Vector2(r, -r), col, 5.0, true)
			cv.draw_colored_polygon(PackedVector2Array([c + Vector2(r, -r), c + Vector2(r * 0.2, -r * 0.8), c + Vector2(r * 0.8, -r * 0.2)]), col)
		"esc":
			cv.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r), c + Vector2(r * 0.85, -r * 0.6), c + Vector2(r * 0.7, r * 0.3), c + Vector2(0, r), c + Vector2(-r * 0.7, r * 0.3), c + Vector2(-r * 0.85, -r * 0.6)]), col)
		"dip":
			cv.draw_circle(c + Vector2(-r * 0.45, 0), r * 0.45, col)
			cv.draw_circle(c + Vector2(r * 0.45, 0), r * 0.45, Color(col, 0.6))
		"pri":
			cv.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r), c + Vector2(r * 0.9, r * 0.7), c + Vector2(-r * 0.9, r * 0.7)]), col)
			cv.draw_line(c + Vector2(r * 0.3, 0), c + Vector2(r * 1.2, -r * 0.3), col, 3.0)
		"col":
			for p in [Vector2(-0.5, 0.3), Vector2(0.5, 0.3), Vector2(0, -0.5)]:
				cv.draw_circle(c + p * r, r * 0.42, col)
		"lad":
			for i in 3:
				cv.draw_arc(c + Vector2((i - 1) * r * 0.55, 0), r * 0.7, PI * 0.6, PI * 1.3, 10, col, 3.5, true)
		"for":
			cv.draw_rect(Rect2(c + Vector2(-r, -r * 0.2), Vector2(r * 2, r * 0.6)), col)
			cv.draw_rect(Rect2(c + Vector2(-r * 0.25, -r), Vector2(r * 0.5, r * 0.8)), col)
		"aur":
			cv.draw_arc(c, r * 0.5, 0, TAU, 24, col, 3.0, true)
			cv.draw_arc(c, r * 0.95, 0, TAU, 24, Color(col, 0.6), 3.0, true)
		"brj":
			cv.draw_circle(c + Vector2(-r * 0.35, r * 0.25), r * 0.5, col)
			cv.draw_circle(c + Vector2(r * 0.45, -r * 0.1), r * 0.36, Color(col, 0.75))
			cv.draw_circle(c + Vector2(r * 0.05, -r * 0.7), r * 0.24, Color(col, 0.55))

func _back() -> Image:
	var vp = SubViewport.new()
	vp.size = Vector2i(FACE_W, FACE_H)
	vp.transparent_bg = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var cv = Control.new()
	cv.size = Vector2(FACE_W, FACE_H)
	vp.add_child(cv)
	cv.draw.connect(func():
		cv.draw_rect(Rect2(0, 0, FACE_W, FACE_H), Color("#1c1230"))
		var c = Vector2(FACE_W / 2.0, FACE_H / 2.0)
		for i in 14:
			cv.draw_arc(c, 30.0 + i * 16.0, i * 0.5, i * 0.5 + PI * 1.3, 48, Color("#b685ff").lerp(Color("#f0c35a"), i / 14.0) * Color(1, 1, 1, 0.75 - i * 0.04), 4.0, true)
		cv.draw_circle(c, 22, Color("#f0c35a"))
		var w = syne.get_string_size("VÓRTICE", HORIZONTAL_ALIGNMENT_LEFT, -1, 46).x
		cv.draw_string(syne, Vector2(c.x - w / 2.0, FACE_H - 70), "VÓRTICE", HORIZONTAL_ALIGNMENT_LEFT, -1, 46, Color("#f0c35a"))
		cv.draw_rect(Rect2(6, 6, FACE_W - 12, FACE_H - 12), Color("#f0c35a"), false, 10)
		cv.draw_rect(Rect2(22, 22, FACE_W - 44, FACE_H - 44), Color("#b685ff", 0.5), false, 2))
	for i in 3:
		await RenderingServer.frame_post_draw
	var img = vp.get_texture().get_image()
	vp.queue_free()
	_round_corners(img, 30)
	return img

extends Node3D
## "O Último Pote", the card cantina of Porto Âmbar: the first place you explore.
const Alien := preload("res://scripts/alien.gd")
var env: Environment
var tables = {}      # name -> {pos: Vector3, seats: [Vector3...], npcs: []}
var npcs = {}        # id -> {node, pos, kind, table, seat}
var lamps: Array = []
var t = 0.0
var bodoni: Font

func _ready() -> void:
	_environment()
	_room()
	_bar()
	_tables()
	_people()

func mat(c: Color, rough := 0.6, metal := 0.0) -> StandardMaterial3D:
	var m = StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	m.metallic = metal
	return m

func neon(c: Color, e := 4.0) -> StandardMaterial3D:
	var m = StandardMaterial3D.new()
	m.albedo_color = Color(0, 0, 0)
	m.emission_enabled = true
	m.emission = c
	m.emission_energy_multiplier = e
	return m

func box(size: Vector3, pos: Vector3, m: Material, solid := true, parent: Node = self) -> MeshInstance3D:
	var mi = MeshInstance3D.new()
	var bm = BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = m
	mi.position = pos
	parent.add_child(mi)
	if solid:
		var sb = StaticBody3D.new()
		sb.position = pos
		var cs = CollisionShape3D.new()
		var sh = BoxShape3D.new()
		sh.size = size
		cs.shape = sh
		sb.add_child(cs)
		parent.add_child(sb)
	return mi

func cyl(rt: float, rb: float, h: float, pos: Vector3, m: Material, solid := false, seg := 24) -> MeshInstance3D:
	var mi = MeshInstance3D.new()
	var cm = CylinderMesh.new()
	cm.top_radius = rt
	cm.bottom_radius = rb
	cm.height = h
	cm.radial_segments = seg
	mi.mesh = cm
	mi.material_override = m
	mi.position = pos
	add_child(mi)
	if solid:
		var sb = StaticBody3D.new()
		sb.position = pos
		var cs = CollisionShape3D.new()
		var sh = CylinderShape3D.new()
		sh.radius = max(rt, rb)
		sh.height = h
		cs.shape = sh
		sb.add_child(cs)
		add_child(sb)
	return mi

func omni(c: Color, e: float, pos: Vector3, r := 6.0, shadow := false) -> OmniLight3D:
	var l = OmniLight3D.new()
	l.light_color = c
	l.light_energy = e
	l.omni_range = r
	l.position = pos
	l.shadow_enabled = shadow
	add_child(l)
	return l

func _environment() -> void:
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.02, 0.015, 0.03)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.55, 0.42, 0.5)
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.1
	env.glow_enabled = true
	env.glow_intensity = 0.7
	env.glow_hdr_threshold = 1.0
	env.ssao_enabled = true
	env.ssr_enabled = true
	env.volumetric_fog_enabled = true
	env.volumetric_fog_density = 0.012
	env.volumetric_fog_albedo = Color(1.0, 0.85, 0.7)
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.08
	if OS.has_feature("mobile"):
		env.volumetric_fog_enabled = false
		env.ssr_enabled = false
		env.ssao_enabled = false
		env.ambient_light_energy = 0.8
	var we = WorldEnvironment.new()
	we.environment = env
	add_child(we)

func _room() -> void:
	# floor: warm planks with a polished finish
	var img = Image.create(512, 512, false, Image.FORMAT_RGB8)
	var rng = RandomNumberGenerator.new()
	rng.seed = 5
	for row in 8:
		var base = Color(0.32, 0.19, 0.11).lerp(Color(0.42, 0.26, 0.14), rng.randf())
		img.fill_rect(Rect2i(0, row * 64, 512, 64), base)
		for k in 140:
			var x = rng.randi_range(0, 500)
			img.fill_rect(Rect2i(x, row * 64 + rng.randi_range(4, 58), rng.randi_range(10, 60), 1), base.darkened(0.15))
		img.fill_rect(Rect2i(0, row * 64, 512, 2), Color(0.12, 0.07, 0.04))
		img.fill_rect(Rect2i(rng.randi_range(40, 470), row * 64, 2, 64), Color(0.12, 0.07, 0.04))
	var fm = StandardMaterial3D.new()
	fm.albedo_texture = ImageTexture.create_from_image(img)
	fm.uv1_scale = Vector3(4, 3, 1)
	fm.roughness = 0.35
	var pm = PlaneMesh.new()
	pm.size = Vector2(20, 14)
	var fl = MeshInstance3D.new()
	fl.mesh = pm
	fl.material_override = fm
	add_child(fl)
	var sb = StaticBody3D.new()
	var cs = CollisionShape3D.new()
	cs.shape = WorldBoundaryShape3D.new()
	sb.add_child(cs)
	add_child(sb)
	# walls: deep teal panels with brass rails
	var wall = mat(Color(0.08, 0.2, 0.22), 0.7)
	var brass = mat(Color(0.8, 0.58, 0.25), 0.3, 1.0)
	var wood = mat(Color(0.22, 0.12, 0.07), 0.5)
	box(Vector3(20, 4.5, 0.3), Vector3(0, 2.25, -7.15), wall)
	box(Vector3(20, 4.5, 0.3), Vector3(0, 2.25, 7.15), wall)
	box(Vector3(0.3, 4.5, 14), Vector3(-10.15, 2.25, 0), wall)
	box(Vector3(0.3, 4.5, 14), Vector3(10.15, 2.25, 0), wall)
	for z in [-6.98, 6.98]:
		box(Vector3(20, 1.1, 0.06), Vector3(0, 0.55, z), wood, false)
		box(Vector3(20, 0.05, 0.08), Vector3(0, 1.12, z), brass, false)
	for x in [-9.98, 9.98]:
		box(Vector3(0.06, 1.1, 14), Vector3(x, 0.55, 0), wood, false)
		box(Vector3(0.08, 0.05, 14), Vector3(x, 1.12, 0), brass, false)
	# ceiling with beams
	box(Vector3(20, 0.2, 14), Vector3(0, 4.5, 0), mat(Color(0.1, 0.07, 0.06), 0.8), false)
	for x in range(-9, 10, 3):
		box(Vector3(0.25, 0.3, 14), Vector3(x, 4.3, 0), wood, false)
	# windows to the alien night: two moons over the harbour
	for x in [-6.0, 0.0, 6.0]:
		var sky = StandardMaterial3D.new()
		sky.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		var g = GradientTexture2D.new()
		var gr = Gradient.new()
		gr.set_color(0, Color(0.06, 0.04, 0.2))
		gr.set_color(1, Color(0.85, 0.38, 0.32))
		g.gradient = gr
		g.fill_from = Vector2(0, 0)
		g.fill_to = Vector2(0, 1)
		sky.albedo_texture = g
		box(Vector3(2.4, 1.6, 0.05), Vector3(x, 2.4, 6.98), sky, false)
		box(Vector3(2.6, 0.08, 0.15), Vector3(x, 1.58, 6.95), brass, false)
		box(Vector3(2.6, 0.08, 0.15), Vector3(x, 3.22, 6.95), brass, false)
		box(Vector3(0.06, 1.6, 0.12), Vector3(x, 2.4, 6.95), brass, false)
		var moon = MeshInstance3D.new()
		var sm = SphereMesh.new()
		sm.radius = 0.22 if x != 0.0 else 0.32
		sm.height = sm.radius * 2.0
		moon.mesh = sm
		moon.material_override = neon(Color(1.0, 0.88, 0.75), 2.5)
		moon.position = Vector3(x + 0.5, 2.9, 7.05)
		add_child(moon)
	# neon sign over the bar
	var sign = Label3D.new()
	sign.text = "O Último Pote"
	sign.font = load("res://assets/fonts/Syne.ttf")
	sign.font_size = 180
	sign.pixel_size = 0.006
	sign.modulate = Color(2.4, 1.4, 0.6)
	sign.shaded = false
	sign.position = Vector3(0, 3.55, -6.97)
	add_child(sign)
	box(Vector3(6.2, 0.04, 0.04), Vector3(0, 3.1, -6.96), neon(Color(1.0, 0.45, 0.8), 4.0), false)
	# entrance door (closed in the demo)
	box(Vector3(1.6, 2.6, 0.12), Vector3(8.0, 1.3, 6.98), mat(Color(0.18, 0.1, 0.06), 0.6), false)
	box(Vector3(0.08, 0.08, 0.1), Vector3(7.45, 1.25, 6.9), brass, false)
	# pendant lamps over every table and the bar
	for p in [Vector3(-5.5, 3.3, 1.5), Vector3(0.5, 3.3, 2.2), Vector3(5.5, 3.3, 0.5), Vector3(-6.0, 3.3, -3.8), Vector3(3.5, 3.4, -4.6), Vector3(-1.5, 3.4, -4.6)]:
		cyl(0.008, 0.008, 1.0, p + Vector3(0, 0.6, 0), mat(Color(0.1, 0.1, 0.1)), false, 6)
		var shade = cyl(0.06, 0.32, 0.28, p, brass, false)
		var bulb = MeshInstance3D.new()
		var bs = SphereMesh.new()
		bs.radius = 0.09
		bs.height = 0.18
		bulb.mesh = bs
		bulb.material_override = neon(Color(1.0, 0.75, 0.45), 6.0)
		bulb.position = p + Vector3(0, -0.14, 0)
		add_child(bulb)
		var l = omni(Color(1.0, 0.72, 0.45), 2.4, p + Vector3(0, -0.3, 0), 6.5, true)
		l.light_volumetric_fog_energy = 1.5
		lamps.append(l)
	omni(Color(0.3, 0.8, 0.9), 1.0, Vector3(-9, 2.5, 4), 7.0)
	omni(Color(1.0, 0.4, 0.75), 1.2, Vector3(0, 3, -6.2), 6.0)

func _bar() -> void:
	var wood = mat(Color(0.3, 0.16, 0.08), 0.35)
	var brass = mat(Color(0.8, 0.58, 0.25), 0.3, 1.0)
	box(Vector3(7.0, 1.1, 0.8), Vector3(0, 0.55, -5.0), wood)
	box(Vector3(7.2, 0.06, 1.0), Vector3(0, 1.13, -5.0), mat(Color(0.12, 0.07, 0.05), 0.15, 0.2), false)
	box(Vector3(7.0, 0.04, 0.04), Vector3(0, 0.25, -4.58), brass, false)
	for i in 6:
		var x = -2.9 + i * 1.16
		cyl(0.2, 0.2, 0.06, Vector3(x, 0.75, -4.2), mat(Color(0.45, 0.08, 0.12), 0.7), false)
		cyl(0.03, 0.03, 0.72, Vector3(x, 0.36, -4.2), brass, false, 8)
	var rng = RandomNumberGenerator.new()
	rng.seed = 11
	var cols = [Color(0.3, 1, 0.6), Color(1, 0.7, 0.3), Color(1, 0.3, 0.7), Color(0.3, 0.8, 1), Color(0.9, 0.9, 1.0)]
	for s in 3:
		box(Vector3(6.4, 0.05, 0.35), Vector3(0, 1.6 + s * 0.55, -6.8), wood, false)
		for i in 22:
			if rng.randf() < 0.2:
				continue
			var c: Color = cols[rng.randi() % cols.size()]
			var bm = StandardMaterial3D.new()
			bm.albedo_color = Color(c.r, c.g, c.b, 0.8)
			bm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			bm.emission_enabled = true
			bm.emission = c
			bm.emission_energy_multiplier = 1.4
			bm.roughness = 0.05
			var hgt = rng.randf_range(0.22, 0.4)
			cyl(0.05, 0.055, hgt, Vector3(-3.0 + i * 0.28, 1.63 + s * 0.55 + hgt * 0.5, -6.8), bm, false, 10)

func _chair(pos: Vector3, face: float) -> void:
	var wood = mat(Color(0.26, 0.14, 0.08), 0.5)
	var seat = mat(Color(0.45, 0.08, 0.12), 0.8)
	var g = Node3D.new()
	g.position = pos
	g.rotation.y = face
	add_child(g)
	box(Vector3(0.48, 0.08, 0.46), Vector3(0, 0.46, 0), seat, false, g)
	box(Vector3(0.48, 0.6, 0.06), Vector3(0, 0.8, -0.22), wood, false, g)
	for sx in [-0.2, 0.2]:
		for sz in [-0.19, 0.19]:
			box(Vector3(0.04, 0.44, 0.04), Vector3(sx, 0.22, sz), wood, false, g)

func _tables() -> void:
	var top = mat(Color(0.08, 0.22, 0.16), 0.75)
	var wood = mat(Color(0.26, 0.14, 0.08), 0.4)
	var brass = mat(Color(0.8, 0.58, 0.25), 0.3, 1.0)
	for spec in [["kessa", Vector3(-5.5, 0, 1.5)], ["quatro", Vector3(0.5, 0, 2.2)], ["canto", Vector3(5.5, 0, 0.5)], ["fundo", Vector3(-6.0, 0, -3.8)]]:
		var p: Vector3 = spec[1]
		cyl(0.95, 0.95, 0.06, p + Vector3(0, 0.76, 0), top, true, 40)
		cyl(1.0, 1.0, 0.05, p + Vector3(0, 0.73, 0), wood, false, 40)
		var tm = TorusMesh.new()
		tm.inner_radius = 0.95
		tm.outer_radius = 1.01
		tm.rings = 48
		var tr = MeshInstance3D.new()
		tr.mesh = tm
		tr.material_override = brass
		tr.position = p + Vector3(0, 0.79, 0)
		add_child(tr)
		cyl(0.1, 0.35, 0.74, p + Vector3(0, 0.37, 0), wood, false)
		var seats: Array = []
		for k in 4:
			var a = float(k) * PI / 2.0
			var sp = p + Vector3(sin(a) * 1.22, 0, cos(a) * 1.22)
			_chair(sp, a + PI)
			seats.append(sp)
		tables[spec[0]] = {"pos": p, "seats": seats}

func _people() -> void:
	# who sits where; seat 0 faces +Z (towards the windows), the player takes seat 0 at a duel table
	_npc("mara", {"s": "hum", "skin": "#c08060", "cloth": "#7a2a3a", "acc": "scarf"}, Vector3(6.6, 0, 4.8), -2.4, "talk")
	_npc("kessa", {"s": "vae", "skin": "#9ff0ff", "cloth": "#3a5a8a", "acc": "halo"}, tables.kessa.seats[2], 0.0, "sit_idle", "kessa")
	_npc("gulo", {"s": "mur", "skin": "#3f8f4a", "cloth": "#6a3a1c", "acc": "tophat"}, tables.quatro.seats[1], 0.0, "sit_talk", "quatro")
	_npc("tokra", {"s": "oss", "skin": "#b07030", "cloth": "#4a3a2a", "acc": "goggles"}, tables.quatro.seats[2], 0.0, "sit_idle", "quatro")
	_npc("ignis", {"s": "pyr", "skin": "#1a1214", "cloth": "#8a1a10", "acc": "cape"}, tables.quatro.seats[3], 0.0, "sit_idle", "quatro")
	_npc("velamina", {"s": "nhu", "skin": "#c8a0ff", "cloth": "#2a1a4a", "acc": "crown"}, Vector3(0.6, 0, -5.9), 0.0, "talk")
	_npc("extra1", {"s": "oss", "skin": "#8a5a2a", "cloth": "#3a4a3a", "acc": "helmet"}, tables.canto.seats[0], 0.0, "sit_talk", "canto")
	_npc("extra2", {"s": "vae", "skin": "#7fd8ff", "cloth": "#ff9ad8", "acc": ""}, tables.canto.seats[2], 0.0, "sit_idle", "canto")
	_npc("extra3", {"s": "pyr", "skin": "#2a1a18", "cloth": "#5a5a60", "acc": "hood"}, tables.fundo.seats[1], 0.0, "sit_talk", "fundo")
	_npc("extra4", {"s": "mur", "skin": "#5aa060", "cloth": "#3a1a4a", "acc": "hood"}, tables.fundo.seats[3], 0.0, "sit_idle", "fundo")

func _npc(id: String, spec: Dictionary, pos: Vector3, face: float, state: String, table := "") -> void:
	var a = Alien.new()
	add_child(a)
	a.build(spec)
	a.position = pos
	if table != "":
		var tp: Vector3 = tables[table].pos
		a.rotation.y = atan2(tp.x - pos.x, tp.z - pos.z)
		# sit slightly forward on the chair so the pose rests on the seat
		a.position += (tp - pos).normalized() * 0.04
		a.hold_cards(4, load("res://assets/cards/back.png"))
	else:
		a.rotation.y = face
	a.set_state(state)
	npcs[id] = {"node": a, "pos": pos, "table": table, "state": state, "next": randf_range(2.0, 6.0)}
	var sb = StaticBody3D.new()
	sb.position = pos
	var cs = CollisionShape3D.new()
	var cap = CapsuleShape3D.new()
	cap.radius = 0.3
	cap.height = 1.6
	cs.shape = cap
	cs.position.y = 0.8
	sb.add_child(cs)
	add_child(sb)

func _process(delta: float) -> void:
	t += delta
	for i in lamps.size():
		lamps[i].light_energy = 2.4 + sin(t * 2.0 + i) * 0.05
	# ambient life: card players gesture, laugh and think now and then
	for id in npcs:
		var n: Dictionary = npcs[id]
		n.next -= delta
		if n.next <= 0.0:
			n.next = randf_range(3.0, 8.0)
			var a = n.node
			if n.table != "":
				var r = randf()
				if r < 0.3:
					a.react("Interact", 1.0)
				elif r < 0.5:
					a.set_state("sit_talk" if n.state == "sit_idle" else "sit_idle")
					n.state = "sit_talk" if n.state == "sit_idle" else "sit_idle"
				elif r < 0.65:
					a.react("Spell_Simple_Shoot", 0.8)
			elif randf() < 0.4:
				a.react("Idle_Talking", 1.0)

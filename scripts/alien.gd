extends Node3D
## Builds an animated alien (or human) from the rigged mannequin plus species-specific head, outfit and prop.
const MODEL := preload("res://assets/characters/AnimationLibrary_Godot_Standard.gltf")
const UPPER_FIRST := 3
const UPPER_LAST := 44

var model: Node3D
var skel: Skeleton3D
var ap: AnimationPlayer
var tree: AnimationTree
var react_anim: AnimationNodeAnimation
var species = "hum"
var float_h = 0.0
var t_float = 0.0
var fan: Node3D

static func mat(c: Color, rough := 0.55, metal := 0.0) -> StandardMaterial3D:
	var m = StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	m.metallic = metal
	m.rim_enabled = true
	m.rim = 0.35
	return m

static func glow(c: Color, e := 3.0) -> StandardMaterial3D:
	var m = StandardMaterial3D.new()
	m.albedo_color = c * 0.3
	m.emission_enabled = true
	m.emission = c
	m.emission_energy_multiplier = e
	return m

static func lava_mat(base: Color) -> StandardMaterial3D:
	# obsidian skin with an inner ember glow
	var m = StandardMaterial3D.new()
	m.albedo_color = base.lerp(Color(0.12, 0.05, 0.04), 0.4)
	m.roughness = 0.35
	m.metallic = 0.3
	m.emission_enabled = true
	m.emission = Color(1.0, 0.32, 0.06)
	m.emission_energy_multiplier = 0.35
	m.rim_enabled = true
	m.rim = 0.8
	m.rim_tint = 0.9
	return m

static func crystal_mat(c: Color) -> StandardMaterial3D:
	var m = StandardMaterial3D.new()
	m.albedo_color = c.darkened(0.35)
	m.metallic = 0.7
	m.roughness = 0.12
	m.emission_enabled = true
	m.emission = c
	m.emission_energy_multiplier = 0.18
	m.rim_enabled = true
	m.rim = 0.5
	return m

static func jelly_mat(c: Color) -> StandardMaterial3D:
	var m = StandardMaterial3D.new()
	m.albedo_color = Color(c.r, c.g, c.b, 0.72)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS
	m.roughness = 0.1
	m.emission_enabled = true
	m.emission = c
	m.emission_energy_multiplier = 0.9
	m.rim_enabled = true
	m.rim = 1.0
	return m

func _mesh(mesh: Mesh, m: Material, scl := Vector3.ONE, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi = MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = m
	mi.scale = scl
	mi.rotation = rot
	return mi

func attach(bone: String, node: Node3D, model_pos: Vector3) -> Node3D:
	var ba = BoneAttachment3D.new()
	ba.bone_name = bone
	skel.add_child(ba)
	var rest = skel.get_bone_global_rest(skel.find_bone(bone))
	var holder = Node3D.new()
	holder.transform = rest.affine_inverse() * Transform3D(Basis(), model_pos)
	ba.add_child(holder)
	holder.add_child(node)
	return node

func rest_pos(bone: String) -> Vector3:
	return skel.get_bone_global_rest(skel.find_bone(bone)).origin

static func sphere(r: float, h := -1.0, hemi := false) -> SphereMesh:
	var s = SphereMesh.new()
	s.radius = r
	s.height = r * 2.0 if h < 0 else h
	s.is_hemisphere = hemi
	s.radial_segments = 24
	s.rings = 12
	return s

static func cyl(top: float, bot: float, h: float, seg := 16) -> CylinderMesh:
	var c = CylinderMesh.new()
	c.top_radius = top
	c.bottom_radius = bot
	c.height = h
	c.radial_segments = seg
	return c

static func box(s: Vector3) -> BoxMesh:
	var b = BoxMesh.new()
	b.size = s
	return b

## spec: {s, skin, cloth, acc, prop, scale}
func build(spec: Dictionary, with_tree := true) -> void:
	species = spec.s
	var skin = Color(spec.get("skin", "#c08060"))
	var cloth = Color(spec.get("cloth", "#444444"))
	model = MODEL.instantiate()
	add_child(model)
	var sc: float = spec.get("scale", 1.0)
	scale = Vector3.ONE * sc
	skel = model.find_child("Skeleton3D", true, false)
	ap = model.find_child("AnimationPlayer", true, false)
	var mi: MeshInstance3D = model.find_child("Mannequin", true, false)
	var body_mat: Material
	var joint_mat: Material
	match species:
		"pyr":
			body_mat = lava_mat(skin)
			joint_mat = lava_mat(skin)
		"vae":
			body_mat = crystal_mat(skin.darkened(0.15))
			joint_mat = mat(cloth, 0.4, 0.3)
		"nhu":
			body_mat = jelly_mat(skin)
			joint_mat = jelly_mat(skin.lightened(0.2))
		_:
			body_mat = mat(cloth, 0.6)
			joint_mat = mat(skin, 0.5) if not spec.get("fp", false) else mat(cloth.darkened(0.3), 0.5)
	for s in mi.mesh.get_surface_count():
		var src = mi.mesh.surface_get_material(s)
		var joint = src != null and src.resource_name.contains("Joint")
		mi.set_surface_override_material(s, joint_mat if joint else body_mat)
	if not spec.get("fp", false):
		_head(skin, cloth)
		_accessory(spec.get("acc", ""), cloth, skin)
	_prop(spec.get("prop", ""))
	if species == "nhu":
		float_h = 0.12
	if with_tree:
		_tree()

func _head(skin: Color, cloth: Color) -> void:
	var h = rest_pos("DEF-head")
	var dark = mat(Color(0.05, 0.04, 0.05), 0.2, 0.3)
	match species:
		"hum":
			var sk = mat(skin, 0.5)
			attach("DEF-head", _mesh(sphere(0.122), sk, Vector3(0.92, 1.12, 1.0)), h + Vector3(0, 0.11, 0.01))
			var hair_c = cloth.darkened(0.6) if cloth.v > 0.5 else Color(0.12, 0.08, 0.06)
			attach("DEF-head", _mesh(sphere(0.128, 0.16, true), mat(hair_c, 0.7), Vector3(1.0, 1.0, 1.08)), h + Vector3(0, 0.14, -0.012))
			attach("DEF-head", _mesh(box(Vector3(0.028, 0.05, 0.04)), sk), h + Vector3(0, 0.1, 0.125))
			for sx in [-1.0, 1.0]:
				attach("DEF-head", _mesh(sphere(0.012), dark), h + Vector3(sx * 0.042, 0.125, 0.112))
		"vae":
			var cm = crystal_mat(skin)
			attach("DEF-head", _mesh(cyl(0.015, 0.105, 0.34, 6), cm), h + Vector3(0, 0.27, 0))
			attach("DEF-head", _mesh(cyl(0.105, 0.05, 0.12, 6), cm), h + Vector3(0, 0.04, 0))
			for sx in [-1.0, 1.0]:
				attach("DEF-head", _mesh(box(Vector3(0.05, 0.012, 0.02)), glow(Color(0.9, 1.0, 1.0), 6.0)), h + Vector3(sx * 0.04, 0.13, 0.085))
		"oss":
			var ch = mat(skin, 0.35, 0.2)
			attach("DEF-head", _mesh(sphere(0.15), ch, Vector3(1.05, 0.92, 1.1)), h + Vector3(0, 0.12, 0.0))
			var eye = StandardMaterial3D.new()
			eye.albedo_color = Color(0.05, 0.02, 0.0)
			eye.metallic = 0.4
			eye.roughness = 0.05
			eye.emission_enabled = true
			eye.emission = Color(1.0, 0.55, 0.1)
			eye.emission_energy_multiplier = 0.5
			for sx in [-1.0, 1.0]:
				attach("DEF-head", _mesh(sphere(0.062), eye, Vector3(0.9, 1.15, 0.9)), h + Vector3(sx * 0.08, 0.13, 0.095))
				var ant = _mesh(cyl(0.005, 0.009, 0.24, 6), ch, Vector3.ONE, Vector3(0.5, 0, sx * -0.5))
				attach("DEF-head", ant, h + Vector3(sx * 0.07, 0.33, 0.03))
				attach("DEF-head", _mesh(sphere(0.02), glow(Color(1.0, 0.7, 0.2), 4.0)), h + Vector3(sx * 0.13, 0.44, 0.08))
				attach("DEF-head", _mesh(box(Vector3(0.025, 0.07, 0.02)), dark, Vector3.ONE, Vector3(0, 0, sx * 0.4)), h + Vector3(sx * 0.035, 0.0, 0.12))
		"mur":
			var sk2 = mat(skin, 0.3)
			attach("DEF-head", _mesh(sphere(0.15), sk2, Vector3(1.35, 0.78, 1.15)), h + Vector3(0, 0.08, 0.03))
			attach("DEF-head", _mesh(sphere(0.12), mat(skin.lightened(0.35), 0.4), Vector3(1.4, 0.45, 1.1)), h + Vector3(0, 0.02, 0.05))
			for sx in [-1.0, 1.0]:
				attach("DEF-head", _mesh(sphere(0.055), sk2), h + Vector3(sx * 0.09, 0.17, 0.07))
				attach("DEF-head", _mesh(sphere(0.042), glow(Color(1.0, 0.9, 0.3), 1.2)), h + Vector3(sx * 0.09, 0.175, 0.1))
				attach("DEF-head", _mesh(box(Vector3(0.008, 0.05, 0.01)), dark), h + Vector3(sx * 0.09, 0.175, 0.142))
			attach("DEF-head", _mesh(box(Vector3(0.2, 0.012, 0.01)), dark), h + Vector3(0, 0.05, 0.175))
		"pyr":
			var lm = lava_mat(skin)
			attach("DEF-head", _mesh(sphere(0.13), lm, Vector3(0.95, 1.1, 1.0)), h + Vector3(0, 0.11, 0.0))
			var horn = mat(Color(0.12, 0.09, 0.09), 0.6)
			for sx in [-1.0, 0.0, 1.0]:
				var hh = _mesh(cyl(0.0, 0.03, 0.18 if sx != 0.0 else 0.13, 8), horn, Vector3.ONE, Vector3(0, 0, -sx * 0.45))
				attach("DEF-head", hh, h + Vector3(sx * 0.07, 0.29, -0.01))
			for e in [Vector3(-0.04, 0.13, 0.115), Vector3(0.04, 0.13, 0.115), Vector3(-0.045, 0.095, 0.11), Vector3(0.045, 0.095, 0.11)]:
				attach("DEF-head", _mesh(sphere(0.012), glow(Color(1.0, 0.75, 0.2), 6.0)), h + e)
		"nhu":
			var jm = jelly_mat(skin)
			attach("DEF-head", _mesh(sphere(0.2, 0.22, true), jm), h + Vector3(0, 0.08, 0))
			attach("DEF-head", _mesh(sphere(0.055), glow(Color(1.0, 0.5, 0.9), 3.0)), h + Vector3(0, 0.16, 0))
			for i in 3:
				attach("DEF-head", _mesh(sphere(0.022), glow(Color(1, 1, 1), 2.0)), h + Vector3((i - 1) * 0.06, 0.14 - abs(i - 1) * 0.015, 0.17))
			for i in 8:
				var a = float(i) / 8.0 * TAU
				var t = _mesh(cyl(0.006, 0.014, 0.34, 6), jm)
				attach("DEF-head", t, h + Vector3(sin(a) * 0.17, -0.08, cos(a) * 0.17))

func _accessory(acc: String, cloth: Color, skin: Color) -> void:
	var h = rest_pos("DEF-head")
	var sp = rest_pos("DEF-spine.003")
	var top = 0.24
	if species == "vae": top = 0.44
	elif species == "nhu": top = 0.2
	elif species == "pyr": top = 0.26
	var gold = mat(Color(0.95, 0.72, 0.28), 0.25, 1.0)
	var accent = mat(cloth.lightened(0.25), 0.6)
	match acc:
		"cap":
			attach("DEF-head", _mesh(cyl(0.13, 0.135, 0.08), mat(Color(0.1, 0.14, 0.25), 0.5)), h + Vector3(0, top + 0.01, -0.01))
			attach("DEF-head", _mesh(cyl(0.14, 0.14, 0.012), mat(Color(0.05, 0.05, 0.08), 0.3)), h + Vector3(0, top - 0.03, 0.04))
			attach("DEF-head", _mesh(box(Vector3(0.05, 0.03, 0.01)), gold), h + Vector3(0, top + 0.02, 0.125))
		"scarf":
			var tm = TorusMesh.new()
			tm.inner_radius = 0.07
			tm.outer_radius = 0.12
			attach("DEF-spine.003", _mesh(tm, accent, Vector3(1, 1.4, 1)), sp + Vector3(0, 0.17, 0.0))
			attach("DEF-spine.003", _mesh(box(Vector3(0.07, 0.28, 0.03)), accent), sp + Vector3(0.06, 0.02, 0.12))
		"cape":
			attach("DEF-spine.003", _mesh(box(Vector3(0.5, 0.95, 0.03)), mat(cloth.darkened(0.2), 0.8), Vector3.ONE, Vector3(-0.12, 0, 0)), sp + Vector3(0, -0.32, -0.17))
			attach("DEF-spine.003", _mesh(box(Vector3(0.48, 0.06, 0.2)), mat(cloth.darkened(0.2), 0.8)), sp + Vector3(0, 0.12, -0.05))
		"goggles":
			for sx in [-1.0, 1.0]:
				attach("DEF-head", _mesh(cyl(0.035, 0.035, 0.04, 12), gold, Vector3.ONE, Vector3(PI / 2, 0, 0)), h + Vector3(sx * 0.045, top - 0.05, 0.11))
		"helmet":
			attach("DEF-head", _mesh(sphere(0.155, 0.16, true), mat(Color(0.45, 0.47, 0.5), 0.3, 0.9)), h + Vector3(0, top - 0.09, 0))
		"halo":
			var tm2 = TorusMesh.new()
			tm2.inner_radius = 0.13
			tm2.outer_radius = 0.15
			attach("DEF-head", _mesh(tm2, glow(Color(1.0, 0.85, 0.45), 5.0)), h + Vector3(0, top + 0.08, -0.02))
		"crown":
			attach("DEF-head", _mesh(cyl(0.12, 0.11, 0.06, 10), gold), h + Vector3(0, top - 0.01, 0))
			for i in 6:
				var a = float(i) / 6.0 * TAU
				attach("DEF-head", _mesh(cyl(0.0, 0.022, 0.09, 4), gold), h + Vector3(sin(a) * 0.11, top + 0.06, cos(a) * 0.11))
			attach("DEF-head", _mesh(sphere(0.025), glow(Color(1.0, 0.2, 0.3), 3.0)), h + Vector3(0, top + 0.01, 0.12))
		"hood":
			attach("DEF-head", _mesh(sphere(0.18, 0.26, false), mat(cloth.darkened(0.1), 0.85), Vector3(1.0, 1.05, 1.0)), h + Vector3(0, 0.1, -0.06))
		"backpack":
			attach("DEF-spine.003", _mesh(box(Vector3(0.3, 0.38, 0.16)), mat(Color(0.35, 0.25, 0.15), 0.8)), sp + Vector3(0, -0.05, -0.2))
		"armor":
			attach("DEF-spine.003", _mesh(box(Vector3(0.42, 0.36, 0.06)), mat(Color(0.5, 0.42, 0.32), 0.35, 0.8)), sp + Vector3(0, -0.02, 0.14))
			for sx in [-1.0, 1.0]:
				attach("DEF-upper_arm." + ("L" if sx > 0 else "R"), _mesh(sphere(0.08), mat(Color(0.5, 0.42, 0.32), 0.35, 0.8)), rest_pos("DEF-upper_arm." + ("L" if sx > 0 else "R")) + Vector3(0, 0.03, 0))
		"tophat":
			attach("DEF-head", _mesh(cyl(0.09, 0.095, 0.17), mat(Color(0.15, 0.08, 0.2), 0.5)), h + Vector3(0, top + 0.06, -0.01))
			attach("DEF-head", _mesh(cyl(0.16, 0.16, 0.012), mat(Color(0.15, 0.08, 0.2), 0.5)), h + Vector3(0, top - 0.02, -0.01))
			attach("DEF-head", _mesh(cyl(0.097, 0.097, 0.03), gold), h + Vector3(0, top + 0.0, -0.01))

func _prop(p: String) -> void:
	if p == "":
		return
	var hr = rest_pos("DEF-hand.R")
	var hl = rest_pos("DEF-forearm.L")
	var wood = mat(Color(0.35, 0.22, 0.12), 0.7)
	var steel = mat(Color(0.75, 0.78, 0.82), 0.2, 1.0)
	var ZR = Vector3(PI / 2, 0, 0)
	match p:
		"staff":
			attach("DEF-hand.R", _mesh(cyl(0.018, 0.018, 1.5, 8), wood, Vector3.ONE, ZR), hr + Vector3(-0.07, 0, 0.0))
			attach("DEF-hand.R", _mesh(sphere(0.06), glow(G.SP[species].c, 5.0)), hr + Vector3(-0.07, 0, 0.78))
		"hammer":
			attach("DEF-hand.R", _mesh(cyl(0.02, 0.02, 0.8, 8), wood, Vector3.ONE, ZR), hr + Vector3(-0.07, 0, 0.25))
			attach("DEF-hand.R", _mesh(box(Vector3(0.12, 0.12, 0.26)), mat(Color(0.25, 0.25, 0.28), 0.4, 0.9)), hr + Vector3(-0.07, 0, 0.62))
			attach("DEF-hand.R", _mesh(box(Vector3(0.13, 0.13, 0.04)), glow(Color(1.0, 0.5, 0.1), 4.0)), hr + Vector3(-0.07, 0, 0.75))
		"pick":
			attach("DEF-hand.R", _mesh(cyl(0.018, 0.018, 0.7, 8), wood, Vector3.ONE, ZR), hr + Vector3(-0.07, 0, 0.2))
			attach("DEF-hand.R", _mesh(box(Vector3(0.5, 0.05, 0.05)), steel), hr + Vector3(-0.07, 0, 0.52))
		"blade":
			attach("DEF-hand.R", _mesh(box(Vector3(0.05, 0.015, 0.8)), steel), hr + Vector3(-0.07, 0, 0.48))
			attach("DEF-hand.R", _mesh(box(Vector3(0.16, 0.03, 0.03)), mat(Color(0.8, 0.6, 0.2), 0.3, 1.0)), hr + Vector3(-0.07, 0, 0.08))
		"shield":
			attach("DEF-forearm.L", _mesh(cyl(0.24, 0.24, 0.04, 6), mat(Color(0.55, 0.5, 0.42), 0.3, 0.9), Vector3.ONE, Vector3(0, 0, PI / 2)), hl + Vector3(0.18, 0, 0.05))
			attach("DEF-forearm.L", _mesh(cyl(0.08, 0.08, 0.05, 6), glow(G.SP[species].c, 3.0), Vector3.ONE, Vector3(0, 0, PI / 2)), hl + Vector3(0.21, 0, 0.05))
		"orb":
			attach("DEF-hand.R", _mesh(sphere(0.09), glow(G.SP[species].c.lightened(0.2), 6.0)), hr + Vector3(-0.12, 0.06, 0))
		"gem":
			attach("DEF-hand.R", _mesh(cyl(0.0, 0.06, 0.16, 6), glow(Color(0.4, 1.0, 0.9), 4.0)), hr + Vector3(-0.1, 0.08, 0))
		"card":
			attach("DEF-hand.R", _mesh(box(Vector3(0.012, 0.17, 0.12)), glow(Color(1.0, 0.8, 0.35), 1.5)), hr + Vector3(-0.1, 0.06, 0.02))
		"scroll":
			attach("DEF-hand.R", _mesh(cyl(0.03, 0.03, 0.34, 10), mat(Color(0.92, 0.86, 0.7), 0.8), Vector3.ONE, ZR), hr + Vector3(-0.07, 0, 0.05))
		"lantern":
			attach("DEF-hand.R", _mesh(box(Vector3(0.1, 0.14, 0.1)), mat(Color(0.2, 0.18, 0.15), 0.4, 0.8)), hr + Vector3(-0.07, -0.14, 0))
			attach("DEF-hand.R", _mesh(sphere(0.045), glow(Color(1.0, 0.8, 0.4), 8.0)), hr + Vector3(-0.07, -0.14, 0))
			var l = OmniLight3D.new()
			l.light_color = Color(1.0, 0.8, 0.45)
			l.light_energy = 0.8
			l.omni_range = 2.5
			attach("DEF-hand.R", l, hr + Vector3(-0.07, -0.14, 0))

## Card fan held in the left hand while seated at the table.
func hold_cards(n: int, back: Texture2D) -> void:
	if fan:
		fan.queue_free()
		fan = null
	if n <= 0:
		return
	fan = Node3D.new()
	var m = StandardMaterial3D.new()
	m.albedo_texture = back
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	for i in n:
		var q = MeshInstance3D.new()
		var qm = QuadMesh.new()
		qm.size = Vector2(0.11, 0.155)
		q.mesh = qm
		q.material_override = m
		q.position = Vector3(0, 0.07, i * 0.002)
		q.rotation = Vector3(0, 0, (i - (n - 1) * 0.5) * 0.2)
		fan.add_child(q)
	var hl = rest_pos("DEF-hand.L")
	attach("DEF-hand.L", fan, hl + Vector3(0.06, 0.02, 0.0))

func _anim(n: String) -> AnimationNodeAnimation:
	var a = AnimationNodeAnimation.new()
	a.animation = n
	return a

func _tree() -> void:
	tree = AnimationTree.new()
	model.add_child(tree)
	tree.anim_player = tree.get_path_to(ap)
	tree.root_node = tree.get_path_to(model)
	tree.root_motion_track = NodePath("Rig/Skeleton3D:root")
	var bt = AnimationNodeBlendTree.new()
	var tr = AnimationNodeTransition.new()
	tr.xfade_time = 0.35
	for n in ["sit_idle", "sit_talk", "idle", "talk", "walk", "dance", "think"]:
		tr.add_input(n)
	bt.add_node("base", tr)
	var anims = {"sit_idle": "Sitting_Idle", "sit_talk": "Sitting_Talking", "idle": "Idle", "talk": "Idle_Talking", "walk": "Walk", "dance": "Dance", "think": "Spell_Simple_Idle"}
	var i = 0
	for k in anims:
		bt.add_node("a_" + k, _anim(anims[k]))
		bt.connect_node("base", i, "a_" + k)
		i += 1
	var os = AnimationNodeOneShot.new()
	os.fadein_time = 0.15
	os.fadeout_time = 0.3
	os.filter_enabled = true
	for b in range(UPPER_FIRST, UPPER_LAST + 1):
		os.set_filter_path(NodePath("Rig/Skeleton3D:" + skel.get_bone_name(b)), true)
	bt.add_node("react", os)
	react_anim = _anim("Interact")
	bt.add_node("react_anim", react_anim)
	bt.add_node("react_ts", AnimationNodeTimeScale.new())
	bt.connect_node("react_ts", 0, "react_anim")
	bt.connect_node("react", 0, "base")
	bt.connect_node("react", 1, "react_ts")
	bt.connect_node("output", 0, "react")
	tree.tree_root = bt
	tree.active = true
	tree.set("parameters/react_ts/scale", 1.0)
	set_state("idle")

func set_state(s: String) -> void:
	if tree:
		tree.set("parameters/base/transition_request", s)

func react(anim: String, speed := 1.0) -> void:
	if not tree:
		return
	react_anim.animation = anim
	tree.set("parameters/react_ts/scale", speed)
	tree.set("parameters/react/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)

## Freeze a single pose (used to photograph card art).
func pose(anim: String, t: float) -> void:
	ap.play(anim)
	ap.seek(t, true)
	ap.pause()

func _process(delta: float) -> void:
	if ik_on and not ik_manual:
		ik_step(delta)
	if float_h > 0.0:
		t_float += delta
		model.position.y = float_h + sin(t_float * 1.6) * 0.04

# ---------------- arm & finger IK (seated card play) ----------------
var ik_on = false
var ik_manual = false
var arms = {}
var bidx = {}
var palm_local = {}
const FINGERS := ["f_index", "f_middle", "f_ring", "f_pinky"]

func enable_ik() -> void:
	if ik_on:
		return
	ik_on = true
	tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for side in ["L", "R"]:
		for b in ["upper_arm", "forearm", "hand"]:
			bidx[b + "." + side] = skel.find_bone("DEF-%s.%s" % [b, side])
		for f in FINGERS + ["thumb"]:
			for k in [1, 2, 3]:
				bidx["%s.0%d.%s" % [f, k, side]] = skel.find_bone("DEF-%s.0%d.%s" % [f, k, side])
		var rb: Basis = skel.get_bone_global_rest(bidx["hand." + side]).basis.orthonormalized()
		palm_local[side] = (rb.inverse() * Vector3(0, 1, 0)).normalized()
		arms[side] = {"w": 0.0, "pos": Vector3.ZERO, "fing": Vector3.FORWARD, "palm": Vector3.DOWN, "pole": Vector3.DOWN, "curl": 0.2, "thumb": 0.2, "index": -1.0}

## Set an arm target in world space. fing: where the fingers point, palm: where the palm faces, pole: where the elbow points.
func arm(side: String, w: float, pos: Vector3, fing: Vector3, palm: Vector3, pole: Vector3, curl := 0.3, thumb := 0.2, index := -1.0) -> void:
	var a: Dictionary = arms[side]
	a.w = w
	a.pos = pos
	a.fing = fing.normalized()
	a.palm = palm.normalized()
	a.pole = pole.normalized()
	a.curl = curl
	a.thumb = thumb
	a.index = index

func _frame(a: Vector3, b: Vector3) -> Basis:
	var x = a.normalized()
	var z = x.cross(b).normalized()
	var y = z.cross(x).normalized()
	return Basis(x, y, z)

func _set_global_rot(i: int, gb: Basis, w := 1.0) -> void:
	var p = skel.get_bone_parent(i)
	var pg: Basis = skel.get_bone_global_pose(p).basis.orthonormalized() if p >= 0 else Basis()
	var local: Quaternion = (pg.inverse() * gb.orthonormalized()).get_rotation_quaternion()
	var cur: Quaternion = skel.get_bone_pose_rotation(i)
	skel.set_bone_pose_rotation(i, cur.slerp(local, clamp(w, 0.0, 1.0)))

func _aim(i: int, cur: Vector3, want: Vector3, w: float) -> void:
	if cur.length() < 0.0001 or want.length() < 0.0001:
		return
	var q = Quaternion(cur.normalized(), want.normalized())
	var gb: Basis = skel.get_bone_global_pose(i).basis.orthonormalized()
	_set_global_rot(i, Basis(q) * gb, w)

func _solve(side: String) -> void:
	var a: Dictionary = arms[side]
	if a.w <= 0.001:
		return
	var inv: Transform3D = skel.global_transform.affine_inverse()
	var ib: Basis = skel.global_transform.basis.orthonormalized().inverse()
	var ua: int = bidx["upper_arm." + side]
	var fa: int = bidx["forearm." + side]
	var ha: int = bidx["hand." + side]
	var S: Vector3 = skel.get_bone_global_pose(ua).origin
	var E: Vector3 = skel.get_bone_global_pose(fa).origin
	var W: Vector3 = skel.get_bone_global_pose(ha).origin
	var la = S.distance_to(E)
	var lb = E.distance_to(W)
	var T: Vector3 = inv * a.pos
	var st = T - S
	var d = clamp(st.length(), abs(la - lb) + 0.002, la + lb - 0.002)
	var dir = st.normalized()
	var pole: Vector3 = (ib * a.pole).normalized()
	var ax = dir.cross(pole)
	if ax.length() < 0.001:
		ax = dir.cross(Vector3.UP)
	ax = ax.normalized()
	var ang = acos(clamp((la * la + d * d - lb * lb) / (2.0 * la * d), -1.0, 1.0))
	var Ed = S + dir.rotated(ax, ang) * la
	_aim(ua, E - S, Ed - S, a.w)
	var E2: Vector3 = skel.get_bone_global_pose(fa).origin
	var W2: Vector3 = skel.get_bone_global_pose(ha).origin
	_aim(fa, W2 - E2, (S + dir * d) - E2, a.w)
	# wrist: fingers and palm directions
	var want = _frame(ib * a.fing, ib * a.palm)
	var lf = _frame(Vector3(0, 1, 0), palm_local[side])
	_set_global_rot(ha, want * lf.inverse(), a.w)
	# fingers: bend each joint around its local X axis
	for f in FINGERS:
		var c: float = a.curl
		if f == "f_index" and a.index >= 0.0:
			c = a.index
		for k in [1, 2, 3]:
			var bi: int = bidx["%s.0%d.%s" % [f, k, side]]
			var r: Quaternion = skel.get_bone_pose_rotation(bi)
			skel.set_bone_pose_rotation(bi, r * Quaternion(Vector3(1, 0, 0), c * (0.9 if k == 1 else 1.1) * a.w))
	for k in [1, 2, 3]:
		var ti: int = bidx["thumb.0%d.%s" % [k, side]]
		var r2: Quaternion = skel.get_bone_pose_rotation(ti)
		skel.set_bone_pose_rotation(ti, r2 * Quaternion(Vector3(1, 0, 0), a.thumb * a.w * (0.6 if k == 1 else 1.0)))

## World transform of the gap between thumb and index tip (where a pinched card sits).
func pinch_point(side: String) -> Vector3:
	var it = skel.global_transform * skel.get_bone_global_pose(bidx["f_index.03." + side]).origin
	var tt = skel.global_transform * skel.get_bone_global_pose(bidx["thumb.03." + side]).origin
	return (it + tt) * 0.5

func palm_point(side: String) -> Vector3:
	var h = skel.global_transform * skel.get_bone_global_pose(bidx["hand." + side]).origin
	var m = skel.global_transform * skel.get_bone_global_pose(bidx["f_middle.01." + side]).origin
	return h.lerp(m, 0.7)

func ik_step(delta: float) -> void:
	tree.advance(delta)
	_solve("L")
	_solve("R")

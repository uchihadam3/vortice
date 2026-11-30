extends Node3D
const Alien := preload("res://scripts/alien.gd")
var a
var cam: Camera3D
var out := ""
var t := 0.0
var fan: Node3D
var seat := Vector3(0, 0, 1.3)
var center := Vector3(0, 0.82, 0)
func _ready() -> void:
	for x in OS.get_cmdline_user_args():
		if x.begins_with("--autotest="):
			out = x.substr(11)
	var env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.15, 0.12, 0.18)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.7, 0.65, 0.7)
	env.ambient_light_energy = 0.8
	var we = WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var l = DirectionalLight3D.new()
	l.rotation_degrees = Vector3(-50, 30, 0)
	add_child(l)
	var tb = MeshInstance3D.new()
	var cm = CylinderMesh.new()
	cm.top_radius = 0.95
	cm.bottom_radius = 0.95
	cm.height = 0.06
	tb.mesh = cm
	tb.position = Vector3(0, 0.76, 0)
	add_child(tb)
	a = Alien.new()
	add_child(a)
	a.build({"s": "hum", "skin": "#c08a6a", "cloth": "#1f2f48", "acc": ""})
	a.position = seat
	a.rotation.y = PI
	a.set_state("sit_idle")
	a.enable_ik()
	fan = Node3D.new()
	add_child(fan)
	for i in 5:
		var q = MeshInstance3D.new()
		var qm = QuadMesh.new()
		qm.size = Vector2(0.063, 0.088)
		q.mesh = qm
		var m = StandardMaterial3D.new()
		m.albedo_texture = load("res://assets/cards/%s.png" % ["ignar", "doran", "tok", "bruxa", "kade"][i])
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		q.material_override = m
		var off = i - 2
		q.transform = Transform3D(Basis(Vector3(0, 0, 1), -off * 0.16), Vector3(off * 0.018, 0.035 - abs(off) * 0.004, off * 0.0015))
		fan.add_child(q)
	cam = Camera3D.new()
	cam.fov = 55
	add_child(cam)

func _process(d: float) -> void:
	t += d
	var fwd = (center - seat)
	fwd.y = 0
	fwd = fwd.normalized()
	var right = fwd.cross(Vector3.UP).normalized()
	var chest = a.global_position + Vector3(0, 1.1, 0)
	# left hand: holds the fan in front of the chest, fingers up and slightly right, palm towards the face
	var lpos = chest + fwd * 0.3 + right * -0.06 + Vector3(0, 0.05, 0)
	a.arm("L", 1.0, lpos, (Vector3.UP * 0.8 + right * 0.6), -fwd * 0.9 + Vector3.UP * 0.25, -right * 0.6 + Vector3.DOWN, 0.75, 0.15)
	var phase = fmod(t, 6.0)
	var rpos = chest + fwd * 0.38 + right * 0.18 - Vector3(0, 0.25, 0)
	if phase > 3.0:
		rpos = lpos + right * 0.05 + Vector3(0, 0.07, 0) + fwd * 0.01
	a.arm("R", 1.0, rpos, fwd + Vector3.UP * 0.2, -right * 0.6 + Vector3.DOWN * 0.4, right * 0.6 + Vector3.DOWN, 1.0, 0.5, 0.25 if phase > 3.0 else 1.0)
	# fan sits in the left palm
	var pp = a.palm_point("L")
	var eye = a.global_position + Vector3(0, 1.62, 0) + fwd * 0.08
	var to_eye = (eye - pp).normalized()
	var up = (Vector3.UP * 0.8 + right * 0.6).normalized()
	var x = up.cross(to_eye).normalized()
	var y = to_eye.cross(x).normalized()
	fan.global_transform = Transform3D(Basis(x, y, to_eye), pp + to_eye * 0.012)
	var shots = [[1.5, "h1_side", a.global_position + right * 0.9 + fwd * 0.6 + Vector3(0, 1.3, 0), chest + fwd * 0.25], [2.4, "h2_fp", eye, center + Vector3(0, 0.0, 0) - fwd * 0.2], [4.5, "h3_pinch_side", a.global_position + right * 0.9 + fwd * 0.6 + Vector3(0, 1.3, 0), chest + fwd * 0.25], [5.4, "h4_pinch_fp", eye, center - fwd * 0.2]]
	for s in shots:
		if t > s[0] - 0.5 and t < s[0]:
			cam.global_position = s[2]
			cam.look_at(s[3])
		if t >= s[0] and not has_meta(s[1]):
			set_meta(s[1], true)
			get_viewport().get_texture().get_image().save_png(out.path_join(s[1] + ".png"))
	if t > 5.8:
		get_tree().quit()

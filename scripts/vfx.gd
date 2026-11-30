extends RefCounted
## Flipbook effects rendered offline in Python (tools/vfx/make_vfx.py) and played on the table.
const SHADER := preload("res://shaders/vfx.gdshader")
const COLORED := ["shield", "poison", "victory"]
static var sheets := {}

## Plays effect `name` at `pos`. `flat` lays it on the table, otherwise it faces the camera.
static func play(parent: Node, name: String, pos: Vector3, size: float, tint := Color(1, 1, 1), dur := 0.9, flat := false, up := Vector3.FORWARD) -> MeshInstance3D:
	if not sheets.has(name):
		sheets[name] = load("res://assets/vfx/%s.png" % name)
	var mi = MeshInstance3D.new()
	var q = QuadMesh.new()
	q.size = Vector2(size, size)
	mi.mesh = q
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m = ShaderMaterial.new()
	m.shader = SHADER
	m.set_shader_parameter("sheet", sheets[name])
	m.set_shader_parameter("tint", tint)
	m.set_shader_parameter("colored", COLORED.has(name))
	m.set_shader_parameter("billboard", not flat)
	m.render_priority = 10
	mi.material_override = m
	parent.add_child(mi)
	mi.global_position = pos
	if flat:
		# lie on the table, its top towards `up`
		var z = Vector3.UP
		var y = up.normalized()
		mi.global_transform.basis = Basis(y.cross(z).normalized(), y, z)
	var tw = mi.create_tween()
	tw.tween_method(func(f: float): m.set_shader_parameter("frame", f), 0.0, 47.99, dur)
	tw.tween_callback(mi.queue_free)
	return mi

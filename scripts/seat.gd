extends Node3D
## One player at the table. The left palm faces up and the cards float above it; the right hand points
## and an energy beam from the fingertip lifts, carries, flips and places the cards. Nobody touches a card.
const CW := 0.165
const CH := 0.231

var body
var duel
var me = false
var dir = Vector3.FORWARD
var fwd = Vector3.FORWARD
var right = Vector3.RIGHT
var center = Vector3.ZERO
var fan_root: Node3D
var fan: Array = []
var fan_scale = 0.5
var hover = -1
var sel = -1
var speed = 1.0
var cam_ref: Camera3D = null
var t = 0.0
var color = Color(1.0, 0.8, 0.4)
var aim = null                  # world point the right hand points at, or null to rest
var beam_to = null              # world point the beam reaches, or null for no beam
var beam: MeshInstance3D
var beam_im: ImmediateMesh
var end_glow: MeshInstance3D
var noise = FastNoiseLite.new()
var tip_glow: MeshInstance3D
var palm_ring: MeshInstance3D
var palm_light: OmniLight3D
var beam_mat: StandardMaterial3D
var hand_pos = Vector3.ZERO

func setup(d, b, c: Vector3, seat_dir: Vector3, is_me: bool) -> void:
	duel = d
	body = b
	me = is_me
	center = c
	dir = seat_dir
	fwd = -dir
	right = fwd.cross(Vector3.UP).normalized()
	fan_scale = 0.6 if me else 0.46
	color = Color(1.0, 0.78, 0.35) if me else G.SP[body.species].c
	body.enable_ik()
	body.ik_manual = true
	body.set_state("sit_idle")
	fan_root = Node3D.new()
	duel.add_child(fan_root)
	t = randf() * 10.0
	_fx()

func _glow_mat(c: Color, e: float, alpha := 1.0) -> StandardMaterial3D:
	var m = StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.albedo_color = Color(c.r * e, c.g * e, c.b * e, alpha)
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m

func _fx() -> void:
	beam_im = ImmediateMesh.new()
	beam = MeshInstance3D.new()
	beam.mesh = beam_im
	beam_mat = StandardMaterial3D.new()
	beam_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	beam_mat.vertex_color_use_as_albedo = true
	beam_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	beam_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	beam_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	beam_mat.no_depth_test = false
	beam.material_override = beam_mat
	beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	duel.add_child(beam)
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	noise.frequency = 0.5
	noise.seed = randi()
	end_glow = MeshInstance3D.new()
	var es = SphereMesh.new()
	es.radius = 0.008
	es.height = 0.016
	end_glow.mesh = es
	end_glow.material_override = _glow_mat(color.lerp(Color.WHITE, 0.3), 3.0, 0.9)
	end_glow.visible = false
	duel.add_child(end_glow)
	tip_glow = MeshInstance3D.new()
	var sm = SphereMesh.new()
	sm.radius = 0.006 if me else 0.012
	sm.height = sm.radius * 2.0
	tip_glow.mesh = sm
	tip_glow.material_override = _glow_mat(color.lerp(Color.WHITE, 0.5), 4.0)
	tip_glow.visible = false
	duel.add_child(tip_glow)
	palm_ring = MeshInstance3D.new()
	var tm = TorusMesh.new()
	tm.inner_radius = 0.035
	tm.outer_radius = 0.042
	tm.rings = 32
	palm_ring.mesh = tm
	palm_ring.material_override = _glow_mat(color, 2.5, 0.8)
	duel.add_child(palm_ring)
	palm_light = OmniLight3D.new()
	palm_light.light_color = color
	palm_light.light_energy = 0.6
	palm_light.omni_range = 0.6
	duel.add_child(palm_light)

func chest() -> Vector3:
	return body.global_position + Vector3(0, 1.08, 0)

func eye() -> Vector3:
	var h = body.skel.global_transform * body.skel.get_bone_global_pose(body.skel.find_bone("DEF-head")).origin
	return h + fwd * 0.04 + Vector3(0, 0.1, 0)

func rest_pos() -> Vector3:
	return chest() + fwd * 0.32 + right * 0.17 + Vector3(0, -0.12, 0)

func finger_tip() -> Vector3:
	var sk: Skeleton3D = body.skel
	var g = sk.get_bone_global_pose(body.bidx["f_index.03.R"])
	return sk.global_transform * (g.origin + g.basis.y.normalized() * 0.03)

func _process(delta: float) -> void:
	t += delta
	var breathe = sin(t * 1.7) * 0.006
	# left hand: open palm up; the fan floats above it facing this player's eyes
	var palm_pos: Vector3
	var fan_t: Transform3D
	# your hands follow your eyes, not the camera, so they stay at the seat while the camera flies above the table
	var view: Transform3D = duel.seat_view() if me and cam_ref else Transform3D()
	if me and cam_ref:
		var cb: Basis = view.basis
		var fpos = view.origin + cb * Vector3(-0.115, -0.1 + breathe, -0.3)
		var z = (view.origin - fpos).normalized()
		var upv = (cb.y * 0.92 + cb.x * 0.38).normalized()
		var x0 = upv.cross(z).normalized()
		var y0 = z.cross(x0).normalized()
		fan_t = Transform3D(Basis(x0, y0, z), fpos)
		palm_pos = fpos - y0 * 0.095 - z * 0.03
		body.arm("L", 1.0, palm_pos, fwd * 0.7 + right * 0.4, Vector3.UP, Vector3.DOWN - right * 0.3, 0.05, 0.1)
	else:
		palm_pos = chest() + fwd * 0.2 - right * 0.06 + Vector3(0, 0.0 + breathe, 0)
		body.arm("L", 1.0, palm_pos, fwd * 0.8 + right * 0.3, Vector3.UP, Vector3.DOWN - fwd * 0.5 - right * 0.3, 0.05, 0.1)
		var fpos2 = palm_pos + Vector3(0, 0.13, 0)
		var z2 = (eye() - fpos2).normalized()
		var x2 = Vector3.UP.cross(z2).normalized()
		var y2 = z2.cross(x2).normalized()
		fan_t = Transform3D(Basis(x2, y2, z2), fpos2)
	# right hand: rests, or points at whatever the beam is touching
	var target_hand = rest_pos()
	var fing = fwd + right * 0.1
	var palm = Vector3.DOWN
	var curl = 0.55
	var index = -1.0
	if me and cam_ref:
		# your right hand stays low on the right of the view and only turns to point
		var cb2: Basis = view.basis
		target_hand = view.origin + cb2 * Vector3(0.15, -0.2, -0.34)
	if aim != null:
		var to = (aim - chest()).normalized()
		if not (me and cam_ref):
			target_hand = chest() + to * 0.36 + right * 0.08 - Vector3(0, 0.08, 0)
		fing = (aim - target_hand).normalized()
		palm = Vector3.DOWN.lerp(-right, 0.4)
		curl = 1.1
		index = 0.0
	hand_pos = hand_pos.lerp(target_hand, min(1.0, delta * 10.0)) if hand_pos != Vector3.ZERO else target_hand
	body.arm("R", 1.0, hand_pos, fing, palm, right * 0.7 + Vector3.DOWN * 0.6, curl, 0.45 if aim != null else 0.3, index)
	body.ik_step(delta)
	fan_root.global_transform = fan_t
	palm_ring.global_position = body.palm_point("L") + Vector3(0, 0.03, 0)
	palm_ring.rotation = Vector3(0, t * 1.5, 0)
	palm_ring.scale = Vector3.ONE * (1.0 + sin(t * 3.0) * 0.08)
	palm_light.global_position = palm_ring.global_position + Vector3(0, 0.04, 0)
	_layout()
	_beam()

## A soft, curving thread of energy with electric filaments crackling around it.
func _beam() -> void:
	beam_im.clear_surfaces()
	var on = beam_to != null
	tip_glow.visible = on
	end_glow.visible = on
	if not on:
		return
	var cam = get_viewport().get_camera_3d()
	if cam == null:
		return
	var a = finger_tip()
	var b: Vector3 = beam_to
	var L = max(0.02, a.distance_to(b))
	var dv = (b - a) / L
	var side = dv.cross(Vector3.UP)
	if side.length() < 0.1:
		side = dv.cross(Vector3.RIGHT)
	side = side.normalized()
	var upv = side.cross(dv).normalized()
	# the whole thread sways like something soft held in the air
	var bend = (side * sin(t * 2.1) * 0.55 + upv * (0.75 + cos(t * 1.6) * 0.35)) * L * 0.22
	var p1 = a + dv * L * 0.3 + bend
	var p2 = a + dv * L * 0.72 + bend * 0.55 + side * sin(t * 2.9 + 1.0) * L * 0.07
	var k = 0.55 if me else 1.0
	var core = color.lerp(Color.WHITE, 0.55)
	beam_im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	_strand(cam, a, p1, p2, b, side, upv, 0.0016 * k, L * 0.006, 3.0, 0.0, Color(core.r * 2.2, core.g * 2.2, core.b * 2.2, 1.0))
	_strand(cam, a, p1, p2, b, side, upv, 0.0055 * k, L * 0.01, 3.0, 0.0, Color(color.r, color.g, color.b, 0.28))
	for f in 3:
		var flick = noise.get_noise_2d(f * 40.0, t * 9.0)
		if flick > -0.15:
			_strand(cam, a, p1, p2, b, side, upv, 0.0009 * k, L * (0.03 + f * 0.012), 22.0 + f * 6.0, 100.0 + f * 37.0, Color(color.r * 2.0, color.g * 2.0, color.b * 2.0, clamp(0.4 + flick, 0.0, 1.0)))
	beam_im.surface_end()
	tip_glow.global_position = a
	tip_glow.scale = Vector3.ONE * (1.0 + sin(t * 20.0) * 0.3)
	end_glow.global_position = b
	end_glow.scale = Vector3.ONE * (1.2 + sin(t * 17.0) * 0.4) * (0.6 if me else 1.0)

func _bez(a: Vector3, b: Vector3, c: Vector3, d: Vector3, u: float) -> Vector3:
	var v = 1.0 - u
	return a * v * v * v + b * 3.0 * v * v * u + c * 3.0 * v * u * u + d * u * u * u

func _strand(cam: Camera3D, a: Vector3, p1: Vector3, p2: Vector3, b: Vector3, side: Vector3, upv: Vector3, width: float, amp: float, freq: float, seed: float, col: Color) -> void:
	var n = 34
	var pts: Array = []
	for i in n + 1:
		var u = float(i) / n
		var env = sin(u * PI) * (0.6 + 0.4 * u)
		var off = side * noise.get_noise_2d(i * 0.55 + seed, t * freq) + upv * noise.get_noise_2d(i * 0.55 + seed + 57.0, t * freq)
		pts.append(_bez(a, p1, p2, b, u) + off * amp * env)
	var cp = cam.global_position
	for i in n:
		var pa: Vector3 = pts[i]
		var pb: Vector3 = pts[i + 1]
		var tan = (pb - pa).normalized()
		var wa = tan.cross((cp - pa).normalized()).normalized() * width * (0.55 + 0.45 * sin(float(i) / n * PI))
		var wb = tan.cross((cp - pb).normalized()).normalized() * width * (0.55 + 0.45 * sin(float(i + 1) / n * PI))
		var ca = col
		var cb = col
		ca.a *= clamp(float(i) / 3.0, 0.2, 1.0)
		cb.a *= clamp(float(i + 1) / 3.0, 0.2, 1.0)
		beam_im.surface_set_color(ca)
		beam_im.surface_add_vertex(pa - wa)
		beam_im.surface_set_color(ca)
		beam_im.surface_add_vertex(pa + wa)
		beam_im.surface_set_color(cb)
		beam_im.surface_add_vertex(pb - wb)
		beam_im.surface_set_color(ca)
		beam_im.surface_add_vertex(pa + wa)
		beam_im.surface_set_color(cb)
		beam_im.surface_add_vertex(pb + wb)
		beam_im.surface_set_color(cb)
		beam_im.surface_add_vertex(pb - wb)

func _layout() -> void:
	var n = fan.size()
	# The card being pointed at (or the chosen one) rises above the fan without covering the tops of the
	# others, so every card always shows a strip you can still point at; its neighbours slide aside.
	var focus = hover if hover >= 0 and hover < n else (sel if sel >= 0 and sel < n else -1)
	var gap = 0.036 if me else 0.027
	for i in n:
		var c: Node3D = fan[i]
		var off = i - (n - 1) * 0.5
		var lift = sin(t * 1.6 + i * 0.9) * 0.003
		var ang = -off * (0.09 if me else 0.13)
		var x = off * gap
		var z = off * 0.0016
		var sc = fan_scale
		if focus >= 0:
			if i == focus:
				ang *= 0.3
				z = 0.03
				sc *= 1.06 if me else 1.1
				lift += 0.062 if me else 0.03
			elif i < focus:
				x -= 0.03
			else:
				x += 0.03
		if i == sel and i != focus:
			lift += 0.035
			z += 0.012
		var target = Transform3D(Basis(Vector3(0, 0, 1), ang).scaled(Vector3.ONE * sc), Vector3(x, 0.045 - abs(off) * 0.004 + lift, z))
		c.transform = c.transform.interpolate_with(target, 0.25)
	if me and hover >= 0 and hover < n and aim == null:
		# touch the card's right edge so the glow never covers the art
		beam_to = fan[hover].global_transform * Vector3(CW * 0.5, -CH * 0.08, 0.002)
	elif me and beam_to != null and aim == null:
		beam_to = null

func add_to_fan(c: Node3D) -> void:
	var gt = c.global_transform
	if c.get_parent():
		c.get_parent().remove_child(c)
	fan_root.add_child(c)
	c.global_transform = gt
	fan.append(c)

func _q(b: Basis) -> Quaternion:
	return Quaternion(b.orthonormalized())

## Energy carries a card along an arc from its current transform to `to`, the hand pointing at it all the way.
func _levitate(c: Node3D, to: Transform3D, dur: float, height := 0.12, spin := 0.0) -> void:
	var from = c.global_transform
	var s0 = from.basis.get_scale().x
	var s1 = to.basis.get_scale().x
	var q0 = _q(from.basis)
	var q1 = _q(to.basis)
	var tw = create_tween()
	tw.tween_method(func(k: float):
		var e = k * k * (3.0 - 2.0 * k)
		var p = from.origin.lerp(to.origin, e) + Vector3(0, sin(e * PI) * height, 0)
		var q = q0.slerp(q1, e)
		if spin != 0.0:
			q = q * Quaternion(Vector3(0, 1, 0), sin(e * PI) * spin)
		c.global_transform = Transform3D(Basis(q).scaled(Vector3.ONE * lerp(s0, s1, e)), p)
		aim = p
		beam_to = p, 0.0, 1.0, dur / speed)
	await tw.finished

func _land_fx(p: Vector3) -> void:
	var ring = MeshInstance3D.new()
	var tm = TorusMesh.new()
	tm.inner_radius = 0.1
	tm.outer_radius = 0.115
	tm.rings = 48
	ring.mesh = tm
	var m = _glow_mat(color, 3.0, 0.9)
	ring.material_override = m
	duel.add_child(ring)
	ring.global_position = p + Vector3(0, 0.004, 0)
	ring.scale = Vector3.ONE * 0.4
	var tw = ring.create_tween().set_parallel(true)
	tw.tween_property(ring, "scale", Vector3.ONE * 1.6, 0.45).set_ease(Tween.EASE_OUT)
	tw.tween_property(m, "albedo_color:a", 0.0, 0.45)
	tw.chain().tween_callback(ring.queue_free)
	var pa = CPUParticles3D.new()
	pa.one_shot = true
	pa.explosiveness = 1.0
	pa.amount = 26
	pa.lifetime = 0.6
	pa.direction = Vector3.UP
	pa.spread = 70.0
	pa.initial_velocity_min = 0.25
	pa.initial_velocity_max = 0.6
	pa.gravity = Vector3(0, -0.4, 0)
	pa.scale_amount_min = 0.5
	pa.scale_amount_max = 1.2
	var qm = SphereMesh.new()
	qm.radius = 0.004
	qm.height = 0.008
	qm.material = _glow_mat(color.lerp(Color.WHITE, 0.3), 4.0)
	pa.mesh = qm
	duel.add_child(pa)
	pa.global_position = p + Vector3(0, 0.01, 0)
	pa.emitting = true
	get_tree().create_timer(1.0).timeout.connect(pa.queue_free)

func _release() -> void:
	aim = null
	beam_to = null

## Pull a card out of the floating fan with the beam and set it face down in this player's slot.
func play_from_fan(i: int, slot: Vector3, face_down: Basis) -> Node3D:
	var c: Node3D = fan[i]
	# point at it, lift it out of the fan
	aim = c.global_position
	beam_to = c.global_position
	G.sfx.play("whoosh" if G.sfx.lib.has("whoosh") else "card_slide", -10.0)
	await get_tree().create_timer(0.18 / speed).timeout
	fan.remove_at(i)
	if sel == i: sel = -1
	hover = -1
	var gt = c.global_transform
	c.get_parent().remove_child(c)
	duel.add_child(c)
	c.global_transform = gt
	var lifted = Transform3D(gt.basis, gt.origin + (center - gt.origin).normalized() * 0.08 + Vector3(0, 0.06, 0))
	await _levitate(c, lifted, 0.22, 0.0)
	G.sfx.play("card_slide", -6.0 if not me else -3.0)
	await _levitate(c, Transform3D(face_down, slot + Vector3(0, 0.05, 0)), 0.55, 0.16, 1.2)
	await _levitate(c, Transform3D(face_down, slot), 0.14, 0.0)
	G.sfx.play("card_place", -2.0 if me else -5.0)
	_land_fx(slot)
	_release()
	return c

## Turn the card in the slot face up with the beam.
func flip(c: Node3D, face_up: Basis) -> void:
	var p0 = c.global_position
	aim = p0
	beam_to = p0
	await get_tree().create_timer(0.12).timeout
	var b0 = c.global_transform.basis.orthonormalized()
	var q0 = _q(b0)
	var q1 = _q(face_up)
	var tw = create_tween()
	tw.tween_method(func(k: float):
		var e = k * k * (3.0 - 2.0 * k)
		var p = p0 + Vector3(0, sin(e * PI) * 0.1, 0)
		c.global_transform = Transform3D(Basis(q0.slerp(q1, e)), p)
		aim = p
		beam_to = p, 0.0, 1.0, 0.42)
	await tw.finished
	G.sfx.play("card_flip", -4.0)
	_land_fx(p0)
	_release()

## Glide a card to a new place on the table (your field, or away to the discard).
func slide(c: Node3D, to: Transform3D, fade := false) -> void:
	await _levitate(c, to, 0.5, 0.06)
	_release()
	if fade:
		var tw2 = create_tween()
		tw2.tween_property(c, "scale", Vector3.ONE * 0.01, 0.3)
		await tw2.finished
		c.queue_free()
	else:
		_land_fx(to.origin)

## Pull the top card of this player's deck up into the floating fan.
func draw_from(pile_pos: Vector3, c: Node3D, face_down: Basis) -> void:
	if c.get_parent() == null:
		duel.add_child(c)
	c.global_transform = Transform3D(face_down, pile_pos + Vector3(0, 0.02, 0))
	var fb: Basis = fan_root.global_transform.basis.orthonormalized()
	var target = Transform3D(fb.scaled(Vector3.ONE * fan_scale), fan_root.global_position + fb.y * 0.05)
	await _levitate(c, target, 0.5, 0.12, 0.8)
	add_to_fan(c)
	G.sfx.play("card_slide", -10.0)
	_release()

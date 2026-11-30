extends Node3D
## One player at the table: a seated body whose hands really hold, pinch, carry, lay down and flip the cards.
const CW := 0.165
const CH := 0.231

var body
var duel
var me = false
var dir = Vector3.FORWARD     # from table centre towards this seat
var fwd = Vector3.FORWARD     # where the body faces (towards the table)
var right = Vector3.RIGHT
var center = Vector3.ZERO
var fan_root: Node3D
var fan: Array = []
var fan_scale = 0.5
var hover = -1
var sel = -1
var rh = null                  # active right-hand pose {pos, fing, palm, curl, thumb, index}
var carry = null               # {node, basis, scale}
var t = 0.0
var think = 0.0
var speed = 1.0
var cam_ref: Camera3D = null

func setup(d, b, c: Vector3, seat_dir: Vector3, is_me: bool) -> void:
	duel = d
	body = b
	me = is_me
	center = c
	dir = seat_dir
	fwd = -dir
	right = fwd.cross(Vector3.UP).normalized()
	fan_scale = 0.6 if me else 0.46
	body.enable_ik()
	body.ik_manual = true
	body.set_state("sit_idle")
	fan_root = Node3D.new()
	duel.add_child(fan_root)
	t = randf() * 10.0

func chest() -> Vector3:
	return body.global_position + Vector3(0, 1.08, 0)

func eye() -> Vector3:
	var h = body.skel.global_transform * body.skel.get_bone_global_pose(body.skel.find_bone("DEF-head")).origin
	return h + fwd * 0.04 + Vector3(0, 0.1, 0)

func hold_pos() -> Vector3:
	if me:
		return chest() + fwd * 0.27 - right * 0.11 + Vector3(0, 0.07, 0)
	return chest() + fwd * 0.16 - right * 0.05 + Vector3(0, 0.12, 0)

func rest_pos() -> Vector3:
	return center + dir * 0.82 + right * 0.2 + Vector3(0, 0.035, 0)

func _process(delta: float) -> void:
	t += delta
	var breathe = sin(t * 1.7) * 0.006
	var fan_t = null
	if me and cam_ref:
		# your fan sits low on the left of your view; the left hand holds it from below
		var cb: Basis = cam_ref.global_transform.basis
		var fpos = cam_ref.global_position + cb * Vector3(-0.115, -0.115 + breathe, -0.3)
		var z = (cam_ref.global_position - fpos).normalized()
		var upv = (cb.y * 0.92 + cb.x * 0.38).normalized()
		var x0 = upv.cross(z).normalized()
		var y0 = z.cross(x0).normalized()
		fan_t = Transform3D(Basis(x0, y0, z), fpos)
		body.arm("L", 1.0, fpos - z * 0.035 - y0 * 0.03 + x0 * 0.01, y0 * 0.8 + x0 * 0.4, z, -right * 0.7 + Vector3.DOWN, 0.1, 0.7)
	else:
		var lp = hold_pos() + Vector3(0, breathe, 0) + right * sin(t * 0.6) * 0.004
		body.arm("L", 1.0, lp, Vector3.UP * 0.9 + right * 0.45, -fwd * 0.85 + Vector3.UP * 0.3, Vector3.DOWN - fwd * 0.6 - right * 0.25, 0.1, 0.7)
	if rh == null:
		var rp = rest_pos() + Vector3(0, breathe * 0.5, 0)
		body.arm("R", 1.0, rp, fwd + right * 0.15, Vector3.DOWN, right * 0.7 + Vector3.DOWN * 0.6, 0.55, 0.3)
	else:
		body.arm("R", 1.0, rh.pos, rh.fing, rh.palm, right * 0.7 + Vector3.DOWN * 0.6, rh.curl, rh.thumb, rh.get("index", -1.0))
	body.ik_step(delta)
	if fan_t != null:
		fan_root.global_transform = fan_t
		_layout()
		_carry_update()
		return
	# the fan rests in the left palm, cards facing this player's eyes
	var pp = body.palm_point("L")
	var to_eye = (eye() - pp).normalized()
	var up = (Vector3.UP * 0.9 + right * 0.45).normalized()
	var x = up.cross(to_eye).normalized()
	var y = to_eye.cross(x).normalized()
	fan_root.global_transform = Transform3D(Basis(x, y, to_eye), pp + to_eye * 0.05 + y * 0.012)
	_layout()
	_carry_update()

func _carry_update() -> void:
	if carry != null:
		var n: Node3D = carry.node
		var b: Basis = carry.basis
		var s: float = carry.scale
		var p = body.pinch_point("R") - b.x * CW * s * 0.32 - b.y * CH * s * 0.36
		n.global_transform = Transform3D(b.scaled(Vector3.ONE * s), p)

func _layout() -> void:
	var n = fan.size()
	for i in n:
		var c: Node3D = fan[i]
		var off = i - (n - 1) * 0.5
		var lift = 0.0
		if i == hover:
			lift = 0.022
		if i == sel:
			lift = 0.045
		var target = Transform3D(Basis(Vector3(0, 0, 1), -off * 0.13).scaled(Vector3.ONE * fan_scale), Vector3(off * 0.026, 0.045 - abs(off) * 0.004 + lift, off * 0.0016))
		c.transform = c.transform.interpolate_with(target, 0.3)

func add_to_fan(c: Node3D) -> void:
	var gt = c.global_transform
	if c.get_parent():
		c.get_parent().remove_child(c)
	fan_root.add_child(c)
	c.global_transform = gt
	fan.append(c)

## Animate the right hand through a list of poses; each step: [pos, fing, palm, curl, thumb, index, seconds]
func hand_path(steps: Array) -> void:
	var from = rh if rh != null else {"pos": body.pinch_point("R"), "fing": fwd, "palm": Vector3.DOWN, "curl": 0.55, "thumb": 0.3, "index": -1.0}
	for s in steps:
		var to = {"pos": s[0], "fing": s[1], "palm": s[2], "curl": s[3], "thumb": s[4], "index": s[5]}
		var f0 = from.duplicate()
		var tw = create_tween()
		tw.tween_method(func(k: float):
			var e = k * k * (3.0 - 2.0 * k)
			rh = {"pos": f0.pos.lerp(to.pos, e) + Vector3(0, sin(e * PI) * s[7] if s.size() > 7 else 0.0, 0), "fing": f0.fing.lerp(to.fing, e), "palm": f0.palm.lerp(to.palm, e), "curl": lerp(f0.curl, to.curl, e), "thumb": lerp(f0.thumb, to.thumb, e), "index": lerp(f0.index if f0.index >= 0 else f0.curl, to.index if to.index >= 0 else to.curl, e)}, 0.0, 1.0, s[6] / speed)
		await tw.finished
		from = to

func release_hand() -> void:
	await hand_path([[rest_pos(), fwd + right * 0.15, Vector3.DOWN, 0.55, 0.3, -1.0, 0.32]])
	rh = null

func _card_corner(c: Node3D) -> Vector3:
	return c.global_transform * Vector3(CW * 0.32, CH * 0.36, 0)

func _carry_basis_lerp(from: Basis, to: Basis, k: float) -> Basis:
	return Basis(Quaternion(from.orthonormalized()).slerp(Quaternion(to.orthonormalized()), k))

## Pinch a card out of the fan and lay it face down in this player's slot.
func play_from_fan(i: int, slot: Vector3, face_down: Basis) -> Node3D:
	var c: Node3D = fan[i]
	fan.remove_at(i)
	if sel == i: sel = -1
	hover = -1
	var corner = _card_corner(c)
	var cb: Basis = c.global_transform.basis.orthonormalized()
	await hand_path([[corner + cb.z * 0.03, cb.y, -cb.z, 0.2, 0.1, 0.05, 0.22], [corner, cb.y, -cb.z, 0.75, 0.55, 0.32, 0.12]])
	# pinched: the card now follows the fingertips
	var gt = c.global_transform
	c.get_parent().remove_child(c)
	duel.add_child(c)
	c.global_transform = gt
	carry = {"node": c, "basis": cb, "scale": fan_scale}
	G.sfx.play("card_slide", -6.0 if not me else -3.0)
	var above = slot + Vector3(0, 0.09, 0)
	var tw = create_tween()
	tw.tween_method(func(k: float):
		var e = k * k * (3.0 - 2.0 * k)
		if carry != null:
			carry.basis = _carry_basis_lerp(cb, face_down, e)
			carry.scale = lerp(fan_scale, 1.0, e), 0.0, 1.0, 0.5 / speed)
	var pinch_to = slot + face_down.x * CW * 0.32 + face_down.y * CH * 0.36
	await hand_path([[pinch_to + Vector3(0, 0.08, 0), face_down.y.lerp(fwd, 0.3), Vector3.DOWN, 0.75, 0.55, 0.32, 0.5, 0.07], [pinch_to + Vector3(0, 0.012, 0), face_down.y.lerp(fwd, 0.3), Vector3.DOWN, 0.75, 0.55, 0.32, 0.14]])
	carry = null
	c.global_transform = Transform3D(face_down, slot)
	G.sfx.play("card_place", -2.0 if me else -5.0)
	await hand_path([[pinch_to + Vector3(0, 0.05, 0), fwd, Vector3.DOWN, 0.25, 0.1, 0.1, 0.12]])
	release_hand()
	return c

## Turn the card in the slot face up with the right hand.
func flip(c: Node3D, face_up: Basis) -> void:
	var b0: Basis = c.global_transform.basis.orthonormalized()
	var p0 = c.global_position
	var grab = p0 + b0.x * CW * 0.45
	await hand_path([[grab + Vector3(0, 0.03, 0), fwd, Vector3.DOWN, 0.4, 0.2, 0.2, 0.22], [grab + Vector3(0, 0.008, 0), fwd, Vector3.DOWN, 0.75, 0.55, 0.32, 0.08]])
	var tw = create_tween()
	tw.tween_method(func(k: float):
		var e = k * k * (3.0 - 2.0 * k)
		var b = _carry_basis_lerp(b0, face_up, e)
		c.global_transform = Transform3D(b, p0 + Vector3(0, sin(e * PI) * 0.07, 0))
		rh = {"pos": p0 + b.x * CW * 0.45 + Vector3(0, sin(e * PI) * 0.07 + 0.008, 0), "fing": fwd, "palm": Vector3.DOWN.lerp(Vector3.UP, e * 0.6), "curl": 0.75, "thumb": 0.55, "index": 0.32}, 0.0, 1.0, 0.36)
	await tw.finished
	G.sfx.play("card_flip", -4.0)
	release_hand()

## Slide a card on the table to a new place (to your field, to the discard pile).
func slide(c: Node3D, to: Transform3D, fade := false) -> void:
	var p0 = c.global_position
	await hand_path([[p0 + Vector3(0, 0.025, 0), fwd, Vector3.DOWN, 0.2, 0.1, 0.1, 0.2]])
	var from = c.global_transform
	var tw = create_tween()
	tw.tween_method(func(k: float):
		var e = k * k * (3.0 - 2.0 * k)
		var p = from.origin.lerp(to.origin, e) + Vector3(0, sin(e * PI) * 0.02, 0)
		c.global_transform = Transform3D(_carry_basis_lerp(from.basis, to.basis, e), p)
		rh = {"pos": p + Vector3(0, 0.025, 0), "fing": fwd, "palm": Vector3.DOWN, "curl": 0.2, "thumb": 0.1, "index": 0.1}, 0.0, 1.0, 0.45)
	await tw.finished
	G.sfx.play("card_slide", -10.0)
	release_hand()
	if fade:
		var tw2 = create_tween()
		tw2.tween_property(c, "scale", Vector3.ONE * 0.01, 0.25)
		await tw2.finished
		c.queue_free()

## Take the top card of this player's deck pile into the fan.
func draw_from(pile_pos: Vector3, c: Node3D, face_down: Basis) -> void:
	c.global_transform = Transform3D(face_down, pile_pos + Vector3(0, 0.02, 0))
	var pinch_to = pile_pos + face_down.x * CW * 0.32 + face_down.y * CH * 0.36
	await hand_path([[pinch_to + Vector3(0, 0.05, 0), fwd, Vector3.DOWN, 0.3, 0.1, 0.1, 0.3], [pinch_to + Vector3(0, 0.022, 0), fwd, Vector3.DOWN, 0.75, 0.55, 0.32, 0.1]])
	carry = {"node": c, "basis": face_down, "scale": 1.0}
	var fb: Basis = fan_root.global_transform.basis.orthonormalized()
	var tw = create_tween()
	tw.tween_method(func(k: float):
		var e = k * k * (3.0 - 2.0 * k)
		if carry != null:
			carry.basis = _carry_basis_lerp(face_down, fb, e)
			carry.scale = lerp(1.0, fan_scale, e), 0.0, 1.0, 0.45 / speed)
	var near_fan = fan_root.global_position + fb.y * 0.05 + fb.x * 0.06
	await hand_path([[near_fan, fb.y, -fb.z, 0.75, 0.55, 0.32, 0.45, 0.05]])
	carry = null
	add_to_fan(c)
	G.sfx.play("card_slide", -10.0)
	release_hand()

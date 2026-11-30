extends CharacterBody3D
## First-person walker for the cantina (mouse/keyboard, gamepad, or the touch stick + look drag).
var cam: Camera3D
var yaw = 0.0
var pitch = 0.0
var active = false
var step_t = 0.0
var touch_move = Vector2.ZERO
var touch_look = Vector2.ZERO

func _ready() -> void:
	var cs = CollisionShape3D.new()
	var cap = CapsuleShape3D.new()
	cap.radius = 0.3
	cap.height = 1.7
	cs.shape = cap
	cs.position.y = 0.85
	add_child(cs)
	cam = Camera3D.new()
	cam.fov = 66
	cam.near = 0.03
	cam.position = Vector3(0, 1.62, 0)
	add_child(cam)

func place(pos: Vector3, look_yaw: float) -> void:
	global_position = pos
	yaw = look_yaw
	pitch = -0.05
	_apply()

func _apply() -> void:
	rotation = Vector3(0, yaw, 0)
	cam.rotation = Vector3(pitch, 0, 0)

func _unhandled_input(e: InputEvent) -> void:
	if not active:
		return
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var s: float = G.save.get("sens", 1.0)
		yaw -= e.relative.x * 0.0025 * s
		pitch = clamp(pitch - e.relative.y * 0.0025 * s, -1.2, 1.2)
		_apply()

func _physics_process(delta: float) -> void:
	if not active:
		velocity = Vector3.ZERO
		return
	var mv = Input.get_vector("move_left", "move_right", "move_up", "move_down")
	if touch_move.length() > 0.05:
		mv = touch_move
	var la = Input.get_vector("look_left", "look_right", "look_up", "look_down")
	if la.length() > 0.1:
		yaw -= la.x * delta * 2.4
		pitch = clamp(pitch - la.y * delta * 1.8, -1.2, 1.2)
	if touch_look.length() > 0.0:
		yaw -= touch_look.x * 0.005
		pitch = clamp(pitch - touch_look.y * 0.004, -1.2, 1.2)
		touch_look = Vector2.ZERO
	_apply()
	var dir = (transform.basis * Vector3(mv.x, 0, mv.y))
	dir.y = 0
	var target = dir * 2.8
	velocity.x = lerp(velocity.x, target.x, min(1.0, delta * 10.0))
	velocity.z = lerp(velocity.z, target.z, min(1.0, delta * 10.0))
	velocity.y = 0
	move_and_slide()
	var sp = Vector2(velocity.x, velocity.z).length()
	if sp > 0.5:
		step_t -= delta * sp
		cam.position.y = 1.62 + sin(step_t * 4.5) * 0.02
		if step_t <= 0.0:
			step_t = 1.4
			G.sfx.play("step", -10.0, 0.15)

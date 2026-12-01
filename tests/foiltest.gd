extends Node3D
## Renders a card with and without the foil pass side by side, to check the foil only lights what it should.
func _ready() -> void:
	var cam = Camera3D.new()
	add_child(cam)
	cam.position = Vector3(0, 0, 0.6)
	var env = WorldEnvironment.new()
	var e = Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.1, 0.1, 0.12)
	e.fog_enabled = true
	e.fog_density = 0.3
	e.glow_enabled = true
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var l = DirectionalLight3D.new()
	add_child(l)
	l.rotation = Vector3(-0.6, 0.4, 0)
	env.environment = e
	add_child(env)
	var tex = load("res://assets/cards/doran.png")
	for k in 2:
		var mi = MeshInstance3D.new()
		var q = QuadMesh.new()
		q.size = Vector2(0.165, 0.231)
		mi.mesh = q
		var m = StandardMaterial3D.new()
		m.albedo_texture = tex
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		m.alpha_scissor_threshold = 0.5
		m.roughness = 0.4
		m.emission_enabled = true
		m.emission_texture = tex
		m.emission = Color(1, 1, 1)
		m.emission_energy_multiplier = 0.04
		m.metallic_specular = 0.2
		if k == 1:
			var f = ShaderMaterial.new()
			f.shader = load("res://shaders/foil.gdshader")
			f.set_shader_parameter("face", tex)
			f.set_shader_parameter("full", OS.get_environment("FULL") != "")
			f.set_shader_parameter("strength", 0.7)
			m.next_pass = f
		mi.material_override = m
		mi.position = Vector3(-0.1 + k * 0.2, 0, 0)
		add_child(mi)
	for i in 4:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT"))
	get_tree().quit()

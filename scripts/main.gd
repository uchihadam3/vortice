extends Node3D
## Flow: studio logo → title → lobby over the cantina → walk and talk → sit down and duel → back to the cantina.
const Cantina := preload("res://scripts/cantina.gd")
const FP := preload("res://scripts/fp.gd")
const Duel := preload("res://scripts/duel.gd")

var state := "boot"
var cantina
var fp
var duel = null
var last_duel := {}
var touch_mode := false
var near_id := ""
var dlg_queue: Array = []
var dlg_after := ""
var menu_t := 0.0
var menu_cam: Camera3D
var autotest := ""
var intro: Node = null
var at_t := 0.0
var at := {}

const TALK := {
	"mara": ["Ei, você é o humano novo! Eu sou a Mara.", "Aqui em Auren todo mundo resolve tudo no Vórtice. Até briga de vizinho.", "O Torneio de Porto Âmbar começa em 7 dias. Pra se inscrever, você precisa ganhar duelos aqui na cantina.", "A Kessa, aquela Vael de cristal na mesa da esquerda, adora ensinar novatos. Começa por ela. A mesa do meio joga em quatro, se tiver coragem."],
	"kessa": ["Um humano… Vocês brilham pouco, mas jogam com teimosia.", "Sente-se. Um contra um: quem juntar 5 cartas no campo vence."],
	"quatro": ["Gulo, a seu dispor. Tok-Ra e Ignis já estão sentados, falta um quarto.", "Mesa de quatro: quem juntar 4 cartas no campo leva a glória. E o orgulho dos outros."],
	"velamina": ["…Eu ouço os pensamentos de quem entra. Os seus estão barulhentos.", "Os boosters chegam na loja da praça quando o torneio abrir. Por enquanto, a loja está fechada."],
	"extra1": ["Tzk. A Rainha Kherra jogou aqui uma vez. Ninguém esquece."],
	"extra2": ["Shh. Estou contando as espécies que ela já mostrou."],
	"extra3": ["Pyrr não perde. Pyrr adia a vitória."],
	"extra4": ["Quer comprar uma carta rara? Não? Então não ouviu nada."],
}
const NAMES := {"mara": "Mara", "kessa": "Kessa", "quatro": "Gulo", "velamina": "Velâmina", "extra1": "Minerador Ossari", "extra2": "Jogadora Vael", "extra3": "Veterano Pyrr", "extra4": "Mascate Murk"}

func _ready() -> void:
	G.main = self
	_inputs()
	G.sfx = preload("res://scripts/sfx.gd").new()
	add_child(G.sfx)
	G.sfx.set_volumes(G.save.music, G.save.sfx)
	cantina = Cantina.new()
	add_child(cantina)
	fp = FP.new()
	add_child(fp)
	fp.place(Vector3(7.4, 0, 5.6), deg_to_rad(40))
	menu_cam = Camera3D.new()
	menu_cam.fov = 50
	add_child(menu_cam)
	G.hud = preload("res://scripts/hud.gd").new()
	add_child(G.hud)
	G.hud.menu_action.connect(_on_action)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--autotest="):
			autotest = a.substr(11)
	_intro()

func _act(name: String, events: Array) -> void:
	if not InputMap.has_action(name):
		InputMap.add_action(name, 0.2)
	for e in events:
		InputMap.action_add_event(name, e)

func _key(k: Key) -> InputEventKey:
	var e = InputEventKey.new()
	e.physical_keycode = k
	return e

func _ja(a: JoyAxis, v: float) -> InputEventJoypadMotion:
	var e = InputEventJoypadMotion.new()
	e.axis = a
	e.axis_value = v
	return e

func _jb(b: JoyButton) -> InputEventJoypadButton:
	var e = InputEventJoypadButton.new()
	e.button_index = b
	return e

func _inputs() -> void:
	_act("move_left", [_key(KEY_A), _key(KEY_LEFT), _ja(JOY_AXIS_LEFT_X, -1.0)])
	_act("move_right", [_key(KEY_D), _key(KEY_RIGHT), _ja(JOY_AXIS_LEFT_X, 1.0)])
	_act("move_up", [_key(KEY_W), _key(KEY_UP), _ja(JOY_AXIS_LEFT_Y, -1.0)])
	_act("move_down", [_key(KEY_S), _key(KEY_DOWN), _ja(JOY_AXIS_LEFT_Y, 1.0)])
	_act("look_left", [_ja(JOY_AXIS_RIGHT_X, -1.0)])
	_act("look_right", [_ja(JOY_AXIS_RIGHT_X, 1.0)])
	_act("look_up", [_ja(JOY_AXIS_RIGHT_Y, -1.0)])
	_act("look_down", [_ja(JOY_AXIS_RIGHT_Y, 1.0)])
	_act("interact", [_key(KEY_E), _key(KEY_ENTER), _key(KEY_SPACE), _jb(JOY_BUTTON_A)])
	_act("pause", [_key(KEY_ESCAPE), _jb(JOY_BUTTON_START)])

# ---------- intro & menu ----------
func _intro() -> void:
	state = "intro"
	G.hud.show_only([])
	G.hud.fade.color.a = 0.0
	intro = preload("res://scripts/intro.gd").new()
	add_child(intro)
	intro.done.connect(func():
		_to_menu()
		menu_cam.current = true
		var old = intro
		intro = null
		G.hud.fade.color.a = 1.0
		G.hud.fade_to(0.0, 0.9)
		old.queue_free())
	intro.start()

func _to_menu() -> void:
	state = "menu"
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	menu_cam.current = true
	fp.active = false
	G.hud.touch_ui.visible = false
	var b: Dictionary = G.hud.menu_btns
	b.play.text = "Novo jogo"
	b.cont.text = "Continuar" + (("  ·  %d vitória" if G.save.wins == 1 else "  ·  %d vitórias") % G.save.wins if G.save.wins > 0 else "")
	b.cont.disabled = not G.save.get("seen_intro", false)
	b.deck.text = "Baralho"
	b.world.text = "Mundo  ·  %dº no ranking" % G.world.my_rank()
	b.shop.text = "Loja  ·  %d ₳" % G.amber()
	b.opts.text = "Opções"
	b.quit.text = "Sair"
	b.foot.text = "WASD e mouse para andar · E para falar · clique nas cartas para jogar\nNo celular: analógico na esquerda, arraste para olhar, toque nas cartas"
	G.hud.show_only(["menu"])
	G.hud.fade_to(0.0, 0.6)
	G.sfx.music_on(true)
	G.sfx.ambience_on(true)
	b.play.grab_focus()

func _on_action(id: String) -> void:
	G.sfx.play("ui", -8.0, 0.0)
	match id:
		"play":
			# new game: choose your first deck, then the story starts in the cantina
			var st = preload("res://scripts/starter.gd").new()
			add_child(st)
			G.hud.show_only([])
			st.chosen.connect(func():
				G.save.seen_intro = false
				_enter_world(true))
			st.open()
		"cont":
			_enter_world(false)
		"deck":
			var db = preload("res://scripts/deckbuilder.gd").new()
			add_child(db)
			G.hud.show_only([])
			db.closed.connect(func(): G.hud.show_only(["menu"]))
			db.open()
		"world":
			var wv = preload("res://scripts/worldview.gd").new()
			add_child(wv)
			G.hud.show_only([])
			wv.closed.connect(func():
				G.hud.show_only(["menu"])
				G.hud.menu_btns.world.text = "Mundo  ·  %dº no ranking" % G.world.my_rank())
			wv.open()
		"shop":
			var sh = preload("res://scripts/shop.gd").new()
			add_child(sh)
			G.hud.show_only([])
			sh.closed.connect(func():
				G.hud.show_only(["menu"])
				G.hud.menu_btns.shop.text = "Loja  ·  %d ₳" % G.amber())
			sh.open()
		"opts":
			G.hud.show_only(["menu", "options"])
		"opts_close":
			G.hud.show_only(["menu"] if state == "menu" else ["world"])
			if state == "menu_pause":
				state = "world"
				_capture()
		"quit":
			get_tree().quit()
		"interact":
			_interact()
	if id.begins_with("choice:"):
		var c = id.substr(7)
		G.hud.hide_dialog()
		if c == "duel":
			_start_duel(dlg_after)
		else:
			state = "world"
			_capture()

func _capture() -> void:
	if not touch_mode and autotest == "":
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _enter_world(fresh: bool) -> void:
	await G.hud.fade_to(1.0, 0.4)
	state = "world"
	fp.cam.current = true
	fp.place(Vector3(7.4, 0, 5.6), deg_to_rad(40))
	fp.active = true
	G.hud.show_only(["world"])
	G.hud.touch_ui.visible = touch_mode
	G.hud.fade_to(0.0, 0.8)
	_capture()
	if fresh or not G.save.get("seen_intro", false):
		G.hud.objective.text = "Porto Âmbar · faltam 7 dias para o torneio\nFale com a Mara, perto da porta"
	else:
		G.hud.objective.text = "Desafie a Kessa (mesa da esquerda) ou a mesa de quatro (no meio)"

# ---------- talking ----------
func _nearest() -> String:
	var best = ""
	var bd = 2.3
	var fwd = -fp.cam.global_transform.basis.z
	for id in cantina.npcs:
		var n: Dictionary = cantina.npcs[id]
		var p: Vector3 = n.node.global_position
		var d = fp.global_position.distance_to(p)
		var to = (p - fp.global_position)
		to.y = 0
		if d < bd and to.normalized().dot(Vector3(fwd.x, 0, fwd.z).normalized()) > 0.5:
			bd = d
			best = id
	return best

func _talk_key(id: String) -> String:
	if id in ["gulo", "tokra", "ignis"]:
		return "quatro"
	return id

func _interact() -> void:
	if state == "dialog":
		_advance()
		return
	if state != "world" or near_id == "":
		return
	var k = _talk_key(near_id)
	dlg_queue = TALK.get(k, ["…"]).duplicate()
	dlg_after = k
	state = "dialog"
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var n = cantina.npcs[near_id].node
	n.react("Idle_Talking", 1.0)
	_advance()

func _advance() -> void:
	if dlg_queue.is_empty():
		G.hud.hide_dialog()
		if dlg_after == "mara":
			G.save.seen_intro = true
			G.persist()
			G.hud.objective.text = "Desafie a Kessa (mesa da esquerda) ou a mesa de quatro (no meio)"
		state = "world"
		_capture()
		return
	var line: String = dlg_queue.pop_front()
	G.hud.say(NAMES.get(dlg_after, ""), line)
	if dlg_queue.is_empty() and dlg_after in ["kessa", "quatro"]:
		G.hud.choices([["duel", "Sentar e jogar"], ["no", "Agora não"]])

# ---------- duel ----------
func _start_duel(kind: String) -> void:
	state = "duel"
	last_duel = {"kind": kind}
	fp.active = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	G.hud.show_only([])
	G.hud.touch_ui.visible = false
	var table: Dictionary
	var rivals: Array = []
	# the very first duel is the tutorial with Kessa
	var tutorial = not G.save.get("tutorial_done", false)
	if tutorial:
		kind = "kessa"
		last_duel = {"kind": kind}
	if kind == "kessa":
		table = cantina.tables.kessa
		rivals = [{"id": "kessa", "seat": 2, "node": cantina.npcs.kessa.node}]
	else:
		table = cantina.tables.quatro
		rivals = [{"id": "gulo", "seat": 1, "node": cantina.npcs.gulo.node}, {"id": "tokra", "seat": 2, "node": cantina.npcs.tokra.node}, {"id": "ignis", "seat": 3, "node": cantina.npcs.ignis.node}]
	duel = Duel.new()
	add_child(duel)
	duel.finished.connect(_end_duel)
	duel.tutorial = tutorial
	duel.start(fp.cam, table, 0, rivals)

func rematch() -> void:
	var kind = last_duel.get("kind", "kessa")
	_cleanup_duel()
	_start_duel(kind)

func _cleanup_duel() -> void:
	if duel:
		duel.queue_free()
		duel = null
	fp.cam.transform = Transform3D(Basis(), Vector3(0, 1.62, 0))
	for id in cantina.npcs:
		var n: Dictionary = cantina.npcs[id]
		if n.table != "":
			n.node.hold_cards(4, load("res://assets/cards/back.png"))

func _end_duel(_won: bool) -> void:
	await G.hud.fade_to(1.0, 0.4)
	var kind = last_duel.get("kind", "kessa")
	_cleanup_duel()
	var tp: Vector3 = cantina.tables[kind if kind == "kessa" else "quatro"].pos
	fp.place(tp + Vector3(0, 0, 2.1), 0.0)
	fp.active = true
	state = "world"
	G.hud.show_only(["world"])
	G.hud.touch_ui.visible = touch_mode
	G.hud.objective.text = "Vitórias: %d · Derrotas: %d\nDesafie de novo ou experimente a outra mesa" % [G.save.wins, G.save.losses]
	G.hud.fade_to(0.0, 0.6)
	_capture()

# ---------- loop ----------
func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch or e is InputEventScreenDrag:
		if not touch_mode:
			touch_mode = true
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			if state == "world":
				G.hud.touch_ui.visible = true
		if state == "world":
			G.hud.touch_input(e, fp)
	if state == "intro":
		return
	if e.is_action_pressed("interact") and (state == "world" or state == "dialog"):
		if state == "dialog" and G.hud.dlg.get_meta("choice").get_child_count() > 0:
			return
		_interact()
	elif state == "dialog" and ((e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT) or (e is InputEventScreenTouch and e.pressed)):
		if G.hud.dlg.get_meta("choice").get_child_count() == 0:
			_advance()
	elif e.is_action_pressed("pause"):
		if state == "world":
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			state = "menu_pause"
			G.hud.show_only(["world", "options"])
		elif state == "menu_pause":
			state = "world"
			G.hud.show_only(["world"])
			_capture()
	elif state == "world" and e is InputEventMouseButton and e.pressed and not touch_mode and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		_capture()

func _process(delta: float) -> void:
	if autotest != "":
		_autotest(delta)
	if state == "menu" or state == "intro":
		menu_t += delta
		var a = menu_t * 0.05
		menu_cam.global_position = Vector3(sin(a) * 6.5, 2.6 + sin(menu_t * 0.2) * 0.3, 3.5 + cos(a) * 2.5)
		menu_cam.look_at(Vector3(-1.0, 1.0, 0.0))
	if state == "world":
		near_id = _nearest()
		if near_id != "":
			var k = _talk_key(near_id)
			var verb = "Desafiar" if k in ["kessa", "quatro"] else "Falar com"
			G.hud.prompt.text = ("" if touch_mode else "E · ") + "%s %s" % [verb, NAMES.get(k, "")]
			G.hud.act_btn.text = verb
			G.hud.act_btn.visible = touch_mode
		else:
			G.hud.prompt.text = ""
			G.hud.act_btn.visible = false
		G.hud.dot.visible = not touch_mode

# ---------- automated screenshots (only with --autotest=<dir>) ----------
func _shot(n: String) -> void:
	get_viewport().get_texture().get_image().save_png(autotest.path_join(n + ".png"))
	print("[autotest] ", n, " state=", state)

func _once(k: String, cond: bool) -> bool:
	if cond and not at.has(k):
		at[k] = at_t
		return true
	return false

func _autotest(delta: float) -> void:
	at_t += delta
	if OS.get_environment("VORTICE_QUICK") != "" and not at.has("quick"):
		at.quick = true
		if OS.get_environment("VORTICE_FAST") != "":
			Engine.time_scale = 5.0
		for k in ["s1a", "s1", "s2", "m", "mt", "s3", "w", "s4", "walk", "s5", "d"]:
			at[k] = 0.0
		if intro:
			intro.queue_free()
			intro = null
		G.save.seen_rules = true
		G.save.tutorial_done = OS.get_environment("VORTICE_TUT") == ""
		_start_duel(OS.get_environment("VORTICE_TABLE") if OS.get_environment("VORTICE_TABLE") != "" else "kessa")
		return
	if _once("s1a", at_t > 1.5): _shot("01a_logo")
	if _once("s1", at_t > 4.5): _shot("01_logo")
	if intro and intro.phase == "cine":
		for k in [3, 7, 10, 13, 16]:
			if _once("c%d" % k, intro.t > k): _shot("01c_cine_%02d" % k)
	if _once("s2", intro != null and intro.phase == "wait"): _shot("02_title")
	if at.has("s2") and _once("m", at_t - at.s2 > 1.0 and state == "intro"): intro._finish()
	if _once("mt", state == "menu"): at.menu_t = at_t
	var mt = at.get("menu_t", 1e9)
	if _once("s3", state == "menu" and at_t > mt + 1.5): _shot("03_menu")
	if OS.get_environment("VORTICE_NEW") != "" and (state == "menu" or state == "world"):
		if _once("nw0", state == "menu" and at_t > mt + 1.0):
			_on_action("play")
		if _once("nw1", at_t > mt + 2.0): _shot("40_baralho_inicial")
		if _once("nw2", state == "world"):
			print("[autotest] inicial=", G.save.get("starter", ""), " deck=", G.save.deck.size(), " colecao=", G.collection().size())
			get_tree().quit()
		return
	if OS.get_environment("VORTICE_WORLD") != "" and state == "menu":
		if _once("wd0", at_t > mt + 1.0):
			for k in 14:
				G.world.next_day()
			_on_action("world")
		if _once("wd1", at_t > mt + 2.0): _shot("50_ranking")
		if _once("wd2", at_t > mt + 2.3):
			var wv = get_children().filter(func(n): return n.has_method("_gazeta"))[0]
			wv.tab = "gazeta"
			wv._refresh()
		if _once("wd3", at_t > mt + 3.0): _shot("51_gazeta")
		if _once("wd4", at_t > mt + 3.3):
			var wv2 = get_children().filter(func(n): return n.has_method("_gazeta"))[0]
			wv2.tab = "hall"
			wv2._refresh()
		if _once("wd5", at_t > mt + 4.0):
			_shot("52_hall")
			get_tree().quit()
		return
	if OS.get_environment("VORTICE_SHOP") != "" and state == "menu":
		if _once("sh0", at_t > mt + 1.0):
			G.save.amber = 1000
			_on_action("shop")
		if _once("sh1", at_t > mt + 2.0): _shot("30_loja")
		if _once("sh2", at_t > mt + 2.4):
			var shp = get_children().filter(func(n): return n.has_method("_buy"))[0]
			shp._buy("padrao", "", 100)
		for k in 8:
			if _once("sh3_%d" % k, at_t > mt + 3.0 + k * 0.7): _shot("31_abrir_%d" % k)
		if _once("sh4", at_t > mt + 9.5):
			print("[autotest] colecao=", G.collection().size(), " amber=", G.amber())
			get_tree().quit()
		return
	if OS.get_environment("VORTICE_DECK") != "" and state == "menu":
		if _once("db0", at_t > mt + 1.6):
			_on_action("deck")
		if _once("db1", at_t > mt + 2.6): _shot("20_deck")
		if _once("db2", at_t > mt + 3.0):
			var db = get_children().filter(func(n): return n.has_method("_auto_fill"))[0]
			db._set_sp("vae")
			db._add("sirena")
			db._add("sirena")
		if _once("db3", at_t > mt + 3.8): _shot("21_deck_vael")
		if _once("db4", at_t > mt + 4.2):
			var db2 = get_children().filter(func(n): return n.has_method("_auto_fill"))[0]
			db2.deck.clear()
			db2._auto_fill()
		if _once("db5", at_t > mt + 5.0): _shot("22_deck_full")
		if _once("db6", at_t > mt + 5.4):
			print("[autotest] deck=", G.save.get("deck", []).size())
			get_tree().quit()
		return
	if _once("w", at_t > mt + 2.0 and state == "menu"): _enter_world(true)
	if _once("s4", state == "world" and at_t > mt + 4.0): _shot("04_world")
	if _once("walk", at_t > mt + 4.2 and state == "world"):
		fp.place(Vector3(-5.5, 0, 3.6), 0.0)
		G.save.seen_rules = true
	if _once("s5", at_t > mt + 5.5 and state == "world"): _shot("05_kessa_prompt")
	if _once("d", at_t > mt + 6.0 and state == "world"):
		_start_duel(OS.get_environment("VORTICE_TABLE") if OS.get_environment("VORTICE_TABLE") != "" else "kessa")
	if state == "duel" and duel:
		if _once("s6", duel.state == "pick"): _shot("06_hand")
		if at.has("s6") and not at.has("dbgcam"):
			at.dbgcam = true
			var dc = Camera3D.new()
			dc.name = "dbgcam"
			dc.fov = 50
			add_child(dc)
		if duel.state == "pick" and at.has("s6") and duel.rounds == 1 and at_t - at.s6 > 0.2 and at_t - at.s6 < 1.6:
			duel.seats[0].hover = 1
			duel.rules_panel.visible = false
			duel._update_preview()
		if _once("s6b", at.has("s6") and at_t - at.s6 > 1.0): _shot("06b_hover")
		if duel.state == "pick" and at.has("s6") and at_t - at.s6 > 1.8:
			if not at.has("p%d" % duel.rounds):
				at["p%d" % duel.rounds] = at_t
				duel.auto_play()
		if duel.state == "prep" and not at.has("prep%d" % duel.rounds):
			at["prep%d" % duel.rounds] = at_t
		if duel.state == "prep" and at.has("prep%d" % duel.rounds) and at_t - at["prep%d" % duel.rounds] > 1.2 and not at.has("pd%d" % duel.rounds):
			at["pd%d" % duel.rounds] = true
			if duel.rounds == 2 or duel.rounds == 3:
				_shot("prep_%d" % duel.rounds)
				var dbg: Array = []
				for i in duel.seats[0].fan.size():
					var fm = duel.seats[0].fan[i].get_node("front").material_override
					dbg.append("%s:%s" % [duel.seats[0].fan[i].get_meta("id"), fm.albedo_color.r])
				print("[autotest] fan ", dbg, " cr=", duel.R.players[0].crystals)
			if duel.tut and duel.tut.forced != "":
				var fi = -1
				for k2 in duel.seats[0].fan.size():
					if duel.seats[0].fan[k2].get_meta("id") == duel.tut.forced:
						fi = k2
				duel.prep_done.emit(fi)
			else:
				duel.auto_prep()
		if duel.state == "show" and duel.banner.visible and duel.rounds <= 4:
			# a few frames of every step, so the effects can be checked
			var stp = ["Revela", "Efeitos", "Caça", "Número"].filter(func(w): return duel.b_steps.text.contains("[color=#f0c35a]" + w))
			var key = "b%d_%s" % [duel.rounds, stp[0] if stp.size() > 0 else "x"]
			if not at.has(key):
				at[key] = at_t
			var k2 = int((at_t - at[key]) / 0.45)
			if k2 <= 6 and not at.has(key + str(k2)):
				at[key + str(k2)] = true
				_shot("%s_%d" % [key, k2])
		if duel.state == "relic" and _once("relic", true): _shot("15_relic_choice")
		if duel.tut and duel.tut.panel.visible and duel.tut.panel.modulate.a > 0.95:
			var tk = "t_%d_%s" % [duel.rounds, duel.tut.title.text.left(14).replace(" ", "_").replace("!", "").replace(":", "")]
			if _once(tk + duel.tut.text.text.left(6), true): _shot(tk)
		if at.has("p1") and duel.state == "pick" and duel.rounds == 2 and _once("s7", true): _shot("16_round2")
		if duel.rounds == 3 and _once("s9", duel.state == "pick"): _shot("18_round3")
		if duel.state == "over" and _once("s10", true): _shot("19_result")
		if at.has("s10") and at_t - at.s10 > 1.0:
			print("[autotest] rounds=", duel.rounds, " scores=", range(duel.R.players.size()).map(func(k): return duel.R.total(k)))
			get_tree().quit()
	if state == "duel" and duel and OS.get_environment("VORTICE_ROUNDS") != "" and duel.rounds > int(OS.get_environment("VORTICE_ROUNDS")):
		get_tree().quit()
	if state == "duel" and duel and int(at_t / 20.0) != int((at_t - delta) / 20.0):
		print("[autotest] t=%d round=%d state=%s" % [at_t, duel.rounds, duel.state])
	if at_t > 2400.0:
		print("[autotest] timeout state=", state)
		get_tree().quit()

extends Node
## First-time tutorial: a big 3D card explained piece by piece, then two guided rounds against Kessa.
signal advanced
var d          # the duel
var layer: CanvasLayer
var panel: PanelContainer
var title: Label
var text: Label
var btn: Button
var arrow: Control
var target = null          # Vector2 on screen, or a Callable returning one
var big: Node3D = null     # the floating card
var forced := ""           # card id the player must play this round
const SCRIPT_NPC := {1: "recruta_vae", 2: "golem"}

func setup(duel) -> void:
	d = duel
	layer = CanvasLayer.new()
	layer.layer = 9
	add_child(layer)
	arrow = Control.new()
	arrow.set_anchors_preset(Control.PRESET_FULL_RECT)
	arrow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	arrow.draw.connect(_draw_arrow)
	layer.add_child(arrow)
	panel = d._panel(620)
	panel.anchor_top = 0.0
	panel.anchor_bottom = 0.0
	panel.offset_top = 96
	panel.offset_bottom = 96
	panel.grow_vertical = Control.GROW_DIRECTION_END
	var v = VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	panel.add_child(v)
	title = Label.new()
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_override("font", d.f_syne)
	title.add_theme_font_size_override("font_size", 30)
	title.add_theme_color_override("font_color", Color(1.0, 0.86, 0.5))
	v.add_child(title)
	text = Label.new()
	text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text.custom_minimum_size = Vector2(560, 0)
	text.add_theme_font_override("font", d.f_fig)
	text.add_theme_font_size_override("font_size", 23)
	v.add_child(text)
	btn = d._btn("Continuar")
	btn.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	btn.pressed.connect(func(): advanced.emit())
	v.add_child(btn)
	panel.visible = false
	layer.add_child(panel)

func _process(_dt: float) -> void:
	if big and is_instance_valid(big):
		var cb: Transform3D = d.cam.global_transform
		var t = Time.get_ticks_msec() / 1000.0
		var p = cb.origin + cb.basis * Vector3(0.0, -0.062 + sin(t * 1.3) * 0.004, -0.3)
		var b = Basis.looking_at(cb.origin - p, cb.basis.y).rotated(cb.basis.y, sin(t * 0.8) * 0.12)
		big.global_transform = Transform3D(b * Basis(Vector3.UP, PI).scaled(Vector3.ONE * 1.0), p)
	arrow.queue_redraw()

func _target_point():
	if target is Callable:
		return target.call()
	return target

func _draw_arrow() -> void:
	var tp = _target_point()
	if tp == null or not panel.visible:
		return
	var from = Vector2(panel.position.x + panel.size.x * 0.5, panel.position.y + panel.size.y)
	var to: Vector2 = tp
	var t = Time.get_ticks_msec() / 1000.0
	var col = Color(1.0, 0.82, 0.35)
	var dir = (to - from).normalized()
	var end = to - dir * 26
	arrow.draw_line(from, end, Color(0, 0, 0, 0.5), 9, true)
	arrow.draw_line(from, end, col, 5, true)
	var n = Vector2(-dir.y, dir.x)
	arrow.draw_colored_polygon(PackedVector2Array([end + dir * 16, end - n * 11, end + n * 11]), col)
	var r = 26 + sin(t * 5.0) * 4
	arrow.draw_arc(to, r, 0, TAU, 40, Color(0, 0, 0, 0.5), 7, true)
	arrow.draw_arc(to, r, 0, TAU, 40, col, 4, true)

func say(t: String, body: String, tgt = null, wait := true) -> void:
	title.text = t
	text.text = body
	target = tgt
	btn.visible = wait
	panel.visible = true
	panel.modulate.a = 0.0
	create_tween().tween_property(panel, "modulate:a", 1.0, 0.25)
	G.sfx.play("ui", -6.0)
	if wait:
		if Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--autotest")):
			get_tree().create_timer(1.2).timeout.connect(func(): advanced.emit())
		await advanced

func hide_coach() -> void:
	panel.visible = false
	target = null

## A point on the big card, from pixel coordinates of the 512x716 card face.
func _on_card(u: float, v: float) -> Callable:
	return func():
		if big == null:
			return null
		var local = Vector3((u / 512.0 - 0.5) * d.CW, (0.5 - v / 716.0) * d.CH, 0.0)
		return d.cam.unproject_position(big.global_transform * local)

## Part 1: what every piece of a card means.
func anatomy() -> void:
	big = d.make_card("doran")
	d.add_child(big)
	await say("Bem-vindo ao Vórtice!", "Antes do primeiro duelo, vamos conhecer uma carta. Este é o Capitão Doran.")
	await say("Número", "O número grande é a força. No fim da rodada, entre as cartas que sobrarem, o maior número vence.", _on_card(80, 90))
	await say("Custo", "O losango azul é o custo em CRISTAIS. A cada rodada você ganha mais cristais: 2, 3, 4... até 7. Cartas fortes custam caro.", _on_card(66, 214))
	await say("Espécie", "Este símbolo é a espécie da carta: Humanos. A cor da borda também mostra a espécie.", _on_card(448, 66))
	await say("Caça", "Embaixo do símbolo estão as duas espécies que ela CAÇA. Carta caçada sai da rodada, não importa o número!", _on_card(448, 146))
	await say("Relíquia", "Ícone QUADRADO: Guardião. Se você ganhar esta carta, pode virá-la para cima como RELÍQUIA: aí ela protege seus Humanos da caça em todas as rodadas.", _on_card(56, 596))
	await say("Palavra-chave", "Ícone REDONDO: funciona quando a carta é jogada. Escudo: se empatar, esta carta vence.", _on_card(56, 654))
	await say("Raridade", "A moldura mostra a raridade: simples (Comum), prata (Rara), ouro (Épica) e arco-íris (Lendária). Quanto mais rara, mais ela brilha.", _on_card(472, 676))
	big.queue_free()
	big = null
	d.show_wheel.visible = true
	d.show_wheel.set_focus("hum")
	await say("O círculo da caça", "Cada espécie caça outras duas. Verde: quem os Humanos caçam. Vermelho: quem caça os Humanos. Um 3 pode vencer um 9!", func(): return d.show_wheel.global_position + d.show_wheel.size * 0.5)
	d.show_wheel.visible = false
	d.show_wheel.set_focus("")
	await say("Como é uma rodada", "Na sua vez você joga um SER, aberto. Depois dele pode baixar uma carta de apoio. As Táticas ficam viradas para baixo até você decidir ativar.")
	await say("Como se vence", "Quem vence a rodada leva TODAS as cartas da mesa: cada carta é 1 ponto. Faça 15 pontos. Vamos treinar com a Kessa!")
	hide_coach()

## The rigged opening: you hold these cards, Kessa holds the ones the lessons need.
func rig_hands() -> void:
	var me: Dictionary = d.R.players[0]
	var kes: Dictionary = d.R.players[1]
	_give(me, ["doran", "kade", "lina", "t_reforco", "recruta_vae"])
	_give(kes, ["recruta_vae", "golem", "sirena", "recruta_pyr", "brasa"])

func _give(p: Dictionary, ids: Array) -> void:
	p.deck.append_array(p.hand)
	p.hand = []
	for id in ids:
		p.deck.erase(id)
		p.hand.append(id)
	p.deck.shuffle()

func _fan_point(id: String) -> Callable:
	return func():
		for c in d.seats[0].fan:
			if c.get_meta("id") == id:
				return d.cam.unproject_position(c.global_position + Vector3(0, 0.02, 0))
		return null

## Called at the start of each round while the tutorial is running.
func round_start(r: int) -> void:
	match r:
		1:
			forced = "doran"
			say("Rodada 1: cristais e caça", "Nesta rodada você tem 4 cristais (embaixo, à esquerda). A Kessa jogou um Vael de número 5, e Humanos CAÇAM Vael! Jogue o Capitão Doran (custo 4): toque nele duas vezes.", _fan_point("doran"), false)
		2:
			forced = "kade"
			say("Você joga primeiro", "Você venceu, então agora abre a rodada. Jogue o Mercenário Kade (custo 3). Depois vem a sua Tática.", _fan_point("kade"), false)
		3:
			forced = ""
			await say("Agora é com você!", "A Relíquia Guardião protegeu o Kade da caça e a Tática virou o jogo. Guarde Táticas para o momento certo: o rival também pode ter as dele! Faça 15 pontos.")
			hide_coach()
			G.save.tutorial_done = true
			G.persist()

## Round 2: after the Being, set a Tática face down.
func prep_start(r: int) -> void:
	if r == 2:
		forced = "t_reforco"
		say("Sua Tática", "Depois do Ser você pode baixar UMA carta de apoio. Esta Tática, Reforço, fica VIRADA PARA BAIXO na mesa: ninguém sabe o que é. Ela só pode ser ativada se sua carta estiver perdendo. Toque nela duas vezes.", _fan_point("t_reforco"), false)

## The trap's condition came true: teach the choice.
func trap_prompt(r: int) -> void:
	if r == 2:
		say("Ativar?", "A Kessa jogou um Golem 8: o Pyrr caçaria o Kade, mas sua Relíquia Guardião protege. Mesmo assim, 8 é maior que 6: sua carta está perdendo! É a hora da Tática: toque em Ativar.", null, false)

## After each training round: what happened, in plain words.
func explain(body: String) -> void:
	await say("O que aconteceu", body)
	hide_coach()

func npc_card(r: int) -> String:
	return SCRIPT_NPC.get(r, "")

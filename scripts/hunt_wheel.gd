extends Control
## The hunting circle: six species, each arrow points from a hunter to its prey.
## `focus` highlights one species: green arrows = it hunts, red arrows = it is hunted.
var font: Font
var focus := ""
var radius_k := 0.36

func _ready() -> void:
	resized.connect(queue_redraw)

func set_focus(s: String) -> void:
	focus = s
	queue_redraw()

func _node_pos(i: int) -> Vector2:
	var c = size * 0.5
	var r = min(size.x, size.y) * radius_k
	var a = -PI / 2 + i * TAU / 6.0
	return c + Vector2(cos(a), sin(a)) * r

func _arrow(a: Vector2, b: Vector2, col: Color, w: float, nr: float) -> void:
	var d = (b - a).normalized()
	var p0 = a + d * (nr + 3)
	var p1 = b - d * (nr + 4)
	draw_line(p0, p1 - d * w * 2.2, col, w, true)
	var n = Vector2(-d.y, d.x)
	draw_colored_polygon(PackedVector2Array([p1, p1 - d * w * 3.6 + n * w * 2.0, p1 - d * w * 3.6 - n * w * 2.0]), col)

func _draw() -> void:
	var nr = min(size.x, size.y) * 0.085
	var w = max(2.0, nr * 0.16)
	var O: Array = G.ORDER
	for i in 6:
		for k in [1, 2]:
			var j = (i + k) % 6
			var a: String = O[i]
			var b: String = O[j]
			var col: Color = G.SP[a].c
			col.a = 0.55
			var ww = w
			if focus != "":
				if a == focus:
					col = Color(0.45, 1.0, 0.5)
					ww = w * 1.6
				elif b == focus:
					col = Color(1.0, 0.4, 0.35)
					ww = w * 1.6
				else:
					col = Color(1, 1, 1, 0.1)
			_arrow(_node_pos(i), _node_pos(j), col, ww, nr)
	for i in 6:
		var s: String = O[i]
		var p = _node_pos(i)
		var sp: Dictionary = G.SP[s]
		var dim = focus != "" and focus != s and not G.dominates(focus, s) and not G.dominates(s, focus)
		draw_circle(p, nr, sp.d if not dim else sp.d.darkened(0.5))
		draw_arc(p, nr, 0, TAU, 32, sp.c if not dim else sp.c.darkened(0.6), max(2.0, nr * 0.14) * (1.8 if s == focus else 1.0), true)
		if font:
			var fs = int(nr * 0.95)
			var t: String = sp.n.substr(0, 1)
			var tw = font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
			draw_string(font, p + Vector2(-tw / 2.0, fs * 0.36), t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1, 1, 1))
			var ls = int(max(12.0, nr * 0.55))
			var lw = font.get_string_size(sp.n, HORIZONTAL_ALIGNMENT_LEFT, -1, ls).x
			var out = (p - size * 0.5).normalized()
			var lp = p + out * (nr + ls * 0.9) + Vector2(-lw / 2.0, ls * 0.35)
			draw_string_outline(font, lp, sp.n, HORIZONTAL_ALIGNMENT_LEFT, -1, ls, 5, Color(0, 0, 0, 0.8))
			draw_string(font, lp, sp.n, HORIZONTAL_ALIGNMENT_LEFT, -1, ls, sp.c.lightened(0.25))

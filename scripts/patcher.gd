extends Node
## In-game updates without reinstalling the app.
## On start, a newer content pack downloaded earlier (user://patch.pck) is mounted before anything else loads.
## Then the game checks jogar/update.json on GitHub and, if there is a newer version, downloads its pack in the
## background; it is used the next time the game opens.
const UPDATE_URL := "https://raw.githubusercontent.com/uchihadam3/vortice/main/jogar/update.json"
const PATCH := "user://patch.pck"
const PATCH_VER := "user://patch_version.txt"
var version := 0          # version of the content now running
var http: HTTPRequest
var dl: HTTPRequest
var pending := 0

func _init() -> void:
	var base = _read_int("res://version.txt")
	var patched = _read_int(PATCH_VER)
	version = base
	if patched > base and FileAccess.file_exists(PATCH):
		if ProjectSettings.load_resource_pack(PATCH, true):
			version = patched

func _ready() -> void:
	if OS.has_feature("editor") or Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--autotest")):
		return
	http = HTTPRequest.new()
	http.timeout = 15.0
	add_child(http)
	http.request_completed.connect(_on_manifest)
	http.request(UPDATE_URL + "?t=%d" % Time.get_unix_time_from_system())

func _read_int(path: String) -> int:
	if not FileAccess.file_exists(path):
		return 0
	var f = FileAccess.open(path, FileAccess.READ)
	return int(f.get_as_text().strip_edges()) if f else 0

func _on_manifest(result: int, code: int, _h: PackedStringArray, body: PackedByteArray) -> void:
	if result != HTTPRequest.RESULT_SUCCESS or code != 200:
		return
	var j = JSON.parse_string(body.get_string_from_utf8())
	if not (j is Dictionary) or not j.has("version") or not j.has("pck"):
		return
	pending = int(j.version)
	if pending <= version or pending <= _read_int(PATCH_VER):
		return
	dl = HTTPRequest.new()
	dl.timeout = 600.0
	dl.download_file = "user://patch_download.pck"
	add_child(dl)
	dl.request_completed.connect(_on_pack)
	var key = "pck_android" if OS.get_name() == "Android" else "pck_windows"
	dl.request(str(j.get(key, j.pck)))

func _on_pack(result: int, code: int, _h: PackedStringArray, _b: PackedByteArray) -> void:
	if result != HTTPRequest.RESULT_SUCCESS or code != 200:
		DirAccess.remove_absolute(ProjectSettings.globalize_path("user://patch_download.pck"))
		return
	var d = DirAccess.open("user://")
	if d.file_exists("patch.pck"):
		d.remove("patch.pck")
	d.rename("patch_download.pck", "patch.pck")
	var f = FileAccess.open(PATCH_VER, FileAccess.WRITE)
	f.store_string(str(pending))
	f.close()
	_toast("Atualização baixada! Feche e abra o jogo para jogar a versão nova.")

func _toast(t: String) -> void:
	var layer = CanvasLayer.new()
	layer.layer = 50
	add_child(layer)
	var p = PanelContainer.new()
	var sb = StyleBoxFlat.new()
	sb.bg_color = Color(0.07, 0.05, 0.1, 0.95)
	sb.border_color = Color(0.94, 0.76, 0.35)
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(16)
	sb.content_margin_left = 22
	sb.content_margin_right = 22
	sb.content_margin_top = 12
	sb.content_margin_bottom = 12
	p.add_theme_stylebox_override("panel", sb)
	p.set_anchors_preset(Control.PRESET_CENTER_TOP)
	p.offset_top = 20
	p.grow_horizontal = Control.GROW_DIRECTION_BOTH
	var l = Label.new()
	l.text = t
	l.add_theme_font_size_override("font_size", 24)
	p.add_child(l)
	layer.add_child(p)
	await get_tree().create_timer(9.0).timeout
	layer.queue_free()

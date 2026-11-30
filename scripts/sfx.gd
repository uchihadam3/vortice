extends Node
## Procedural sound: every effect and the score are synthesized at startup (no audio files needed).
const RATE := 22050
var lib = {}
var players: Array = []
var idx = 0
var music: AudioStreamPlayer
var amb: AudioStreamPlayer
var lp: AudioEffectLowPassFilter
var rate = 1.0
var _thread: Thread
var _music_stream: AudioStreamWAV

func _ready() -> void:
	_buses()
	for i in 24:
		var p = AudioStreamPlayer.new()
		p.bus = "SFX"
		add_child(p)
		players.append(p)
	music = AudioStreamPlayer.new()
	music.bus = "Music"
	add_child(music)
	amb = AudioStreamPlayer.new()
	amb.bus = "SFX"
	amb.volume_db = -14.0
	add_child(amb)
	_build_sfx()
	_thread = Thread.new()
	_thread.start(_build_music)

func _exit_tree() -> void:
	if _thread and _thread.is_started():
		_thread.wait_to_finish()

func _buses() -> void:
	AudioServer.add_bus(1)
	AudioServer.set_bus_name(1, "SFX")
	AudioServer.set_bus_send(1, "Master")
	var rv = AudioEffectReverb.new()
	rv.room_size = 0.6
	rv.damping = 0.55
	rv.wet = 0.12
	rv.dry = 1.0
	AudioServer.add_bus_effect(1, rv)
	AudioServer.add_bus(2)
	AudioServer.set_bus_name(2, "Music")
	AudioServer.set_bus_send(2, "Master")
	lp = AudioEffectLowPassFilter.new()
	lp.cutoff_hz = 20000
	AudioServer.add_bus_effect(2, lp)
	AudioServer.set_bus_volume_db(2, -7.0)
	var comp = AudioEffectCompressor.new()
	comp.threshold = -12.0
	comp.ratio = 4.0
	AudioServer.add_bus_effect(0, comp)

# ---------- synthesis helpers ----------
static func _coef(fc: float) -> float:
	return 1.0 - exp(-TAU * fc / RATE)

static func _noise(dur: float, lp0: float, lp1: float, decay: float, gain: float, attack := 0.002, hp := 0.0) -> PackedFloat32Array:
	var n = int(dur * RATE)
	var out = PackedFloat32Array()
	out.resize(n)
	var y = 0.0
	var h = 0.0
	var hc = _coef(hp) if hp > 0.0 else 0.0
	for i in n:
		var t = float(i) / RATE
		var k = t / dur
		var fc = lp0 * pow(lp1 / lp0, k)
		y += _coef(fc) * (randf() * 2.0 - 1.0 - y)
		var s = y
		if hp > 0.0:
			h += hc * (s - h)
			s -= h
		var env: float = min(1.0, t / attack) * exp(-t * decay)
		out[i] = s * env * gain * 2.2
	return out

static func _tone(dur: float, f0: float, f1: float, decay: float, gain: float, wave := 0, attack := 0.003) -> PackedFloat32Array:
	var n = int(dur * RATE)
	var out = PackedFloat32Array()
	out.resize(n)
	var ph = 0.0
	for i in n:
		var t = float(i) / RATE
		var f = f0 * pow(f1 / f0, t / dur)
		ph += f / RATE
		var x = fmod(ph, 1.0)
		var s = 0.0
		match wave:
			0: s = sin(TAU * x)
			1: s = 1.0 if x < 0.5 else -1.0
			2: s = 2.0 * x - 1.0
			3: s = 4.0 * abs(x - 0.5) - 1.0
		var env: float = min(1.0, t / attack) * exp(-t * decay)
		out[i] = s * env * gain
	return out

static func _mix(arrs: Array, delays: Array = []) -> PackedFloat32Array:
	var n = 0
	for j in arrs.size():
		var d = int((delays[j] if j < delays.size() else 0.0) * RATE)
		n = max(n, arrs[j].size() + d)
	var out = PackedFloat32Array()
	out.resize(n)
	for j in arrs.size():
		var d = int((delays[j] if j < delays.size() else 0.0) * RATE)
		var a: PackedFloat32Array = arrs[j]
		for i in a.size():
			out[i + d] += a[i]
	return out

static func _wav(s: PackedFloat32Array, loop := false) -> AudioStreamWAV:
	var data = PackedByteArray()
	data.resize(s.size() * 2)
	for i in s.size():
		data.encode_s16(i * 2, int(clamp(s[i], -1.0, 1.0) * 32000.0))
	var w = AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = RATE
	w.stereo = false
	w.data = data
	if loop:
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD
		w.loop_begin = 0
		w.loop_end = s.size()
	return w

func _build_sfx() -> void:
	lib.shot = _wav(_mix([_noise(0.10, 9000, 1400, 40, 0.8, 0.001, 300), _noise(0.5, 2200, 180, 7, 0.55), _tone(0.26, 150, 36, 13, 0.95)]))
	lib.eshot = _wav(_mix([_noise(0.08, 9000, 2000, 50, 0.5, 0.001, 600), _noise(0.4, 2600, 260, 9, 0.35), _tone(0.18, 200, 60, 16, 0.4)]))
	lib.shotgun = _wav(_mix([_noise(0.14, 7000, 900, 28, 0.9, 0.001, 200), _noise(0.7, 1600, 120, 5, 0.7), _tone(0.35, 110, 30, 9, 1.0)]))
	lib.shell = _wav(_mix([_tone(0.05, 4200, 3900, 60, 0.12), _tone(0.05, 3400, 3300, 60, 0.1), _tone(0.04, 5100, 5000, 70, 0.08)], [0.0, 0.09, 0.17]))
	lib.punch = _wav(_mix([_noise(0.14, 1400, 200, 22, 0.95), _tone(0.16, 120, 45, 18, 0.8)]))
	lib.flesh = _wav(_mix([_noise(0.12, 800, 160, 24, 0.7), _tone(0.1, 95, 50, 25, 0.4)]))
	lib.head = _wav(_mix([_noise(0.16, 1600, 250, 18, 0.8, 0.001, 200), _tone(0.2, 75, 35, 14, 0.7)]))
	lib.wall = _wav(_mix([_noise(0.06, 9000, 5000, 60, 0.3, 0.001, 2500), _tone(0.22, 2600, 1500, 12, 0.05, 3)]))
	lib.whoosh = _wav(_noise(0.28, 500, 3200, 9, 0.35, 0.09))
	lib.slow_in = _wav(_mix([_tone(1.0, 420, 50, 3.5, 0.45), _noise(0.9, 3500, 180, 3, 0.3, 0.05)]))
	lib.slow_out = _wav(_noise(0.6, 200, 3000, 5, 0.25, 0.25))
	lib.tick = _wav(_tone(0.03, 2600, 2600, 90, 0.15, 1))
	lib.tock = _wav(_tone(0.03, 2100, 2100, 90, 0.15, 1))
	lib.laser = _wav(_tone(0.09, 1900, 1900, 25, 0.12))
	lib.reload = _wav(_mix([_noise(0.03, 9000, 6000, 80, 0.4, 0.001, 3000), _noise(0.04, 5000, 3000, 60, 0.45, 0.001, 1500), _tone(0.04, 900, 900, 60, 0.12, 3)], [0.0, 0.55, 0.56]))
	lib.empty = _wav(_tone(0.025, 1700, 1700, 100, 0.15, 1))
	lib.hurt = _wav(_mix([_noise(0.2, 600, 90, 14, 0.9), _tone(0.16, 90, 50, 14, 0.25, 2)]))
	lib.beat = _wav(_mix([_tone(0.16, 62, 40, 18, 0.7), _tone(0.16, 58, 38, 18, 0.5)], [0.0, 0.2]))
	lib.perfect = _wav(_mix([_tone(0.8, 1320, 1320, 3.5, 0.18, 3), _tone(0.9, 1980, 1980, 3.5, 0.08, 3)], [0.0, 0.05]))
	lib.knife = _wav(_noise(0.15, 4000, 8000, 14, 0.3, 0.03, 2500))
	lib.glass = _wav(_mix([_noise(0.2, 9000, 7000, 16, 0.35, 0.001, 4000), _tone(0.15, 4300, 4200, 20, 0.06), _tone(0.15, 6100, 6000, 22, 0.05)], [0.0, 0.03, 0.07]))
	lib.door = _wav(_noise(0.35, 400, 90, 9, 0.6))
	lib.slam = _wav(_mix([_noise(0.45, 700, 60, 8, 0.9), _tone(0.4, 70, 30, 8, 0.9)]))
	lib.logo = _wav(_mix([_tone(3.4, 55, 27, 1.1, 0.95, 0, 0.01), _noise(2.4, 1000, 60, 1.6, 0.6), _tone(3.6, 110, 110, 0.7, 0.05, 2, 0.8), _tone(3.0, 880, 880, 1.0, 0.04, 0, 1.2)], [0, 0, 0, 0.3]))
	lib.title = _wav(_mix([_tone(2.6, 46, 30, 1.2, 0.85), _noise(1.8, 4500, 250, 2.0, 0.35), _tone(2.4, 1760, 1760, 1.4, 0.05, 3)]))
	lib.ui = _wav(_tone(0.05, 1200, 1200, 50, 0.08, 3))
	lib.card_slide = _wav(_noise(0.22, 2500, 900, 14, 0.35, 0.03, 600))
	lib.card_place = _wav(_mix([_noise(0.08, 1800, 500, 40, 0.6, 0.002, 200), _tone(0.08, 180, 90, 30, 0.25)]))
	lib.card_flip = _wav(_mix([_noise(0.06, 5000, 2500, 50, 0.4, 0.002, 1500), _noise(0.12, 1500, 600, 25, 0.25, 0.01)], [0.0, 0.03]))
	lib.shuffle = _wav(_mix([_noise(0.1, 4000, 2000, 30, 0.3, 0.01, 800), _noise(0.1, 4000, 2000, 30, 0.3, 0.01, 800), _noise(0.1, 4000, 2000, 30, 0.3, 0.01, 800), _noise(0.1, 4000, 2000, 30, 0.3, 0.01, 800)], [0.0, 0.08, 0.16, 0.24]))
	lib.reveal = _wav(_mix([_noise(0.6, 300, 4000, 5, 0.3, 0.25), _tone(0.7, 220, 440, 4, 0.12, 3, 0.2)]))
	lib.win = _wav(_mix([_tone(0.6, 523, 523, 4, 0.18, 3), _tone(0.6, 659, 659, 4, 0.16, 3), _tone(0.9, 784, 784, 3, 0.16, 3)], [0.0, 0.08, 0.16]))
	lib.lose = _wav(_mix([_tone(0.5, 330, 300, 5, 0.18, 3), _tone(0.7, 247, 220, 4, 0.16, 3)], [0.0, 0.15]))
	lib.tick_up = _wav(_tone(0.05, 1500, 1800, 40, 0.1, 3))
	lib.poison = _wav(_mix([_noise(0.4, 800, 200, 6, 0.4, 0.05), _tone(0.5, 300, 90, 5, 0.2, 2)]))
	lib.eclipse = _wav(_mix([_tone(1.2, 110, 55, 2, 0.4), _noise(1.0, 3000, 200, 2.5, 0.25, 0.2)]))
	lib.victory = _wav(_mix([_tone(1.2, 392, 392, 2, 0.2, 3), _tone(1.2, 523, 523, 2, 0.18, 3), _tone(1.2, 659, 659, 2, 0.16, 3), _tone(1.6, 784, 784, 1.6, 0.18, 3)], [0.0, 0.12, 0.24, 0.36]))
	lib.step = _wav(_noise(0.07, 600, 200, 45, 0.25, 0.003))
	lib.glass_clink = _wav(_mix([_tone(0.4, 2400, 2400, 9, 0.06, 0), _tone(0.4, 3700, 3700, 10, 0.04, 0)], [0.0, 0.01]))
	lib.talk = _wav(_mix([_tone(0.12, 210, 260, 14, 0.08, 3), _tone(0.12, 240, 200, 14, 0.07, 3), _tone(0.14, 190, 230, 12, 0.07, 3)], [0.0, 0.13, 0.27]))
	# hand-made effects rendered offline (tools/sfx/make_sfx.py) replace the quick synth ones
	for n in ["card_slide", "card_place", "card_flip", "shuffle", "hover", "ui", "your_turn", "reveal", "magic", "tick_up", "poison", "whoosh", "impact", "shatter", "glass_clink", "eclipse", "relic", "coin", "win", "lose", "tie", "victory", "studio", "cine", "title_hit"]:
		var path = "res://assets/sfx/%s.wav" % n
		if ResourceLoader.exists(path):
			lib[n] = load(path)

func _build_music() -> void:
	var bpm = 84.0
	var step = 60.0 / bpm / 4.0
	var steps = 16 * 8
	var n = int(steps * step * RATE)
	var buf = PackedFloat32Array()
	buf.resize(n)
	var N = func(m: float) -> float: return 440.0 * pow(2.0, (m - 69.0) / 12.0)
	var chords = [[62, 65, 69, 72], [60, 64, 67, 71], [57, 60, 64, 67], [58, 62, 65, 69]]
	var roots = [38, 36, 33, 34]
	var walk = [0, 7, 10, 12]
	for s in steps:
		var t0 = int(s * step * RATE)
		var st = s % 16
		var bar = int(s / 16) % 4
		if st == 0 or st == 10: _add(buf, t0, _tone(0.3, 95, 45, 12, 0.35))
		if st == 4 or st == 12: _add(buf, t0, _noise(0.12, 3000, 1500, 25, 0.08, 0.001, 900))
		if st % 2 == 1: _add(buf, t0, _noise(0.03, 9000, 9000, 90, 0.035, 0.001, 6000))
		if st % 4 == 0:
			var r = roots[bar] + walk[st / 4]
			var fb: float = N.call(float(r - 12))
			_add(buf, t0, _lp(_tone(step * 3.6, fb, fb, 3.0, 0.22, 3), 500.0))
		if st == 0 or st == 6 or st == 11:
			for m in chords[bar]:
				var fp: float = N.call(float(m))
				_add(buf, t0, _lp(_mix([_tone(step * 5.0, fp, fp, 1.6, 0.035, 0, 0.005), _tone(step * 5.0, fp * 2.0, fp * 2.0, 4.0, 0.012, 0, 0.005)]), 2600.0))
		if s >= 64 and st % 4 == 2 and randf() < 0.6:
			var mel = [74, 76, 77, 79, 81, 72][randi() % 6]
			var fm: float = N.call(float(mel))
			_add(buf, t0, _lp(_tone(step * 2.5, fm, fm, 3.0, 0.03, 3, 0.01), 3000.0))
	_music_stream = _wav(buf, true)
	_ambience()

var ambience: AudioStreamWAV
func _ambience() -> void:
	# crowd murmur: band-limited noise with slow random swells, loops for 6 seconds
	var n = int(6.0 * RATE)
	var buf = PackedFloat32Array()
	buf.resize(n)
	var y = 0.0
	var y2 = 0.0
	var env = 0.5
	var target = 0.5
	for i in n:
		if i % 2205 == 0:
			target = randf_range(0.2, 1.0)
		env += (target - env) * 0.0008
		y += 0.08 * (randf() * 2.0 - 1.0 - y)
		y2 += 0.02 * (y - y2)
		buf[i] = (y - y2) * env * 0.55
	var fade = int(0.3 * RATE)
	for i in fade:
		var k = float(i) / fade
		buf[i] = buf[i] * k + buf[n - fade + i] * (1.0 - k)
	ambience = _wav(buf.slice(0, n - fade), true)

static func _lp(a: PackedFloat32Array, fc: float) -> PackedFloat32Array:
	var c = _coef(fc)
	var y = 0.0
	for i in a.size():
		y += c * (a[i] - y)
		a[i] = y
	return a

static func _add(buf: PackedFloat32Array, at: int, a: PackedFloat32Array) -> void:
	var n = buf.size()
	for i in a.size():
		buf[(at + i) % n] += a[i]

# ---------- playback ----------
func play(name: String, vol_db := 0.0, pitch_var := 0.06) -> void:
	if not lib.has(name):
		return
	var p: AudioStreamPlayer = players[idx]
	idx = (idx + 1) % players.size()
	p.stream = lib[name]
	p.volume_db = vol_db
	p.pitch_scale = max(0.3, rate * (1.0 + randf_range(-pitch_var, pitch_var)))
	p.play()

func play_pitch(name: String, vol_db: float, pitch: float) -> void:
	if not lib.has(name):
		return
	var p: AudioStreamPlayer = players[idx]
	idx = (idx + 1) % players.size()
	p.stream = lib[name]
	p.volume_db = vol_db
	p.pitch_scale = pitch
	p.play()

func set_time(ts: float) -> void:
	rate = 0.55 + 0.45 * ts
	lp.cutoff_hz = 380.0 + 19000.0 * ts * ts

func music_on(on: bool, vol_db := -7.0) -> void:
	if on:
		if _thread and _thread.is_started() and not _thread.is_alive():
			_thread.wait_to_finish()
		if _music_stream and not music.playing:
			music.stream = _music_stream
			music.play()
		pass
	else:
		music.stop()

func ambience_on(on: bool) -> void:
	if on and ambience and not amb.playing:
		amb.stream = ambience
		amb.play()
	elif not on:
		amb.stop()

func set_volumes(m: float, f: float) -> void:
	AudioServer.set_bus_volume_db(2, linear_to_db(max(0.001, m)) - 6.0)
	AudioServer.set_bus_volume_db(1, linear_to_db(max(0.001, f)))

func music_ready() -> bool:
	return _music_stream != null

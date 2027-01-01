extends Node
## Plays the synthesised sounds from a small pool of voices, with a little pitch drift so repeats never sound copied.

const VOICES := 20
var streams := {}
var pool: Array[AudioStreamPlayer] = []
var next := 0
var aside: Array = []            ## and a few voices that can stand on one side: see play_from
var bed: AudioStreamPlayer
var weather: AudioStreamPlayer
var held := {}                    ## sounds that go on for as long as something does: [player, how loud, ticks since it was asked for]
var quiet := 0                   ## ticks for which the world holds its breath
var depth := -26.0                ## and how far rain and music drop, in decibels
var hushed := 0.0
var tune := 0.0                  ## how far the music alone has gone away: on the train there is none


func _ready() -> void:
	# Several blows can land on the same tick. Leave room for that, and catch whatever still goes over.
	AudioServer.add_bus(1)
	AudioServer.set_bus_name(1, "Game")
	AudioServer.set_bus_volume_db(1, -6.0)
	var limit := AudioEffectHardLimiter.new()
	limit.ceiling_db = -1.0
	AudioServer.add_bus_effect(0, limit)
	for n in ["swing1", "swing2", "swing3", "axe", "hit1", "hit2", "hit3", "crit", "die", "jump", "jump2", "land", "step", "dodge", "perfect", "slam",
			"hurt", "warn", "raise", "notice", "breach", "wisp", "dash", "drink", "block", "deflect", "splash", "wet", "bow", "draw", "wire", "reel", "stomp",
			"cheers", "hauled", "swapped",
			"steam", "tick", "cutdown", "sheath", "iai", "sever", "flap", "burst", "thud", "clank", "gash", "click", "rattle", "crack", "clack", "hook", "motor_on",
			"lamp", "laser", "shot", "mag_out", "mag_in", "dry", "boom", "unlock", "brass", "shut", "port_open", "port_shut",
			"fins", "ray", "fan", "finger", "knuckles", "bite", "let_go", "skid", "ratchet", "notch", "pressure", "ram",
			"tear", "parted", "lunge", "gutter", "unfold", "sung", "heave", "gate", "wrench", "toll",
			"soles", "guard", "streak", "home", "salute", "taut", "needle", "stick", "tug", "free", "splinter", "heel",
			"crowbar", "palms", "clamp", "porcelain", "cleave", "pulse", "panel", "seal", "scatter", "strap", "downpour", "boards", "prise", "crate", "peg", "unhook", "shingles",
			"knees_wet", "knees_dry", "bamboo", "slides", "pole", "reaps", "snapped", "knock", "lightfall", "snuff", "kindle", "clatter",
			"nospill", "express", "sake",
			"call", "dive", "unveil", "wing", "starter", "tube", "slats", "indoors", "anvil", "ting",
			"joint", "brakes", "halt", "door", "glasses", "tap", "iron", "servo",
			"paper", "pour", "jar_full", "blaze", "clink", "glass_up", "swallow", "whirl", "hop", "springs", "featherlight", "curl", "chaser", "shadow"]:
		streams[n] = null
	fills()
	for i in VOICES:
		var p := AudioStreamPlayer.new()
		p.bus = "Game"
		add_child(p)
		pool.append(p)


## Reads all that are there and have not been read. On the web page some come later (Later).
func fills() -> void:
	for n: String in streams:
		var file := "res://sound/%s.wav" % n
		if streams[n] == null and (ResourceLoader.exists(file) or FileAccess.file_exists(file)):
			streams[n] = Art.sound(file)


func play(n: String, db := -6.0, pitch := 1.0) -> void:
	var p := pool[next]
	next = (next + 1) % VOICES
	p.stream = streams[n]
	p.volume_db = db
	p.pitch_scale = pitch * randf_range(0.96, 1.04)
	p.play()


## The same out of one side: -1 left, 1 right. Only for what she is meant to look for; a bus of its own turns it to where it is.
func play_from(n: String, db: float, pitch: float, side: float) -> void:
	if aside.is_empty():
		for i in 4:
			AudioServer.add_bus()
			var bus := AudioServer.bus_count - 1
			AudioServer.set_bus_name(bus, "Aside%d" % i)
			AudioServer.set_bus_send(bus, "Game")
			AudioServer.add_bus_effect(bus, AudioEffectPanner.new())
			var one := AudioStreamPlayer.new()
			one.bus = "Aside%d" % i
			add_child(one)
			aside.append(one)
	var p := aside.pop_front() as AudioStreamPlayer
	aside.append(p)
	(AudioServer.get_bus_effect(AudioServer.get_bus_index(p.bus), 0) as AudioEffectPanner).pan = clampf(side, -1.0, 1.0)
	p.stream = streams[n]
	p.volume_db = db
	p.pitch_scale = pitch
	p.play()


## A sound that goes on for as long as this is called every tick, and dies away by itself.
func hold(n: String, db := -10.0, pitch := 1.0) -> void:
	if not held.has(n):
		var file := "res://sound/%s.wav" % n
		if not ResourceLoader.exists(file) and not FileAccess.file_exists(file):      # a page can have been built without it
			return
		var p := AudioStreamPlayer.new()
		p.bus = "Game"
		var s: AudioStreamWAV = (Art.sound(file) as AudioStreamWAV).duplicate()
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_begin = 0
		s.loop_end = int(s.get_length() * s.mix_rate)
		p.stream = s
		p.volume_db = -60.0
		add_child(p)
		held[n] = [p, db, 0]
	var h: Array = held[n]
	if not (h[0] as AudioStreamPlayer).playing:
		h[0].play()
	h[0].pitch_scale = pitch
	h[1] = db
	h[2] = 0


## Such a sound breaks off in the middle.
func cut(n: String) -> void:
	if held.has(n):
		var p: AudioStreamPlayer = held[n][0]
		p.stop()
		p.volume_db = -60.0


func _hold_on() -> void:
	for h: Array in held.values():
		var p: AudioStreamPlayer = h[0]
		if not p.playing:
			continue
		h[2] += 1
		if h[2] > 2:                                         # a blow stops the world for a few ticks: it only fades meanwhile
			p.volume_db -= 3.0
			if p.volume_db < -58.0:
				p.stop()
		else:
			p.volume_db = lerpf(maxf(p.volume_db, -40.0), h[1], 0.45)


## Rain and music drop away for a moment, and come back on their own.
func hush(n: int, deep := -26.0) -> void:
	depth = minf(deep, depth) if quiet > 0 else deep      # a small one does not lift a deep one
	quiet = maxi(n, quiet) if deep > -26.0 else n


func _physics_process(_d: float) -> void:
	_hold_on()
	if quiet == 0 and hushed == 0.0:
		return
	quiet = maxi(quiet - 1, 0)
	hushed = move_toward(hushed, depth if quiet > 0 else 0.0, 6.0 if quiet > 0 else 1.5)
	if bed:
		bed.volume_db = -9.0 + hushed + tune


## The music comes or goes, within two or three seconds. Called every tick.
func plays(on: bool) -> void:
	var to := 0.0 if on else -50.0
	if tune == to:
		return
	tune = move_toward(tune, to, 0.3)
	if bed:
		bed.volume_db = -9.0 + hushed + tune


## The rain follows the hour: 1 is a downpour, 0 is a dry day.
func rain(amount: float) -> void:
	if weather:
		weather.volume_db = linear_to_db(maxf(amount, 0.0001)) - 13.0 + hushed


func music() -> void:
	weather = AudioStreamPlayer.new()
	weather.bus = "Game"
	var r: AudioStreamOggVorbis = Art.song("res://sound/rain.ogg")
	r.loop = true
	weather.stream = r
	weather.volume_db = -80.0
	add_child(weather)
	weather.play()
	bed = AudioStreamPlayer.new()
	bed.bus = "Game"
	var s: AudioStreamOggVorbis = Art.song("res://sound/music.ogg")
	s.loop = true
	bed.stream = s
	bed.volume_db = -9.0
	add_child(bed)
	bed.play()

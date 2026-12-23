extends Node
## Plays the synthesised sounds from a small pool of voices, with a little pitch drift so repeats never sound copied.

const VOICES := 20
var streams := {}
var pool: Array[AudioStreamPlayer] = []
var next := 0
var bed: AudioStreamPlayer
var weather: AudioStreamPlayer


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
			"steam", "tick", "cutdown"]:
		streams[n] = Art.sound("res://sound/%s.wav" % n)
	for i in VOICES:
		var p := AudioStreamPlayer.new()
		p.bus = "Game"
		add_child(p)
		pool.append(p)


func play(n: String, db := -6.0, pitch := 1.0) -> void:
	var p := pool[next]
	next = (next + 1) % VOICES
	p.stream = streams[n]
	p.volume_db = db
	p.pitch_scale = pitch * randf_range(0.96, 1.04)
	p.play()


## The rain follows the hour: 1 is a downpour, 0 is a dry day.
func rain(amount: float) -> void:
	if weather:
		weather.volume_db = linear_to_db(maxf(amount, 0.0001)) - 13.0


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

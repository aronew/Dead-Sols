class_name Figure
extends MeshInstance3D
## A drawing that stands in a place: light one can see through, or flat paint (art/ink/figures.py makes them). It bends, turns, leafs through
## its poses and travels by itself.

const SOFT := 1.4                       ## light that travels comes and goes within so many seconds
const REACH := 27.0                     ## whom only the water shows is left out when she is so many cells away

var says: Dictionary                    ## what the file of the place says about it
var looks: Array[ShaderMaterial] = []
var home := Vector3.ZERO
var here := 1.0                         ## how much of it is there: less while it comes or goes
var since := 0.0                        ## seconds since she came near, for one that waits for her
var then := 0.0
var began := -1.0                       ## when she set it going, by the clock of the scenery. Below 0: not yet in this run
var run := 0


func _init(d: Dictionary, shape: ArrayMesh) -> void:
	says = d
	mesh = shape
	home = Vector3(d.at[0], d.at[1], d.at[2])
	position = home
	scale = Vector3.ONE * float(d.high)
	extra_cull_margin = 16384.0
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	layers = Place.DEEP if d.get("only") == "water" else Place.SEEN if d.get("only") == "air" else Place.SEEN | Place.DEEP      # somebody whom only the water shows


## One of its surfaces gets its paint.
func paint(surface: int, m: ShaderMaterial, order: int) -> void:
	set_surface_override_material(surface, m)
	m.render_priority = order
	looks.append(m)
	m.set_shader_parameter("ids", PackedFloat32Array(says.ids))
	m.set_shader_parameter("is_light", float(says.light))
	m.set_shader_parameter("fades", float(says.get("fades", says.light)))
	m.set_shader_parameter("fog", float(says.get("fog", 0.0)))
	m.set_shader_parameter("foot", float(says.get("foot", 0.0)))
	m.set_shader_parameter("mesh", float(says.get("net", 0.0)))
	m.set_shader_parameter("rim", float(says.get("rim", 0.0)))
	m.set_shader_parameter("strength", _strength())
	m.set_shader_parameter("poses", int(says.get("poses", 0)))
	m.set_shader_parameter("angle", float(says.get("angle", 0.0)))
	var bends: Array = says.get("bends", [])
	var at := PackedVector4Array()
	for b: Array in bends:
		at.append(Vector4(b[0], b[1], b[2], b[3]))
	at.resize(4)
	m.set_shader_parameter("bends", bends.size())
	m.set_shader_parameter("bend_at", at)


func _strength() -> float:
	return here * (0.34 if says.has("front") else 1.0)


## Before every picture.
func look(clock: float) -> void:
	var x := Place.her.x - (get_parent() as Node3D).global_position.x
	if says.get("only") == "water":
		visible = absf(position.x - x) < REACH
		if not visible and not says.has("goes"):
			return
	if says.has("near"):                # it begins when she comes, holds its last drawing while she is there, and goes back when she is gone
		since = clampf(since + clampf(clock - then, 0.0, 0.1) * (1.0 if x > says.near[0] and x < says.near[1] else -1.0), 0.0, float(says.poses - 1) / float(says.beat))
		then = clock
	if says.has("goes"):
		var g: Array = says.goes
		var t := _once(clock) if says.has("starts") else Place.on_its_way(clock, g[2], g[3], g[4])
		visible = t >= 0.0 and (says.get("only") != "water" or absf(home.x + float(g[0]) * t - x) < REACH)
		if not visible:
			here = 0.0
			return
		position = home + Vector3(g[0], g[1], 0) * t
		here = smoothstep(0.0, SOFT, minf(t, 1.0 - t) * float(g[2])) if says.light or says.has("soft") or says.has("starts") else 1.0
		_tell("strength", _strength())
	if says.light:
		_tell("clock", clock)
		_tell("breath", 1.0 + 0.024 * sin(clock * 0.83 + home.x) + 0.016 * sin(clock * 0.31))
	if says.has("poses"):               # six drawings a second, and two of them do not walk in step
		_tell("pose", int(since * float(says.beat) + 0.01) if says.has("near") else posmod(int(clock * float(says.beat)) + int(home.x * 3.7), int(says.poses)))
	if says.has("spin"):
		_tell("angle", fposmod(clock / float(says.spin), 1.0) * TAU + float(says.get("angle", 0.0)))
	if says.has("bends"):
		var by := PackedVector4Array()
		for b: Array in says.bends:
			by.append(Vector4(b[4], float(b[5]) * sin(TAU * (clock / float(b[6]) + float(b[7]))), 0, 0))
		by.resize(4)
		_tell("bend_by", by)


## It waits until her feet are in the box "starts" (from x, to x, from height, to height), and goes its way once in a run: 0 to 1, or -1.
func _once(clock: float) -> float:
	if run != Place.run:
		run = Place.run
		began = -1.0
	var box: Array = says.starts
	var at := Place.her - Vector2(get_parent().position.x, get_parent().position.y)
	if began < 0.0 and at.x > box[0] and at.x < box[1] and at.y > box[2] and at.y < box[3]:
		began = clock
	var t := (clock - began) / float(says.goes[2])
	return t if began >= 0.0 and t < 1.0 else -1.0


func _tell(what: String, how: Variant) -> void:
	for m in looks:
		m.set_shader_parameter(what, how)

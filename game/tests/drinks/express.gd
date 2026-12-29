extends RefCounted
## Express: while a kill makes her fast she runs through people and cuts them.

const AT := 10.0                 ## where she starts to run, with enough floor ahead
var t: Node


func run(scene: Node) -> void:
	t = scene
	_passes()
	_never()
	_guards()
	_lasts()
	_kills()
	_real()


func _ready_to_run(sword := "katana", flow := 1.0, ids := "express") -> void:
	t._with(sword, AT)
	t.with_drinks(ids)
	t.h.flow = flow


## She runs for so many ticks. What it did to them: ticks of the cuts, damage, how far she came, ticks the picture stood still.
func _runs(who: Array, ticks: int, way := 1.0, keep := true) -> Dictionary:
	var h: Hero = t.h
	var out := {cuts = [], did = 0.0, far = 0.0, still = 0}
	var last := who.map(func(m: Mob) -> float: return m.hp)
	t.pad.x = way
	for i in ticks:
		for m: Mob in who:
			if is_instance_valid(m) and m.alive():
				t._asleep(m)
		if keep:
			h.flow = 1.0
		var x := h.pos.x
		t.step()
		out.still += int(t.main.frozen > 0)
		out.far += (h.pos.x - x) * way
		for k in who.size():
			if is_instance_valid(who[k]) and who[k].hp < last[k] - 4.0:         # what only bleeds after the twin blades loses less
				out.cuts.append(i + 1)
				out.did += last[k] - who[k].hp
				last[k] = who[k].hp
	t.pad.x = 0.0
	return out


func _passes() -> void:
	var h: Hero = t.h
	for sword: String in t.SIX:
		_ready_to_run(sword)
		var none: float = _runs([], 45).far
		_ready_to_run(sword)
		var r := _runs([t.dummy(15.0)], 45)
		t.truth("%s: straight through him, one cut of %.0f, and as far in %.2f s as with nobody there: %.2f cells and %.2f" % [sword, r.did, 0.75, r.far, none],
			h.pos.x > 16.5 and r.cuts.size() == 1 and absf(r.did - 32.0) < 3.0 and absf(r.far - none) < 0.001 and r.still == 0)
	_ready_to_run("katana", 1.0, "")
	var e: Mob = t.dummy(15.0)
	var off := _runs([e], 30)
	_ready_to_run("katana", 1.0, "")
	var alone := _runs([], 30)
	t.truth("  without the drink nobody is cut, and he holds her up: %.2f cells, not %.2f" % [off.far, alone.far], off.cuts.is_empty() and off.far < alone.far - 0.05)
	_ready_to_run()
	var none: float = _runs([], 60).far
	_ready_to_run()
	var row := [t.dummy(14.0), t.dummy(14.7), t.dummy(15.4), t.dummy(16.1), t.dummy(16.8)]
	var all := _runs(row, 60)
	t.truth("five in a row: a cut for each %s, and nothing holds her up" % [all.cuts], all.cuts.size() == 5 and absf(all.far - none) < 0.001 and all.still == 0)
	_ready_to_run()
	var two := [t.dummy(14.0), t.dummy(14.0)]
	t.truth("two in one place: one cut each", _runs(two, 45).cuts.size() == 2)

	# to and fro in front of one of them
	_ready_to_run()
	var d: Mob = t.dummy(14.0)
	var said := []
	var way := 1.0
	var now := 0
	while now < 480:
		said.append_array(_runs([d], 1, way).cuts.map(func(k: int) -> int: return now + k))
		now += 1
		if (h.pos.x - d.pos.x) * way > 1.2:
			way = -way
	var least := 999
	for i in range(1, said.size()):
		least = mini(least, said[i] - said[i - 1])
	t.truth("to and fro through one of them: a cut at %s, never sooner than 40 ticks" % [said], said.size() >= 5 and least >= 40)
	t.truth("  that is %.0f a second. The katana does 96 there" % (said.size() * 32.0 / 8.0), said.size() * 32.0 / 8.0 < 48.0)


## Not in a roll, not in the air, not in a swing, not when she stands, and not when nothing makes her fast.
func _never() -> void:
	var h: Hero = t.h
	var tries := func(what: Callable, flow := 1.0) -> bool:
		_ready_to_run("katana", flow)
		var d: Mob = t.dummy(14.6)
		var cut := false
		t.pad.x = 1.0
		for i in 60:
			t._asleep(d)
			h.flow = flow
			what.call(i)
			t.step()
			cut = cut or d.hp < 10000.0
		t.pad.clear()
		return cut
	t.truth("it cuts when she runs", tries.call(func(_i: int) -> void: pass))
	t.truth("  not when nobody has died", not tries.call(func(_i: int) -> void: pass, 0.0))
	t.truth("  not when it is as good as over", not tries.call(func(_i: int) -> void: pass, 0.11))
	t.truth("  not in a roll", not tries.call(func(i: int) -> void:
		t.pad.dodge = i == 14
		t.pad.x = 1.0 if h.pos.x < 16.0 else 0.0
		if h.state == Hero.S.DODGE and h.pos.x > 15.0 or h.pos.x > 15.6:
			h.flow = 0.0))
	t.truth("  not in the air", not tries.call(func(i: int) -> void:
		t.pad.jump = i == 8 or i == 26
		t.pad.jump_held = true
		if h.grounded and i > 10:
			h.flow = 0.0))
	_ready_to_run()
	var d: Mob = t.dummy(AT + 0.3)
	t.pad.x = 0.0
	for i in 60:
		t._asleep(d)
		h.flow = 1.0
		t.step()
	t.truth("  not when she stands in him", d.hp == 10000.0)


## A guard stops the cut, but not her. From behind it does not stop it either. The giant sword goes through guards.
func _guards() -> void:
	var h: Hero = t.h
	for q: Array in [["katana", -1.0], ["katana", 1.0], ["giant", -1.0]]:
		_ready_to_run(q[0])
		var m: Mob = t.foe("riot", 15.0, 17.0)
		m.dir = q[1]
		var was := m.hp
		t.pad.x = 1.0
		var guards := false
		for i in 45:
			t._asleep(m)
			m.dir = q[1]
			guards = guards or m.guards(1.0, false)
			h.flow = 1.0
			t.step()
		t.pad.clear()
		var stopped: bool = m.hp == was
		t.truth("%s, a guard that looks %s: the cut %s, and she is through" % [q[0], "at her" if q[1] < 0.0 else "away", "is stopped" if stopped else "goes in"], stopped == (q[0] == "katana" and q[1] < 0.0) and h.pos.x > 16.5)


## How long a kill lasts: 2.1 seconds, two of them 5. Just as long as one sees the pale pictures behind her.
func _lasts() -> void:
	var h: Hero = t.h
	for q: Array in [[1, 2.1, 0.2], [2, 5.0, 0.3]]:
		t._with("katana")
		t.with_drinks("express")
		h.flow = 0.0
		for i: int in q[0]:
			h.won(true, 0.0)
		var on := 0
		while t.main.drinks.of("express").on() and on < 600:
			h.pos.x = 14.0
			t.step()
			on += 1
		t.check("after %d %s it lasts" % [q[0], "kill" if q[0] == 1 else "kills"], on / 60.0, q[1], q[2], "s")


## One who dies of it does not hold her up either, and makes her fast anew. The last one of a room has his moment.
func _kills() -> void:
	var h: Hero = t.h
	_ready_to_run()
	var none: float = _runs([], 40, 1.0, false).far
	_ready_to_run()
	var weak: Mob = t.foe("tech", 14.0, 17.0)
	var other: Mob = t.foe("tech", 24.0, 17.0)
	weak.hp = 20.0
	var r := _runs([weak, other], 40, 1.0, false)
	t.truth("who falls by it does not stop the picture (%d ticks), and she runs on, as fast as ever" % r.still, not weak.alive() and r.still == 0 and r.far >= none and h.flow > 0.6)
	_ready_to_run()
	weak = t.foe("tech", 14.0, 17.0)
	weak.hp = 20.0
	r = _runs([weak], 40, 1.0, false)
	t.truth("  the last one of the room has his moment (%d ticks)" % r.still, not weak.alive() and r.still > 5)


## What it takes to run real ones down: they do not strike here, she only runs to and fro.
func _real() -> void:
	for kind: String in ["drone", "archer", "tech", "riot", "press"]:
		_ready_to_run()
		var m: Mob = t.foe(kind, 14.0, 17.0)
		var far: Mob = t.foe("tech", 40.0, 17.0)
		var way := 1.0
		var took := 0
		while m.alive() and took < 1200:
			t._asleep(m)
			t._asleep(far)
			t.h.flow = 1.0
			t.pad.x = way
			t.step()
			took += 1
			if (t.h.pos.x - m.pos.x) * way > 2.2:
				way = -way
		t.pad.clear()
		print("        %-6s %3.0f life: run down in %.1f s, if she stayed fast all the time" % [kind, m.hp_max, took / 60.0])

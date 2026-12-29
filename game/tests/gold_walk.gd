extends "res://src/main.gd"
## Where does all the gold of a district go? The game's own test player walks through it, fights, buys and has its weapons worked on, and takes the train.
##   godot --headless --path game --fixed-fps 60 res://tests/gold_walk.tscn -- --map=30 --seed=32 --bot=play
##   ... --rides=2                        so many trains (one if nothing is said); ends on the platform where it gets out
##   ... --first=30 --map=4,30            as on the page: the first map is this one
## At every door the sum has to be right: what the fallen had is hers, was paid, is on its way to her, or lies there.

const LONG := 60 * 60 * 12                ## ticks until it has to be there

var fails := 0
var rides := 1
var brought := 0                       ## what she brought here
var lost := 0                         ## what the fallen have lost,
var fell := 0                         ## and how many they were
var paid := 0
var most := 0                         ## plates at once
var after := 0                        ## ticks since she got out of the last train
var falls := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--rides="):
			rides = int(a.get_slice("=", 1))
	super()


func truth(what: String, yes: bool) -> void:
	fails += 0 if yes else 1
	print("%s  %s" % ["ok  " if yes else "FAIL", what])


func mob_died(m: Mob) -> void:
	super(m)
	lost += m.gold
	fell += 1


func hero_died() -> void:
	print("      she falls with %d gold in room %d" % [road.gold.purse.has, here])
	falls += 1
	super()


func start(on := false, aboard := false) -> void:
	var sum := road.gold.purse.has if road else 0
	var arms_ := [Arm.named(hero.sword, hero.sword.plus), Arm.named(hero.gun, hero.gun.plus)] if hero.sword and hero.gun else []
	if on:
		_says("at the train" if aboard else "through the train")
		for p in road.gold.pieces:
			sum += p.worth if p.hers else 0
	super(on, aboard)
	if on:
		truth("she gets %s train %d with her %d gold and her %s: %d, %s, %s" % ["on" if aboard else "out of", run.legs + int(aboard), sum, " and ".join(arms_), road.gold.purse.has, Arm.named(hero.sword, hero.sword.plus), Arm.named(hero.gun, hero.gun.plus)],
				road.gold.purse.has == sum and arms_ == [Arm.named(hero.sword, hero.sword.plus), Arm.named(hero.gun, hero.gun.plus)])
	brought = road.gold.purse.has
	lost = 0
	fell = 0
	paid = 0


func _enter(i: int) -> void:
	super(i)
	if fell > 0:
		_says("in room %d" % i)


func _physics_process(d: float) -> void:
	super(d)
	most = maxi(most, road.gold.pieces.size())
	after += int(run.legs >= rides)
	if after > 240 or ticks > LONG:
		truth("%d of %d trains taken in %.0f minutes, she fell %d times, never more than %d plates at once" % [run.legs, rides, ticks / 3600.0, falls, most], run.legs >= rides)
		print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
		get_tree().quit(1 if fails > 0 else 0)


func note(what: String) -> void:
	super(what)
	if what.begins_with("pays "):
		paid += int(what.get_slice(" ", 1))
		print("      she %s" % what)


func _says(where: String) -> void:
	var lies := 0
	var comes := 0
	for p in road.gold.pieces:
		if p.hers:
			comes += p.worth
		else:
			lies += p.worth
	var hers := road.gold.purse.has + paid - brought
	truth("%s: %d have fallen and lost %d. She got %d and paid %d, %d are on their way, %d lie somewhere" % [where, fell, lost, hers, paid, comes, lies], hers + comes + lies == lost)

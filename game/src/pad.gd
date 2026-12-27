class_name Pad
extends RefCounted
## What the player is asking for this tick. The keyboard, a gamepad and the demo bot all fill in the same thing.

var x := 0.0
var y := 0.0
var deep := 0.0         ## how far down the stick is, from its middle. y only begins a third of the way out
var slant := false      ## the thumb on the page's stick only drifted down there: that takes stairs and drops through boards, but it is no pull (web/index.html)
var jump_held := false
var jump := false
var attack := false
var attack_held := false
var dodge := false
var heal := false
var shoot := false
var shoot_held := false
var take := false       ## what lies in a case (road/road.gd)
var take_held := false

var newest := 0.0       ## the direction that was pressed last

## What the player is holding, so the hints name the right buttons: "keys", "pad" or "touch".
static var holding := "keys"

const KEYS := {
	"left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "up": [KEY_W, KEY_UP, KEY_I], "down": [KEY_S, KEY_DOWN],      # I is the stick of the page: W and the arrow make her jump as well
	"jump": [KEY_SPACE, KEY_Z, KEY_W, KEY_UP], "attack": [KEY_J, KEY_X], "dodge": [KEY_K, KEY_SHIFT, KEY_C], "heal": [KEY_F, KEY_Q], "restart": [KEY_R],
	"shoot": [KEY_L, KEY_V, KEY_E], "take": [KEY_E], "slant": [KEY_G],
}
const BUTTONS := {
	"left": [JOY_BUTTON_DPAD_LEFT], "right": [JOY_BUTTON_DPAD_RIGHT], "up": [JOY_BUTTON_DPAD_UP], "down": [JOY_BUTTON_DPAD_DOWN],
	"jump": [JOY_BUTTON_A], "attack": [JOY_BUTTON_X], "dodge": [JOY_BUTTON_B, JOY_BUTTON_RIGHT_SHOULDER], "heal": [JOY_BUTTON_LEFT_SHOULDER],
	"restart": [JOY_BUTTON_BACK], "shoot": [JOY_BUTTON_Y], "take": [JOY_BUTTON_Y], "slant": [],
}
const STICK := {"left": [JOY_AXIS_LEFT_X, -1.0], "right": [JOY_AXIS_LEFT_X, 1.0], "up": [JOY_AXIS_LEFT_Y, -1.0], "down": [JOY_AXIS_LEFT_Y, 1.0],
	"shoot": [JOY_AXIS_TRIGGER_RIGHT, 1.0]}       # a finger of its own: guns are held while the thumb jumps and rolls


static func register() -> void:
	for a: String in KEYS:
		if InputMap.has_action(a):
			continue
		InputMap.add_action(a, 0.35)
		for k: int in KEYS[a]:
			var e := InputEventKey.new()
			e.physical_keycode = k as Key
			InputMap.action_add_event(a, e)
		for b: int in BUTTONS[a]:
			var e := InputEventJoypadButton.new()
			e.button_index = b as JoyButton
			InputMap.action_add_event(a, e)
		if a in STICK:
			var e := InputEventJoypadMotion.new()
			e.axis = STICK[a][0]
			e.axis_value = STICK[a][1]
			InputMap.action_add_event(a, e)
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	InputMap.action_add_event("attack", click)
	var right := InputEventMouseButton.new()
	right.button_index = MOUSE_BUTTON_RIGHT
	InputMap.action_add_event("dodge", right)


static func watch(e: InputEvent) -> void:
	if e is InputEventJoypadButton or (e is InputEventJoypadMotion and absf((e as InputEventJoypadMotion).axis_value) > 0.5):
		holding = "pad"
	elif e is InputEventKey and holding == "pad":
		holding = "keys"


func read() -> void:
	if Input.is_action_just_pressed("left"):
		newest = -1.0
	if Input.is_action_just_pressed("right"):
		newest = 1.0
	x = Input.get_axis("left", "right")
	x = 0.0 if absf(x) < 0.3 else signf(x)
	if Input.is_action_pressed("left") and Input.is_action_pressed("right"):
		x = newest                    # on a quick turn both keys are down for a moment: the last one wins, he never stops dead
	y = Input.get_axis("up", "down")
	deep = Input.get_action_raw_strength("down")
	slant = Input.is_action_pressed("slant")
	jump_held = Input.is_action_pressed("jump")
	jump = Input.is_action_just_pressed("jump")
	attack = Input.is_action_just_pressed("attack")
	attack_held = Input.is_action_pressed("attack")
	dodge = Input.is_action_just_pressed("dodge")
	heal = Input.is_action_just_pressed("heal")
	shoot = Input.is_action_just_pressed("shoot")
	shoot_held = Input.is_action_pressed("shoot")
	take = Input.is_action_just_pressed("take")
	take_held = Input.is_action_pressed("take")


func clear() -> void:
	x = 0.0
	y = 0.0
	deep = 0.0
	jump = false
	jump_held = false
	attack = false
	attack_held = false
	dodge = false
	heal = false
	shoot = false
	shoot_held = false
	take = false
	take_held = false

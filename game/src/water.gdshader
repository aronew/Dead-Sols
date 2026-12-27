shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
// Open water that mirrors the whole world. A second camera, as far below the water as the first is above it, sees what the water sees
// (scenery.gd). Here its picture is laid on the surface the way a background painter does it: torn into horizontal strokes, each of them
// shifted a little. On top of that lie the characters upside down, what has been spilled, a few pale glints, and the rings of rain and steps.
#include "res://src/look.gdshaderinc"
uniform sampler2D deep : filter_linear, repeat_disable;       // the world as seen from below the water
uniform sampler2D stage : filter_linear, repeat_disable;      // the sheet with the characters
uniform float pool = -1000.0;               // how high the water stands in the level
uniform float clock = 0.0;
uniform int river = 0;                      // the row of the palette that is water
uniform float drops = 1.0;                  // 0 under a roof: no rain falls on it
uniform float calm = 1.0;                   // 1: torn into strokes. Below 1 it lies still, and an upright edge stays one gentle wave (S.pool in place_kit.py)
uniform vec4 steps[8];                      // rings where something stepped or fell: x, depth, height, age in seconds
const float AWAY = 16.0;                    // from the camera to where the hero runs
varying vec3 at;
varying flat vec3 origin;                   // where this place is in the level

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	origin = MODEL_MATRIX[3].xyz;
	POSITION = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(at, 1.0));
	if (at.z > -0.01) {                                           // in front of the hero, like the floors there: see place.gdshader
		vec4 p = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(at.xy, min(at.z, 4.0), 1.0));
		POSITION.z = tucked(p, PROJECTION_MATRIX, CAMERA_POSITION_WORLD.z, 0.0) * POSITION.w;
	}
}

// Which stroke a point lies on, and how far across it. w: x, how deep in the level, how far away. They get thinner with the distance, but
// never thinner than a pencil line
float strokes(vec3 w) {
	float n = -534.0 * pow(w.z, -0.35);
	return n + 1.6 * soft(vec2(w.x * 3.2 / w.z + 7.0, n * 0.22));
}

// How far a stroke is shifted, sideways and upwards, seen from a hero's distance. Neighbours swing together, so an upright edge becomes a
// calm wave; one stroke in seven breaks out of it. It moves on twos, like everything here
vec2 sway(float stroke) {
	float t = floor(clock * 6.0) / 6.0;
	float a = hash(vec2(stroke, 3.0)) * 2.0 - 1.0, b = hash(vec2(stroke, 5.0)) * 2.0 - 1.0;
	float wave = sin(stroke * 0.62 + t * 1.3 + 3.0 * soft(vec2(stroke * 0.21, 2.0))) * (0.35 + 0.65 * soft(vec2(stroke * 0.13 - t * 0.2, 9.0)));
	return vec2(0.085 * wave + (hash(vec2(stroke, 7.0)) > 0.86 ? 0.26 * a : 0.0), 0.05 * b);
}

// Still water: the strokes swing together and flow into each other, and only one in thirty breaks out a little. n: strokes() as it is, not floored
vec2 rest(float n, float away) {
	float t = floor(clock * 6.0) / 6.0, s = floor(n), f = fract(n);
	f = f * f * (3.0 - 2.0 * f);
	vec2 w;
	for (int i = 0; i < 2; i++) {
		float q = s + float(i);
		w[i] = sin(q * 0.62 + t * 0.9 + 3.0 * soft(vec2(q * 0.21, 2.0))) * (0.35 + 0.65 * soft(vec2(q * 0.13 - t * 0.14, 9.0)));
	}
	float much = calm * (0.67 + 0.67 * clamp((away - 9.0) / 30.0, 0.0, 1.0));
	float out_ = hash(vec2(s, 7.0)) > 0.965 ? 0.09 * (hash(vec2(s, 3.0)) * 2.0 - 1.0) : 0.0;
	return vec2((0.085 * mix(w.x, w.y, f) + out_) * much, 0.05 * calm * calm * (hash(vec2(s, 5.0)) * 2.0 - 1.0));
}

vec2 swing(float n, float away) {
	return calm < 1.0 ? rest(n, away) : sway(floor(n));
}

float bright(vec3 c) {
	return dot(c, vec3(0.3, 0.6, 0.1));
}

// A colour as the water gives it back: bright things keep their strength, dark ones sink into the colour of the water
vec3 wash(vec3 c, vec3 w, float stroke, vec3 eye) {
	vec3 base = tone(river * 4);
	if (calm < 1.0) {                                             // black and clear: darkest right before us
		base *= 0.62 + 0.38 * clamp((w.z - 10.0) / 22.0, 0.0, 1.0);
		float keep = 0.62 + 0.34 * clamp((bright(c) - bright(base) + 0.04) / 0.24, 0.0, 1.0);
		keep *= hash(vec2(stroke, 11.0)) < 0.04 ? 0.82 : 1.0;
		keep *= (1.0 - 0.22 * clamp(((eye.y - pool) / w.z - 0.15) / 0.45, 0.0, 1.0)) * (0.72 + 0.28 * clamp((w.z - 10.0) / 12.0, 0.0, 1.0));
		return mix(base, c, keep * (1.0 - stark));
	}
	float much = mix(0.62, 0.88, smoothstep(-0.10, 0.12, bright(c) - bright(base)));
	much *= hash(vec2(stroke, 11.0)) < 0.07 ? 0.45 : 1.0;                    // a stroke left dry
	much *= mix(1.0, 0.72, smoothstep(0.15, 0.6, (eye.y - pool) / w.z));      // the steeper one looks into it, the less it mirrors
	return mix(base, c, much * (1.0 - stark));
}

// What the water sees at this point of the picture
vec3 mirrored(vec2 uv, vec3 w, float n) {
	float stroke = floor(n);
	float k = (0.25 + 0.05 * w.z / (1.0 + w.z / 55.0)) * AWAY / w.z;
	vec2 up = vec2(uv.x, 1.0 - uv.y) - swing(n, w.z) * k / view;
	vec3 c = textureLod(deep, up, 0.0).rgb;
	float dark = 1.0 - smoothstep(0.24, 0.42, bright(heaven(0.9)));
	if (dark > 0.0) {                                             // at night it pulls lights into long broken columns
		float pull = (hash(vec2(stroke, 23.0)) - 0.55) * (calm < 1.0 ? 1.0 * calm : 1.7) * (0.55 + 0.018 * w.z) * AWAY / w.z;
		vec3 l = textureLod(deep, up + vec2(0.0, pull / view.y), 0.0).rgb;
		c = mix(c, l, dark * smoothstep(0.16, 0.22, bright(l) - bright(c)));
	}
	return c;
}

// What has been spilled into it hangs there in clouds, dense in the middle, and thins out (stains.gd).
vec3 clouds(vec3 c, vec2 q, float px) {
	vec2 flow = vec2(soft(q * 1.1 + vec2(clock * 0.13, 0.0)), soft(q * 1.1 + vec2(40.0, clock * 0.11))) - 0.5;
	vec2 d = on_floor(vec3(q.x + flow.x * 0.9, pool, q.y + flow.y * 0.5));
	float much = max(d.x, d.y);
	if (much < 0.02) {
		return c;
	}
	float e = much + (soft(q * vec2(2.0, 4.4) + flow * 2.0) - 0.5) * 0.42 * smoothstep(1.0, 0.5, much);
	float w = clamp(px * 3.0, 0.012, 0.2);
	bool black = d.y > d.x;
	vec3 k = quiet(mix((black ? oil_dark : blood) * day_tint, black ? stark_ink : stark_red, stark));
	return mix(c, k, 0.46 * smoothstep(0.17 - w, 0.17 + w, e) + 0.36 * smoothstep(0.52 - w, 0.52 + w, e));
}

float line(float d, float r, float w) {
	return 1.0 - smoothstep(0.5 * w, 1.3 * w, abs(d - r));
}

void fragment() {
	if (elsewhere(SCREEN_UV)) {
		discard;
	}
	vec3 eye = CAMERA_POSITION_WORLD;
	vec3 w = vec3(at.x, at.z, eye.z - at.z);
	float n = strokes(w);
	float stroke = floor(n);
	vec3 c = wash(mirrored(SCREEN_UV, w, n), w, stroke, eye);
	if (abs(at.z) < 5.0) {
		c = clouds(c, at.xz, fwidth(at.x));
	}
	if (at.z > 0.0) {                                             // what stands on her sheet, from her feet downwards
		vec2 s = vec2((at.x - eye.x) * AWAY / w.z, (eye.y - pool) * at.z / w.z + pool - eye.y) - swing(n, w.z) * 1.05;
		vec4 who = textureLod(stage, vec2(s.x / view.x + 0.5, 0.5 - s.y / view.y), 0.0);
		c = mix(c, wash(who.rgb / max(who.a, 0.001), w, stroke, eye), who.a);
	}
	vec3 pale = quiet(mix(mix(heaven(0.9), vec3(1.0), 0.30), stark_sky, stark));
	float r1 = hash(vec2(stroke, 13.0)), r2 = hash(vec2(stroke, 17.0));
	float g = at.x * 5.4 / w.z + r1 * 9.0 + floor(clock * 6.0) * 0.010 * (0.5 + r2);
	float here = hash(vec2(floor(g), stroke) + 40.0);
	float lie = fract(g), across = fract(n);
	if (here > (calm < 1.0 ? 0.93 : 0.86) && lie > here - 0.80 && lie < here - 0.80 + 0.5 * r2 + 0.10 && across > 0.25 && across < 0.70) {
		c = mix(c, pale, calm < 1.0 ? 0.24 : 0.42);
	}
	if (calm < 1.0) {                                             // close to us long lens-shaped strokes of the sky, gliding slowly
		vec2 q = vec2(at.x * 0.36 + floor(clock * 6.0) * 0.006, at.z * 2.1);
		float swell = 0.72 * soft(q + 3.0) + 0.28 * soft(q * vec2(2.3, 1.7) + 21.0);
		c = mix(c, mix(tone(river * 4), pale, 0.30), smoothstep(0.715, 0.735, swell) * clamp((19.0 - w.z) / 5.0, 0.0, 1.0) * 0.62);
	}
	float near = 1.0 - smoothstep(22.0, 40.0, w.z);
	if (near > 0.0) {                                             // rings of the rain: few, wide, thin
		vec2 cell = vec2(2.9, 1.5);
		vec2 p = at.xz / cell + vec2(0.31, 0.17) + vec2(0.0, floor(at.x / cell.x) * 0.37);
		vec2 id = floor(p);
		float h = hash(id + 17.0);
		float beat = clock * (0.42 + 0.25 * h) + h * 7.0;
		float t = fract(beat), turn = floor(beat);
		if (hash(id + turn * 3.1) < 0.55 * day_air.x * drops) {
			vec2 o = (fract(p) - 0.5 - (vec2(hash(id + 5.0 + turn), hash(id + 9.0 + turn)) - 0.5) * vec2(0.6, 0.35)) * cell;
			float d = length(o), wide = max(fwidth(d), 0.004);
			float ring = line(d, 0.10 + 0.52 * (1.0 - (1.0 - t) * (1.0 - t)), wide) * step(0.24, fract(atan(o.y, o.x) * 0.159 + h * 3.0));
			c = mix(c, pale, ring * (1.0 - t * t) * 0.62 * near);
		}
	}
	for (int i = 0; i < 8; i++) {                                 // and of the steps
		float age = steps[i].w / 1.1;
		if (age < 1.0 && abs(steps[i].z + origin.y - pool) < 0.3) {
			float d = length((at.xz - origin.xz - steps[i].xy) * vec2(1.0, 1.25)), wide = max(fwidth(d), 0.004);
			float grown = 1.0 - exp(-2.6 * age);
			c = mix(c, pale, max(line(d, 0.10 + 1.55 * grown, 1.2 * wide), 0.7 * line(d, 1.0 * grown, wide)) * (1.0 - age));
		}
	}
	ALBEDO = c;
}

shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, ambient_light_disabled, fog_disabled;
// A wet floor, drawn the way a background painter does it: the wall behind stands on its head in the floor, torn into
// horizontal strokes, with a few pale glints and the rings of the rain.
#include "res://src/look.gdshaderinc"
uniform sampler2D mirror : filter_nearest, repeat_disable;
uniform vec4 mirror_box;                    // x from, x to, z from, z to
uniform sampler2D stage : filter_linear, repeat_disable;
uniform float back = -4.4;                  // where the wall stands
uniform float clock = 0.0;
uniform float drops = 1.0;                  // 0 under a roof: no rain falls on it
uniform int river = -1;                     // the row of the palette that is water at every hour
uniform vec4 steps[8];                      // rings where something stepped or fell: x, depth, height, age in seconds
varying flat vec2 k;                        // row of the palette. 1: boards, stone or steel. Puddles lie on them, the rest only shines
varying vec3 at;
varying flat vec3 eye;                      // the camera, seen from this place
varying flat vec3 origin;                   // where this place is in the level

void vertex() {
	k = vec2(UV.x, UV.y > 3.5 ? 1.0 : 0.0);
	at = VERTEX;
	origin = MODEL_MATRIX[3].xyz;
	eye = CAMERA_POSITION_WORLD - origin;
	POSITION = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
	if (mod(UV.y, 4.0) > 1.5) {
		vec4 p = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX.xy, -0.02, 1.0);
		POSITION.z = p.z / p.w * POSITION.w;
	}
}

// the colour seen at a point of the wall behind
vec4 behind(vec2 q) {
	vec2 uv = vec2((q.x - mirror_box.x) / (mirror_box.y - mirror_box.x), (mirror_box.w - q.y) / (mirror_box.w - mirror_box.z));
	vec3 m = textureLod(mirror, uv, 0.0).rgb * 255.0;
	if (m.r > 254.5) {
		return vec4(sky(vec2(0.0, 0.7)), 0.0);
	}
	vec3 c = mix(tone(lit(int(m.r + 0.5) * 4 + int(m.g + 0.5))), sky(vec2(0.0, 0.7)), m.b / 100.0);
	return vec4(c, 1.0);
}

// Where water gathers on boards and stone: 0 to 1
float hollow(vec2 q, float height) {
	return 0.80 * soft(vec2(q.x * 0.27 + height * 2.7, q.y * 0.72 + height)) + 0.20 * soft(vec2(q.x * 0.9 + 5.0, q.y * 2.1 + height * 3.1));
}

void fragment() {
	if (elsewhere(SCREEN_UV)) {
		discard;
	}
	float wet = day_air.y;
	bool flows = int(k.x + 0.5) >> 2 == river;
	float damp = flows ? 1.0 : wet;
	vec3 base = tone(int(k.x + 0.5));
	float pool = 1.0, rim = 0.0;
	vec3 across = cross(dFdx(at), dFdy(at));
	float tilt = across.x / max(length(across), 1e-6) * sign(across.y);      // which way the floor falls: nothing gathers on a slope
	bool falls = !flows && abs(tilt) > 0.08;
	if (falls) {
		pool = 0.0;
		base *= mix(vec3(1.0), vec3(0.80, 0.84, 0.88), wet);
	} else if (k.y > 0.5) {
		float n = hollow(at.xz, at.y);
		float level = mix(0.64, 0.50, smoothstep(0.62, 1.0, wet));
		float e = max(fwidth(n), 0.002);
		pool = smoothstep(level - 0.6 * e, level + 0.6 * e, n);
		rim = pool * (1.0 - smoothstep(level - 0.5 * e, level + 0.5 * e, hollow(at.xz + vec2(0.0, 0.045), at.y)));      // its near edge catches the light
		base *= mix(vec3(1.0), mix(vec3(0.80, 0.84, 0.88), vec3(0.72, 0.77, 0.82), pool), wet);      // wet boards are dark
	}
	float gone = eye.z - at.z;
	float reach = (at.z - back) / gone;                          // how far the mirrored ray still has to go to the wall
	// strokes: thin near the wall, thick near the viewer
	float row = floor(at.z * 7.0 + 0.8 * soft(vec2(at.x * 0.25, at.z * 3.0)));
	float r1 = hash(vec2(row, 3.0)), r2 = hash(vec2(row, 11.0));
	float shift = (r1 - 0.5) * 0.16 + (r2 > 0.78 ? (r1 - 0.5) * 0.9 : 0.0);
	shift += (flows ? 0.11 : 0.05) * sin(floor(clock * 5.0) * 1.7 + row * 2.3);
	vec2 q = vec2(at.x + (at.x - eye.x) * reach + shift, at.y + (eye.y - at.y) * reach);
	vec4 m = behind(q);
	float bright = dot(m.rgb, vec3(0.3, 0.6, 0.1));
	float under = dot(base, vec3(0.3, 0.6, 0.1));
	float fade = smoothstep(-0.2, 2.6, at.z - back) * 0.25;
	float amount = (bright > under ? 0.80 : 0.52) - fade;
	amount *= r2 < 0.12 ? 0.35 : 1.0;                            // a stroke left dry
	amount *= mix(0.30, 1.0, pool);
	vec3 c = mix(base, m.rgb, amount * (flows ? 0.8 : wet));
	if (falls) {                                                 // a slope mirrors no wall, it only shines a little
		c = mix(base, sky(vec2(0.0, 0.3)), 0.14 * wet);
	}
	// the characters, seen upside down in the strip in front of them
	if (at.z > 0.0 && !falls) {
		float up = (eye.y - at.y) * at.z / gone;
		vec2 s = vec2(at.x + (at.x - eye.x) * at.z / gone + shift * 0.35, at.y + up);
		vec2 uv = vec2((s.x - eye.x) / view.x + 0.5, 0.5 - (s.y - eye.y) / view.y);
		vec4 who = textureLod(stage, uv, 0.0);
		c = mix(c, pow(who.rgb / max(who.a, 0.001), vec3(2.2)) * 0.62, who.a * 0.62 * damp * mix(0.35, 1.0, pool));
	}
	if (!flows) {
		vec3 spot = vec3(at.x, at.y, at.z) + origin;
		c = mix(c, spill(c, on_floor(spot), spot.xz, fwidth(at.x) * 2.0, (int(k.x + 0.5) & 3) == 0 ? 0.0 : 1.0), 0.93);
	}
	// glints: a few long pale strokes that lie still
	vec2 g = vec2(at.x * 0.42 + r1 * 9.0 + (flows ? floor(clock * 8.0) * 0.012 * (0.5 + r2) : 0.0), row);
	float here = hash(floor(g) + 40.0);
	float lie = fract(g.x);
	float stroke = fract(at.z * 7.0 + 0.8 * soft(vec2(at.x * 0.25, at.z * 3.0)));
	if (!falls && here > 0.80 && lie > here - 0.72 && lie < here - 0.72 + 0.55 * r2 + 0.15 && stroke > 0.35 && stroke < 0.62) {
		c = mix(c, sky(vec2(0.0, 0.0)), 0.55 * damp * mix(0.5, 1.0, pool));
	}
	c = mix(c, sky(vec2(0.0, 0.0)), 0.45 * rim * damp);
	if (falls && day_air.x > 0.0) {                              // the rain runs down it in thin threads, as thin as a line of the drawing
		float s = at.z * 2.4 + 0.25 * sin(at.x * 0.9 + at.z * 0.7);
		float mine = hash(vec2(floor(s), 23.0));
		float way = at.x * sign(tilt) * 0.42 - clock * (0.75 + 0.6 * mine) + mine * 13.0;
		float off = abs(fract(s) - 0.35 - 0.3 * hash(vec2(floor(way), floor(s) + 7.0))) / 2.4;
		float w = max(fwidth(at.z), 0.004);
		float on = 1.0 - smoothstep(0.45 * w, 1.0 * w, off);
		on *= step(0.45, hash(vec2(floor(way), floor(s)))) * smoothstep(0.0, 0.08, fract(way)) * (1.0 - smoothstep(0.3 + 0.4 * mine, 0.42 + 0.45 * mine, fract(way)));
		c = mix(c, sky(vec2(0.0, 0.0)), 0.55 * on * day_air.x * drops * (1.0 - smoothstep(0.10, 0.2, w)));
	}
	// rings of the rain: few, wide, thin
	vec2 cell = vec2(2.9, 1.5);
	vec2 p = at.xz / cell + vec2(0.31, 0.17) + vec2(0.0, floor(at.x / cell.x) * 0.37);
	vec2 id = floor(p);
	float h = hash(id + 17.0);
	float beat = clock * (0.42 + 0.25 * h) + h * 7.0;
	float t = fract(beat);
	float turn = floor(beat);
	if (hash(id + turn * 3.1) < 0.42 * day_air.x * drops * pool) {
		vec2 o = (fract(p) - 0.5 - (vec2(hash(id + 5.0 + turn), hash(id + 9.0 + turn)) - 0.5) * vec2(0.6, 0.35)) * cell;
		float d = length(o);
		float rr = 0.10 + 0.42 * (1.0 - (1.0 - t) * (1.0 - t));
		float w = max(fwidth(d), 0.004);
		float ring = 1.0 - smoothstep(0.5 * w, 1.2 * w, abs(d - rr));
		ring *= step(0.24, fract(atan(o.y, o.x) * 0.159 + h * 3.0));
		c = mix(c, sky(vec2(0.0, 0.0)), ring * (1.0 - t * t) * 0.62);
	}
	for (int i = 0; i < 8; i++) {
		float age = steps[i].w;
		if (age < 0.75 && abs(steps[i].z - at.y) < 0.3) {          // over a step or two of a stair as well
			float d = length((at.xz - steps[i].xy) * vec2(1.0, 1.25));
			float grown = 1.0 - exp(-4.0 * age);
			float w = max(fwidth(d), 0.004);
			float on = 1.0 - smoothstep(0.6 * w, 1.5 * w, abs(d - (0.10 + 0.95 * grown)));
			on = max(on, 0.7 * (1.0 - smoothstep(0.5 * w, 1.2 * w, abs(d - 0.62 * grown))));
			c = mix(c, sky(vec2(0.0, 0.0)), on * (1.0 - age / 0.75) * damp);
		}
	}
	ALBEDO = airy(c, at.z);
}

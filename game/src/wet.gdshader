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
uniform float soaked = 0.0;                 // so wet it is at least, whatever the weather
uniform int river = -1;                     // the row of the palette that is water at every hour
uniform vec4 steps[8];                      // rings where something stepped or fell: x, depth, height, age in seconds
uniform int lights = 0;                     // light that stands in the air behind it (figure.gd): how many,
uniform vec4 light_at[6];                   // x, the height of its foot, how far towards the viewer, how high it is
uniform vec4 light_box[6];                  // what its picture shows, in shares of its height: from x, to x, from and to a height
uniform vec4 light_pic[6];                  // and where that is on the sheet
uniform vec4 light_ids[6];                  // its rows of the palette, times four: deep, mid, light. How much of it is there
uniform sampler2D glow : filter_nearest, repeat_disable;     // green: which of the three it has at a spot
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
		POSITION.z = tucked(POSITION, PROJECTION_MATRIX, CAMERA_POSITION_WORLD.z, origin.z) * POSITION.w;
	}
}

// The colour seen at a point of the wall behind. hidden: which of the lights in the air that wall stands before
vec4 behind(vec2 q, out int hidden) {
	vec2 uv = vec2((q.x - mirror_box.x) / (mirror_box.y - mirror_box.x), (mirror_box.w - q.y) / (mirror_box.w - mirror_box.z));
	vec3 m = textureLod(mirror, uv, 0.0).rgb * 255.0;
	hidden = 0;
	if (m.r > 254.5) {
		return vec4(sky(vec2(0.0, 0.7)), 0.0);
	}
	hidden = int(m.g + 0.5) >> 2;
	vec3 c = mix(tone(lit(int(m.r + 0.5) * 4 + (int(m.g + 0.5) & 3))), sky(vec2(0.0, 0.7)), m.b / 100.0);
	return vec4(c, 1.0);
}

// One of the lights in the air, laid over the colour of the floor. The strokes are finer than those of the wall and end where they like
vec3 shone(vec3 c, int i, float much) {
	float lie = at.z * 11.0 + 0.6 * soft(vec2(at.x * 0.3, at.z * 4.0));
	float n = floor(lie);
	float z = at.z - (fract(lie) - 0.5) / 11.0;                  // all of a stroke shows one height
	vec4 l = light_at[i], b = light_box[i];
	float go = (z - l.z) / (eye.z - z);
	float r = hash(vec2(n, 31.0));
	float jag = (r - 0.5) * 0.26 + (hash(vec2(n, 37.0)) > 0.72 ? (r - 0.5) * 0.9 : 0.0) + 0.05 * sin(floor(clock * 5.0) * 1.7 + n * 2.3);
	vec2 p = vec2(at.x + (at.x - eye.x) * go + jag * (1.0 + go), at.y + (eye.y - at.y) * go) - l.xy;
	p /= l.w;
	float over = max(max(p.y - 0.95, 0.05 - p.y), 0.0);          // above and below it the light is drawn out, and fades
	p.y = clamp(p.y, 0.05, 0.95);
	if (p.x <= b.x || p.x >= b.y) {
		return c;
	}
	vec2 at_ = mix(light_pic[i].xy, light_pic[i].zw, vec2((p.x - b.x) / (b.y - b.x), (b.w - p.y) / (b.w - b.z)));
	int t = int(textureLod(glow, at_, 0.0).g * 3.1875 + 0.5);
	if (t == 0) {
		return c;
	}
	// the water lies in patches: the light breaks up into a few bundles of strokes, and the stone shows between them
	float lies = 0.80 * soft(vec2((at.x + jag * 0.7) * 0.75, 19.0 + 7.0 * float(i))) + 0.36 * soft(vec2((at.x + jag * 0.5) * 2.3, n * 0.83));
	if (lies < 0.54) {
		return c;
	}
	int id = int((t == 1 ? light_ids[i].x : t == 2 ? light_ids[i].y : light_ids[i].z) + 0.5);
	float a = now(id).a * light_ids[i].w * much * exp(-over * l.w / 5.0) * (hash(vec2(n, 41.0)) < 0.14 ? 0.25 : 0.92);
	return mix(c, tone(id), a * (1.0 - stark));
}

// Where water gathers on boards and stone: 0 to 1
float hollow(vec2 q, float height) {
	return 0.80 * soft(vec2(q.x * 0.27 + height * 2.7, q.y * 0.72 + height)) + 0.20 * soft(vec2(q.x * 0.9 + 5.0, q.y * 2.1 + height * 3.1));
}

void fragment() {
	if (elsewhere(SCREEN_UV) || walled(at + origin)) {
		discard;
	}
#ifdef COVER
	if (covers(SCREEN_UV, CAMERA_POSITION_WORLD, VIEWPORT_SIZE.y) == 0) {
		discard;
	}
#endif
	float wet = max(day_air.y, soaked);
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
	int hidden;
	vec4 m = behind(q, hidden);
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
	for (int i = 0; i < lights && !falls; i++) {                 // light in the air stands far behind that wall: it lies below itself, in strokes of its colours
		if ((hidden >> i & 1) == 0) {
			c = shone(c, i, damp * mix(0.35, 1.0, pool));
		}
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

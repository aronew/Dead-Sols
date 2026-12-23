shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Water that runs off the edges of floors and roofs, and the rain where it hits the ground. art/ink/place.py says where. Every spot is a
// small upright sheet that always looks at the viewer.
#include "res://src/look.gdshaderinc"
uniform float clock = 0.0;
varying flat vec4 how;          // 0 drops that fall one by one, 1 a thin string, 2 rain on the floor, 3 such a drop lands, 4 a string lands.
varying vec2 at;                // How far it falls, when, and which. at: across, and down from its top (or up from the floor), in cells
const float HANGS = 0.45;       // seconds a drop gathers before it falls
const float PULL = 26.0;        // half of what it falls faster every second, in cells
const float SPLASH = 0.20;      // seconds a splash lasts

void vertex() {
	how = CUSTOM0;
	vec3 p = VERTEX;
	bool falls = how.x < 1.5;
	float wide = falls ? 0.09 : 0.20;
	float tall = falls ? how.y : 0.27;
	if (!falls && how.x < 2.5) {        // every drop of rain lands somewhere else
		float turn = floor(clock / mix(0.45, 1.3, how.w) + how.z);
		p.x += (hash(vec2(turn, how.w * 91.0)) - 0.5) * 0.9;
	}
	p.x += UV.x * wide;
	p.y += UV.y * (falls ? -tall : tall);
	at = vec2(UV.x * wide, UV.y * tall);
	POSITION = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(p, 1.0));
}

// One stroke of a pen: from a to b, w wide at a and thin at b
float dash(vec2 p, vec2 a, vec2 b, float w, float px) {
	vec2 d = b - a;
	float u = clamp(dot(p - a, d) / dot(d, d), 0.0, 1.0);
	float r = w * (1.0 - 0.75 * u);
	return 1.0 - smoothstep(r - px * 0.6, r + px * 0.6, length(p - a - d * u));
}

// A small crown of water. t: 0 when it hits, 1 when it is gone
float crown(float t, float big, float px) {
	float s = big * (0.35 + 0.65 * sqrt(t));
	float a = 0.0;
	for (int i = -1; i < 2; i++) {
		float lean = float(i) * (0.95 + 0.3 * how.w);
		vec2 d = vec2(lean, i == 0 ? 1.0 : 0.72) * s;
		a = max(a, dash(at, d * (0.25 + 0.55 * t) + vec2(0.0, 0.01), d * (0.62 + 0.38 * t), 0.010 + 0.25 * px, px));
	}
	return a * (1.0 - t * t);
}

void fragment() {
	if (elsewhere(SCREEN_UV)) {
		discard;
	}
	float px = max(fwidth(at.x), 0.0005);
	float rain = day_air.x;
	float a = 0.0;
	bool alone = how.x < 0.5 || how.x > 2.5 && how.x < 3.5;
	if (alone) {                                       // after the rain it goes on dripping, slower and slower
		float every = mix(0.8, 2.7, how.w);
		float q = clock / every + how.z;
		float much = max(rain, 0.7 * smoothstep(0.62, 1.0, day_air.y));
		if (hash(vec2(floor(q), how.w * 91.0)) < 0.92 * much) {
			float t = fract(q) * every - HANGS;
			if (how.x > 2.5) {
				t = (t - sqrt(how.y / PULL)) / SPLASH;
				a = t > 0.0 && t < 1.0 ? crown(t, 0.17, px) : 0.0;
			} else if (t < 0.0) {
				float r = 0.026 * (1.0 + t / HANGS);
				a = 1.0 - smoothstep(r - px * 0.5, r + px * 0.5, length((at - vec2(0.0, r)) * vec2(1.0, 0.8)));
			} else {
				float s = PULL * t * t;
				float blur = clamp(2.0 * PULL * t * 0.021, 0.05, 0.55);
				a = dash(at, vec2(0.0, s), vec2(0.0, max(s - blur, 0.0)), 0.012 + 0.35 * px, px);
			}
		}
	} else if (how.x < 1.5) {                          // thick where it leaves the edge, torn further down
		float down = at.y / how.y;
		float x = 0.05 * (soft(vec2(at.y * 1.1 - clock * 7.0, how.w * 40.0)) - 0.5) * min(at.y, 2.0);
		float torn = soft(vec2(at.y * 1.15 - clock * 11.0, how.w * 77.0)) + 0.55 * (1.0 - min(at.y / 2.2, 1.0));
		float w = mix(0.020, 0.008, min(at.y / 3.0, 1.0)) + 0.25 * px;
		a = (1.0 - smoothstep(w - px * 0.6, w + px * 0.6, abs(at.x - x))) * smoothstep(0.40, 0.52, torn) * smoothstep(0.25, 0.6, rain);
		a *= how.y > 6.9 ? 1.0 - smoothstep(3.0, 7.0, at.y) : 1.0;
	} else {
		float every = how.x > 3.5 ? 0.24 : mix(0.45, 1.3, how.w);
		float q = clock / every + how.z;
		float t = fract(q) * every / SPLASH;
		if (t < 1.0 && (how.x > 3.5 || hash(vec2(floor(q), how.w * 53.0)) < rain)) {
			a = crown(t, how.x > 3.5 ? 0.20 : mix(0.11, 0.19, how.w), px) * (how.x > 3.5 ? smoothstep(0.25, 0.6, rain) : 1.0);
		}
	}
	ALBEDO = mix(sky(vec2(0.0, 0.2)), stark > 0.5 ? stark_ink : vec3(1.0), 0.62);
	ALPHA = a * 0.78;
}

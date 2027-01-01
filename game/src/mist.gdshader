shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// What is soft in a place: sheets of mist that lie on a river, the glow round a lamp or the moon, long clouds (S.mist, S.shine, S.clouds in
// place_kit.py). Everything else is flat and hard; this is only air.
#include "res://src/look.gdshaderinc"
uniform float clock = 0.0;
uniform int moon_glow = -1;  // the row of the light round the moon of this area, and how far the moon is drawn from where it was built
uniform vec2 moon_by = vec2(0.0);
varying flat vec2 k;         // palette entry, how dense
varying vec4 a;              // mist: how far from its left and right end, height, seed. A glow: from -1 to 1
varying flat vec4 b;         // mist: its foot, its top, how torn, and the kind: 0 mist, 1 a glow, 2 clouds
varying vec3 spot;
varying float along;

void vertex() {
	k = UV;
	a = CUSTOM0;
	b = CUSTOM1;
	along = VERTEX.x;
	if (moon_glow >= 0 && VERTEX.z < -60.0 && int(UV.x + 0.5) >> 2 == moon_glow) {
		VERTEX.xy += moon_by;
	}
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
}

float drift(vec2 p) {
	return 0.55 * soft(p) + 0.29 * soft(p * 2.1 + 17.0) + 0.16 * soft(p * 4.3 + 41.0);
}

void fragment() {
	if (elsewhere(SCREEN_UV) || walled(spot)) {
		discard;
	}
	int id = int(k.x + 0.5);
	vec3 c = tone(id);
	float on;
	if (b.w > 1.5) {
		vec2 p = vec2(along * 0.021 + clock * 0.0009, a.z * 0.105) + a.w * 7.3;
		p += 1.5 * vec2(soft(p * vec2(1.1, 0.8) + 3.0), 0.55 * soft(p * vec2(1.3, 0.7) + 30.0));
		float m = 0.80 * drift(p) + 0.20 * drift(p * vec2(1.4, 2.6) + 50.0);
		float thin = smoothstep(0.50, 0.57, m) * 0.60, bright_ = smoothstep(0.585, 0.64, m) * 0.55, dark = smoothstep(0.44, 0.36, m) * 0.55;
		c = mix(c, tone(id + 4), bright_);
		on = max(thin, bright_);
		c = mix(c, tone(id + 8), step(on, dark));
		on = max(on, dark) * smoothstep(b.x, b.x + 0.35 * (b.y - b.x), a.z);
	} else if (b.w > 0.5) {
		float d = clamp(1.0 - length(a.xy), 0.0, 1.0);
		on = d * d * (3.0 - 2.0 * d);
	} else {
		float x = along + a.w * 37.0 + clock * 0.16, high = b.y - b.x;
		float t = clamp((b.y + (drift(vec2(x * 0.075, a.w)) - 0.5) * high * 1.2 - a.z) / high, 0.0, 1.0);
		t = t * t * (3.0 - 2.0 * t);
		float low = clamp((a.z - b.x) / min(2.2 * high, 1.1) + 1.0, 0.0, 1.0);
		float torn = drift(vec2(x * 0.06, a.z * 0.42 + a.w * 3.0));
		on = t * low * clamp(1.0 - b.z + 2.0 * b.z * (torn - 0.1), 0.0, 1.15) * clamp(a.x / 4.0, 0.0, 1.0) * clamp(a.y / 4.0, 0.0, 1.0);
	}
	on += (hash(FRAGCOORD.xy) - 0.5) * 0.012 * step(0.004, on);          // no steps in it
	ALBEDO = c;
	ALPHA = clamp(on * k.y, 0.0, 1.0) * (1.0 - stark) * (1.0 - 0.6 * hush);
}

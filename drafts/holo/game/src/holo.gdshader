shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Light that stands in the air: flat clean tones, thin bright lines, a very fine net over all of it, rings that glide round it, a foot that
// runs out in shreds, and a faint glow. Everything behind it shows through. How strong it is at which hour, its rows of the palette say.
#include "res://src/holo.gdshaderinc"
uniform sampler2D glow : filter_linear, repeat_disable;      // red: how strongly the air round it glows
uniform float foot = 0.0;           // the lowest part of it, in which it dissolves
uniform float strength = 1.0;       // less when it passes in front of the hero, or comes and goes
uniform float breath = 1.0;
uniform float fades = 1.0;          // 0: the lines of flat paint, which are as solid as a wall

// The net, as the lamp throws it: thin lines, never closer than nine pixels, here a little stronger, there a little weaker
float net(vec2 q) {
	float s = 0.0215 * exp2(max(0.0, ceil(log2(9.0 / (0.0215 * size)))));
	vec2 p = vec2(q.x, q.y + 0.09 * q.x * q.x) / s;
	vec2 id = floor(p + 0.5);
	vec2 on = clamp(max(0.0017 * size, 0.55) + 0.5 - abs(p - id) * s * size, 0.0, 1.0);
	on.x *= 0.30 + 0.70 * soft(vec2(id.x * 3.7, p.y * 0.33));
	on.y *= 0.30 + 0.70 * soft(vec2(p.x * 0.33, id.y * 3.7 + 50.0));
	return max(on.x, on.y);
}

// How much of it is left near its foot: upright shreds, each as long as it likes, that end in points
float torn(vec2 q) {
	float t = q.y / max(foot, 1e-4);
	if (foot <= 0.0 || t >= 1.0) {
		return 1.0;
	}
	float left = 0.0;
	for (int i = 0; i < 2; i++) {
		float s = max(i == 0 ? 0.021 : 0.0085, (i == 0 ? 7.0 : 3.0) / size);
		float x = q.x / s + 0.45 * sin(q.x * 61.0 + float(i) * 2.0);
		float n = floor(x);
		float h = hash(vec2(n, 3.0 + float(i)));
		float ends = 0.74 * h + 0.05 * sin(clock * 0.31 + h * 40.0);
		float w = (t - ends) / (0.16 + 0.30 * hash(vec2(n, 9.0)));
		left += (i == 0 ? 0.62 : 0.38) * clamp((w - abs(fract(x) - 0.5) * 2.0) * s * size * 0.5 + 0.5, 0.0, 1.0);
	}
	return left * smoothstep(-0.12, 0.75, t);
}

void fragment() {
	if (elsewhere(SCREEN_UV)) {
		discard;
	}
	int kind = int(k.y + 0.5);
	vec4 c = kind == FACE ? facing(k.w) : look_of(k.x);
	float on = 1.0;
	if (kind == GLOW) {
		float streaks = 0.80 + 0.40 * soft(vec2(pen.y * 46.0, 1.0));
		on = textureLod(glow, fig, 0.0).r * streaks * (2.0 * breath - 1.0);
		c.a += (hash(FRAGCOORD.xy) - 0.5) * 0.02 * step(0.004, on);      // no steps in it
	} else if (kind == FILL || kind == FACE) {
		if (is_light > 0.5) {
			float n = net(fig);
			c = mix(c, look_of(ids[3]), 0.13 * n);
			on = torn(fig) * breath * (0.95 + 0.10 * soft(vec2(fig.x * 70.0, 5.0)));
		}
	} else {
		float d = kind == LINE ? pen.x : abs(pen.x) - pen.y;
		on = clamp(0.5 - d, 0.0, 1.0);
		if (is_light > 0.5) {                       // a line of light shines a little
			on = max(on, 0.20 * pow(clamp(1.0 - max(d, 0.0) / (pen.z + 0.5), 0.0, 1.0), 2.0));
			on *= kind == RING ? 1.0 : torn(fig);
		}
		on *= k.w;
	}
	ALBEDO = is_light > 0.5 ? mix(c.rgb, sky(SCREEN_UV), k.z) : aired(c.rgb, (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).z, SCREEN_UV);
	ALPHA = clamp(c.a * on, 0.0, 1.0) * strength * mix(1.0, (1.0 - stark) * (1.0 - 0.6 * hush), fades);
}

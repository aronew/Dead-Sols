shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Light that stands in the air: flat clean tones, thin bright lines, a very fine net over all of it, rings that glide round it, a foot that
// runs out in shreds, and a faint glow. Everything behind it shows through. How strong it is at which hour, its rows of the palette say.
#include "res://src/holo.gdshaderinc"
uniform sampler2D glow : filter_linear, repeat_disable;      // red: how strongly the air round it glows
uniform float foot = 0.0;           // the lowest part of it, in which it dissolves
uniform float mesh = 0.0;           // how wide the meshes of the net are. 0: it has none
uniform float rim = 0.0;            // how much paler a round body gets towards its edge
uniform float strength = 1.0;       // less when it passes in front of the hero, or comes and goes
uniform float breath = 1.0;
uniform float fades = 1.0;          // 0: the lines of flat paint, which are as solid as a wall

// The net, as the lamp throws it: thin lines, never closer than nine pixels, here a little stronger, there a little weaker. A wide one is bent like a globe's
float net(vec2 q) {
	if (mesh <= 0.0) {
		return 0.0;
	}
	float s = mesh * exp2(max(0.0, ceil(log2(9.0 / (mesh * size)))));
	float bow = mesh > 0.05 ? 0.42 : 0.09;
	vec2 p = vec2(q.x * (1.0 + bow * 0.9 * (q.y - 0.5) * (q.y - 0.5)), q.y + bow * q.x * q.x) / s;
	vec2 id = floor(p + 0.5);
	vec2 on = clamp(max(0.0017 * size, 0.55) + 0.5 - abs(p - id) * s * size, 0.0, 1.0);
	on.x *= 0.30 + 0.70 * soft(vec2(id.x * 3.7, p.y * 0.33));
	on.y *= 0.30 + 0.70 * soft(vec2(p.x * 0.33, id.y * 3.7 + 50.0));
	return max(on.x, on.y);
}

// How much of it is left near its foot: it runs out in upright streaks, each as long as it likes
float torn(vec2 q) {
	float t = q.y / max(foot, 1e-4);
	if (foot <= 0.0 || t >= 1.0) {
		return 1.0;
	}
	float ends = 0.19 + 0.24 * soft(vec2(q.x * 22.0, clock * 0.06)) + 0.15 * soft(vec2(q.x * min(110.0, 0.10 * size), 7.0 + clock * 0.04));
	return smoothstep(ends - 0.24, ends + 0.44, t);
}

// The column of light it stands in: air that is brightest at its foot, a thin line at either side, and upright lines, each with its own strength,
// along which brighter stretches glide down
vec4 beam(float front, vec2 spot) {
	float up = pen.y;
	float s = 0.052 * exp2(max(0.0, ceil(log2(7.0 / (0.052 * size)))));
	float n = floor(fig.x / s);
	float h = hash(vec2(n, 71.0 + 8.0 * front));
	float to = abs(fract(fig.x / s) - 0.5 - 0.7 * (hash(vec2(n, 73.0 + 8.0 * front)) - 0.5)) * s * size;
	float thick = max(0.0011 * size, 0.5);
	float line = clamp(thick + 0.5 - to, 0.0, 1.0) * (0.08 + 0.50 * h * h) * (0.35 + 1.1 * soft(vec2(n * 7.3, fig.y * 2.6 + clock * (0.03 + 0.04 * h))));
	line *= smoothstep(1.0, 0.45, up) * smoothstep(0.0, 0.04 + 0.10 * hash(vec2(n, 79.0)), up);
	float side = (1.0 - abs(pen.x)) * pen.z * size;
	vec4 haze = look_of(ids[5]), pale = look_of(k.x);
	if (front > 0.5) {                              // before it only a few of the lines
		return vec4(pale.rgb, pale.a * line * step(0.45, h) * 0.8);
	}
	line = max(line, 0.45 * clamp(1.5 - side, 0.0, 1.0) * smoothstep(1.0, 0.3, up));
	float a = haze.a * (0.12 + 0.88 * pow(1.0 - up, 1.6)) * smoothstep(1.0, 0.72, up) * smoothstep(0.0, 0.05, up);
	a *= 0.72 + 0.42 * soft(vec2(fig.x * 11.0, 3.0)) + 0.20 * pen.x * pen.x;
	a += (hash(spot) - 0.5) * 0.012 * step(0.004, a);
	line *= pale.a;
	float all = a + line - a * line;
	return vec4(mix(haze.rgb, pale.rgb, line / max(all, 1e-4)), all);
}

void fragment() {
	if (elsewhere(SCREEN_UV)) {
		discard;
	}
	int kind = int(k.y + 0.5) & 7;
	float mine = float(int(k.y + 0.5) >> 3);
	vec4 c = kind == FACE ? facing(k.w) : look_of(k.x);
	float on = 1.0;
	if (kind == BEAM) {
		c = beam(mine, FRAGCOORD.xy);
		c.a *= breath;
	} else if (kind == GLOW) {
		float streaks = 0.80 + 0.40 * soft(vec2(pen.y * 46.0, 1.0));
		on = textureLod(glow, fig, 0.0).r * streaks * (2.0 * breath - 1.0);
		c.a += (hash(FRAGCOORD.xy) - 0.5) * 0.02 * step(0.004, min(on, c.a));      // no steps in it
	} else if (kind == FILL || kind == FACE) {
		if (is_light > 0.5) {
			c = mix(c, look_of(ids[2]), rim * smoothstep(0.30, 0.95, pen.x));
			vec4 l = look_of(ids[3]);                       // on dark tones the net is fainter, or it would look like squared paper
			float far = distance(c.rgb, l.rgb);
			c = mix(c, l, net(fig) * (mesh > 0.05 ? 0.42 : 0.085 / max(far, 0.25)));
			on = torn(fig) * breath * (0.95 + 0.10 * soft(vec2(fig.x * 70.0, 5.0)));
		}
	} else {
		float d = kind == LINE ? pen.x : abs(pen.x) - pen.y;
		on = clamp(0.5 - d, 0.0, 1.0);
		if (is_light > 0.5) {                       // a line of light shines a little
			on = max(on, 0.20 * pow(clamp(1.0 - max(d, 0.0) / (pen.z + 0.5), 0.0, 1.0), 2.0));
			on *= kind != RING ? torn(fig) : 0.30 + 0.95 * soft(vec2(fig.x * 1.7 + clock * 0.035, 11.0 + 5.0 * mine));
		}
		on *= k.w;
	}
	ALBEDO = is_light > 0.5 ? mix(c.rgb, sky(SCREEN_UV), k.z) : aired(c.rgb, (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).z, SCREEN_UV);
	ALPHA = clamp(c.a * on, 0.0, 1.0) * strength * mix(1.0, (1.0 - stark) * (1.0 - 0.6 * hush), kind == FILL ? 1.0 : fades);
}

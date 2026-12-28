shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Light in the air round a lamp that has just come on, and on the wet floor under it (lesson.gd): it only ever makes brighter what is behind it.

uniform vec3 tint : source_color = vec3(0.62, 1.0, 0.86);
uniform float strength = 0.0;       // 0: nothing at all
uniform float core = 0.24;          // so much of it is the lamp itself, which is bright enough: there it stays thin. 0: no lamp, it lies on a wet floor, torn into strokes
uniform float roof = 9.0;           // so high over its middle a ceiling ends it, in halves of its height

float odd(float n) {
	return fract(sin(n * 91.7 + 3.1) * 4375.5);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float much;
	if (core > 0.0) {
		float r = length(p);
		float soft = max(1.0 - r, 0.0);
		much = soft * soft * (0.55 + 0.45 * soft) * mix(0.35, 1.0, smoothstep(core * 0.8, core * 1.15, r));
		much *= 1.0 - smoothstep(roof - 0.05, roof + 0.015, -p.y);
	} else {
		float row = floor(UV.y * 34.0);
		float wide = (0.30 + 0.55 * odd(row)) * (1.0 - p.y * p.y);
		float off = (odd(row + 40.0) - 0.5) * 0.36 + 0.03 * sin(TIME * 1.6 + row);
		much = (1.0 - smoothstep(wide - 0.05, wide, abs(p.x - off))) * (0.45 + 0.55 * odd(row + 80.0)) + 0.35 * max(1.0 - length(p), 0.0);
	}
	ALBEDO = tint * strength * much;
	ALPHA = 1.0;
}

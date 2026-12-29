shader_type canvas_item;
// Her shadow (drinks/double.gd): the same drawing, printed in cream and one other colour. Its thin line stays a line, only a dark tone of that colour,
// her hair and the folds are the colour itself, her trousers a pale tint of it, and all that is light on her is cream.
#include "res://src/stark.gdshaderinc"
uniform vec3 ink : source_color = vec3(1.0, 0.467, 0.718);
uniform vec3 light : source_color = vec3(1.0, 0.98, 0.918);
uniform float much = 1.0;                   // how much of it is there
varying vec4 v;

void vertex() {
	v = COLOR;
}

vec3 print_of(vec3 was) {
	float lum = dot(was, vec3(0.3, 0.59, 0.11));
	if (fig_stark > 0.5) {
		return lum < 0.32 ? fig_shade : fig_light;
	}
	vec3 c = mix(ink * vec3(0.52, 0.30, 0.46), ink, smoothstep(0.080, 0.105, lum));
	c = mix(c, mix(ink, light, 0.55), smoothstep(0.210, 0.240, lum));
	c = mix(c, ink, smoothstep(0.32, 0.37, lum));
	c = mix(c, mix(ink, light, 0.70), smoothstep(0.47, 0.53, lum));
	return mix(c, light, smoothstep(0.62, 0.72, lum));
}

// The colours are changed in the drawing at its full size, and made small after that: the other way round every line would have a rim of steps.
void fragment() {
	vec2 dx = dFdx(UV) / 3.0;
	vec2 dy = dFdy(UV) / 3.0;
	vec4 sum = vec4(0.0);
	for (int i = -1; i <= 1; i++) {
		for (int k = -1; k <= 1; k++) {
			vec4 c = v * textureLod(TEXTURE, UV + float(i) * dx + float(k) * dy, 0.0);
			sum += vec4(print_of(c.rgb) * c.a, c.a);
		}
	}
	COLOR = vec4(sum.rgb / max(sum.a, 0.001), sum.a / 9.0 * much);
}

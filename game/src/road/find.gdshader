shader_type canvas_item;
// A drawing with a pale rim and a thin ink line round it, like a sticker: what she can take stands out from whatever is behind it.
#include "res://src/stark.gdshaderinc"
uniform vec4 rim : source_color = vec4(0.965, 0.925, 0.839, 1.0);
uniform vec4 ink : source_color = vec4(0.071, 0.125, 0.114, 1.0);
uniform float wide = 13.0;       // of the rim, in pixels of the drawing
uniform float line = 4.0;        // of the line round the rim

varying vec4 tint;

void vertex() {
	tint = COLOR;
	VERTEX += sign(VERTEX) * (wide + line + 2.0);      // the corners go out as far as the rim is wide, also of a picture that is turned over
	UV += (UV * 2.0 - 1.0) * (wide + line + 2.0) * TEXTURE_PIXEL_SIZE;
}

void fragment() {
	vec2 edge = step(vec2(0.0), UV) * step(UV, vec2(1.0));
	vec4 c = texture(TEXTURE, UV) * edge.x * edge.y;
	float near = c.a;
	float far = c.a;
	for (int i = 0; i < 20; i++) {
		float q = TAU * float(i) / 20.0;
		vec2 way = vec2(cos(q), sin(q)) * TEXTURE_PIXEL_SIZE;
		for (int j = 1; j <= 2; j++) {
			vec2 at = UV + way * wide * 0.5 * float(j);
			vec2 in_it = step(vec2(0.0), at) * step(at, vec2(1.0));
			near = max(near, texture(TEXTURE, at).a * in_it.x * in_it.y);
		}
		vec2 out_there = UV + way * (wide + line);
		vec2 in_that = step(vec2(0.0), out_there) * step(out_there, vec2(1.0));
		far = max(far, texture(TEXTURE, out_there).a * in_that.x * in_that.y);
	}
	far = max(far, near);
	vec3 tone = mix(ink.rgb, rim.rgb, near);
	tone = mix(tone, c.rgb, c.a);
	COLOR = vec4(fig_stark > 0.5 ? stark_of(tone) : tone * tint.rgb, far * tint.a);
}

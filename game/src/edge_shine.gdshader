shader_type canvas_item;
// A weapon that has been worked on and lies in no hand of hers: over a case with a pale rim and a thin ink line round it, as every other one there (road/find.gdshader),
// or at the smith's without the rim. Under his hammer it is nothing but light for a moment, and then one hard light runs over it, from the hilt to the tip, and leaves
// the new edge behind it (edge.gdshaderinc). A second thin one follows.
#include "res://src/stark.gdshaderinc"
#include "res://src/edge.gdshaderinc"
uniform vec4 rim : source_color = vec4(0.965, 0.925, 0.839, 1.0);
uniform vec4 ink : source_color = vec4(0.071, 0.125, 0.114, 1.0);
uniform vec4 light : source_color = vec4(1.0, 0.98, 0.918, 1.0);
uniform float wide = 13.0;       // of the rim, in pixels of the drawing
uniform float line = 4.0;        // of the line round the rim
uniform float room = 0.0;        // so much paper more, for the light that stands out from the edge at ++
uniform float white = 0.0;       // 1: only light and its ink
uniform float band = 0.0;        // how far the light has run: 0 not yet, 1 past the tip
uniform int before = 0;          // and what it was until then: 1 for +. Ahead of the light its edge is still that one
uniform vec4 steel : source_color = vec4(0.66, 0.70, 0.75, 1.0);
uniform float shade = 0.0;       // 1: a pale blade that lies in the shade until the light has run over it, or one would not see it run
uniform float broad = 46.0;      // how broad it is, in pixels of the drawing

varying vec4 tint;

void vertex() {
	tint = COLOR;
	VERTEX += sign(VERTEX) * (wide + line + room + 2.0);      // the corners go out as far as the rim is wide, also of a picture that is turned over
	UV += (UV * 2.0 - 1.0) * (wide + line + room + 2.0) * TEXTURE_PIXEL_SIZE;
}

// How far behind the front of the light a pixel of the drawing lies. The front stands slanted.
float passed(vec2 px, vec2 size) {
	return mix(-broad, size.x + broad * 2.4, band) - px.x - (px.y - 0.5 * size.y) * 0.55;
}

// How much of the weapon there is at a spot,
#define DRAWN(at) (texture(TEXTURE, at).a * inside(at))
float inside(vec2 uv) {
	vec2 in_it = step(vec2(0.0), uv) * step(uv, vec2(1.0));
	return in_it.x * in_it.y;
}

// and with it of the light that stands out from its edge at ++.
float solid(float a, vec2 uv, vec2 size) {
	if (plus < 2 || lays == 0 || band < 0.001 || a > 0.99) {
		return a;
	}
	vec4 c = vec4(0.0);
	vec4 out_of_it = vec4(0.0);
	light_of_edge(plus, uv * size, vec2(0.0), vec3(1.0), c, out_of_it, edge_mask, vec2(0.0));
	return max(a, out_of_it.a * step(0.0, passed(uv * size, size)));
}

void fragment() {
	vec2 size = 1.0 / TEXTURE_PIXEL_SIZE;
	vec2 px = UV * size;
	vec4 c = texture(TEXTURE, UV) * inside(UV);
	float own = solid(c.a, UV, size);
	float near = own;
	float far = own;
	for (int i = 0; i < 18; i++) {
		float q = TAU * float(i) / 18.0;
		vec2 way = vec2(cos(q), sin(q)) * TEXTURE_PIXEL_SIZE;
		vec2 b = UV + way * wide;
		vec2 d = UV + way * (wide + line);
		near = max(near, DRAWN(UV + way * wide * 0.5));
		near = max(near, solid(DRAWN(b), b, size));
		far = max(far, solid(DRAWN(d), d, size));
	}
	far = max(far, near);
	float off = passed(px, size);
	float soft = fwidth(off) * 0.7 + 0.001;
	float has = step(0.001, band);
	float been = has * smoothstep(-soft, soft, off);                     // the light has been here
	float lit = smoothstep(-soft, soft, off) * smoothstep(-soft, soft, broad - off);
	lit = max(lit, smoothstep(-soft, soft, off - broad * 1.45) * smoothstep(-soft, soft, broad * 1.75 - off));
	lit *= has * step(band, 0.999) * smoothstep(0.10, 0.16, dot(c.rgb, vec3(0.33)));
	float dull = shade * (1.0 - been) * smoothstep(0.55, 0.62, min(c.r, min(c.g, c.b)));
	vec4 drawn = vec4(c.rgb * mix(vec3(1.0), steel.rgb, dull) * tint.rgb, 1.0);
	vec4 new = drawn;
	vec4 halo = vec4(0.0);
	if (plus > 0 && lays > 0) {                                          // its light is not darkened by the night
		light_of_edge(plus, px, vec2(0.0), c.rgb, new, halo, edge_mask, UV);
		if (before > 0) {                                                // what she has paid for before does not go out meanwhile
			vec4 none = vec4(0.0);
			light_of_edge(before, px, vec2(0.0), c.rgb, drawn, none, edge_mask, UV);
		}
	}
	drawn.rgb = mix(drawn.rgb, new.rgb, been);
	drawn.rgb = mix(drawn.rgb, light.rgb, max(lit, white));              // nor is what is light itself
	vec3 tone = mix(ink.rgb, rim.rgb, near * (1.0 - white)) * tint.rgb;     // while it is only light its rim is ink: one sees its shape
	tone = mix(tone, halo.rgb, halo.a * been);
	tone = mix(tone, drawn.rgb, c.a);
	COLOR = vec4(fig_stark > 0.5 ? stark_of(tone) : tone, far * tint.a);
}

shader_type canvas_item;
// Draws a finished drawing so that its ink stays crisp at any size, and washes the fills with one colour when it is hit.
uniform vec4 flash : source_color = vec4(1.0, 0.96, 0.85, 0.0);
uniform vec3 ink : source_color = vec3(0.047, 0.063, 0.086);
varying vec4 tint;
#include "res://src/stark.gdshaderinc"

void vertex() {
	tint = COLOR;
}

void fragment() {
	// The drawings are bigger than they appear. Left alone, the graphics card picks a smaller, softer copy of them.
	// Four looks into a sharper copy, spread over the pixel, keep the edges both smooth and crisp.
	vec2 dx = dFdx(UV);
	vec2 dy = dFdy(UV);
	vec4 sum = vec4(0.0);
	vec4 darkest = vec4(1.0, 1.0, 1.0, 0.0);
	float least = 2.0;
	for (int i = 0; i < 4; i++) {
		vec2 o = i == 0 ? vec2(0.125, 0.375) : (i == 1 ? vec2(0.375, -0.125) : (i == 2 ? vec2(-0.125, -0.375) : vec2(-0.375, 0.125)));
		vec4 t = texture(TEXTURE, UV + dx * o.x + dy * o.y, -1.0);
		sum += vec4(t.rgb * t.a, t.a);
		float lum = dot(t.rgb, vec3(0.3, 0.59, 0.11));
		if (t.a > 0.5 && lum < least) {
			least = lum;
			darkest = t;
		}
	}
	vec4 c = vec4(sum.rgb / max(sum.a, 0.001), sum.a * 0.25);
	// In a small window a line would be thinner than a pixel and fade: there the darkest of the four counts for more.
	float shrink = length(dx / TEXTURE_PIXEL_SIZE);
	if (least < 0.16) {
		c.rgb = mix(c.rgb, darkest.rgb, clamp(shrink - 1.5, 0.0, 1.0) * 0.55);
	}
	c *= tint;
	if (flash.a > 0.0) {
		// How dark the drawing is here at its full size. A line is thinner than two pixels on screen, so looking a little to every
		// side keeps it whole. Outside of the figure everything counts as ink, which gives the outline.
		float lum = 1.0;
		for (int i = 0; i < 5; i++) {
			vec2 d = vec2(i == 1 ? 1.1 : (i == 2 ? -1.1 : 0.0), i == 3 ? 1.1 : (i == 4 ? -1.1 : 0.0));
			vec4 t = textureLod(TEXTURE, UV + d * TEXTURE_PIXEL_SIZE, 0.0);
			lum = min(lum, t.a < 0.5 ? 0.0 : dot(t.rgb, vec3(0.3, 0.59, 0.11)));
		}
		c.rgb = mix(c.rgb, mix(ink, flash.rgb, smoothstep(0.072, 0.115, lum)), flash.a);
	}
	if (fig_stark > 0.5) {
		// Dark parts become solid ink, everything else stays open, and a line is never broken: each of the four looks takes
		// the darkest of itself and its neighbours in the full size drawing.
		vec3 all = vec3(0.0);
		for (int i = 0; i < 4; i++) {
			vec2 o = i == 0 ? vec2(0.125, 0.375) : (i == 1 ? vec2(0.375, -0.125) : (i == 2 ? vec2(-0.125, -0.375) : vec2(-0.375, 0.125)));
			vec2 at = UV + dx * o.x + dy * o.y;
			vec3 here = textureLod(TEXTURE, at, 0.0).rgb;
			float lum = 1.0;
			for (int k = 0; k < 5; k++) {
				vec2 d = vec2(k == 1 ? 0.9 : (k == 2 ? -0.9 : 0.0), k == 3 ? 0.9 : (k == 4 ? -0.9 : 0.0));
				vec4 t = textureLod(TEXTURE, at + d * TEXTURE_PIXEL_SIZE, 0.0);
				lum = min(lum, t.a < 0.5 ? 1.0 : dot(t.rgb, vec3(0.3, 0.59, 0.11)));
			}
			all += is_red(here) ? (lum < 0.14 ? fig_line : fig_red) : mix(fig_line, fig_fill, smoothstep(0.30, 0.40, lum));
		}
		c = vec4(all * 0.25, sum.a * 0.25 * tint.a);
	}
	COLOR = c;
}

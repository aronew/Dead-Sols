// A drawing of a character. The shaders that use it: ink_sprite.gdshader, ink_edge.gdshader.
// Draws a finished drawing so that its ink stays crisp at any size, and washes the fills with one colour when it is hit.
uniform vec4 flash : source_color = vec4(1.0, 0.96, 0.85, 0.0);
uniform vec3 ink : source_color = vec3(0.047, 0.063, 0.086);
varying vec4 tint;
#include "res://src/stark.gdshaderinc"
#ifdef EDGE
#include "res://src/edge.gdshaderinc"
#endif

// Where a blade went in (Mob.wear): a cut, what has soaked in around it, and what runs down from it. All in pixels from the feet.
uniform int wounds = 0;
uniform vec4 wound_at[3];                   // where, and which way it goes
uniform vec4 wound_is[3];                   // half its length, half its width, a number of its own, how far it has run down
uniform vec3 wound_wet : source_color = vec3(0.64, 0.08, 0.12);
uniform vec3 wound_deep : source_color = vec3(0.30, 0.03, 0.07);
varying vec2 spot;

void vertex() {
	tint = COLOR;
	spot = VERTEX;
}

float rough(float x, float s) {             // -1 to 1, without jumps
	float i = floor(x);
	float f = x - i;
	f = f * f * (3.0 - 2.0 * f);
	return mix(fract(sin(i * 91.7 + s) * 437.5), fract(sin((i + 1.0) * 91.7 + s) * 437.5), f) * 2.0 - 1.0;
}

// How much of it is wet, and how much is the cut itself.
vec2 wound(vec2 p) {
	vec2 all = vec2(0.0);
	float px = max(length(vec2(dFdx(p.x), dFdy(p.x))), 0.01);
	for (int i = 0; i < wounds; i++) {
		vec2 along = wound_at[i].zw;
		vec2 d = p - wound_at[i].xy;
		vec4 is = wound_is[i];
		float x = dot(d, along);
		float y = dot(d, vec2(-along.y, along.x));
		float u = x / is.x;
		float w = sqrt(max(1.0 - u * u, 0.0));
		float wet = 0.0;
		if (abs(u) < 1.0) {
			float edge = abs(y) - is.y * w * (1.0 + 0.50 * rough(x * 0.17 + sign(y) * 7.0, is.z) + 0.30 * rough(x * 0.45, is.z + sign(y)));
			wet = clamp(0.5 - edge / px, 0.0, 1.0);
			all.y = max(all.y, clamp(0.5 - (abs(y + is.y * 0.15) - is.y * 0.24 * w) / px, 0.0, 1.0));
		}
		for (int k = 0; k < 3; k++) {
			vec2 r = d - along * is.x * ((float(k) - 1.0) * 0.52 + 0.22 * rough(float(k) * 3.7, is.z + 9.0));
			float far = is.y * (1.6 + 4.6 * fract(is.z * (float(k) + 1.37))) * is.w;
			float thick = is.y * (r.y > far - is.y * 0.3 ? 0.30 : 0.20);
			wet = max(wet, clamp(0.5 - (length(vec2(r.x, r.y - clamp(r.y, 0.0, far))) - thick) / px, 0.0, 1.0));
		}
		all.x = max(all.x, wet);
	}
	return all;
}

void fragment() {
	// The drawings are bigger than they appear. Left alone, the graphics card picks a smaller, softer copy of them.
	// Four looks into a sharper copy, spread over the pixel, keep the edges both smooth and crisp.
	vec2 dx = dFdx(UV);
	vec2 dy = dFdy(UV);
	vec4 sum = vec4(0.0);
#ifdef EDGE
	float shows = on_page(UV / TEXTURE_PIXEL_SIZE, spot);         // the drawing is laid on a larger piece of paper, so that there is room for the light around it
#else
	const float shows = 1.0;
#endif
	vec4 darkest = vec4(1.0, 1.0, 1.0, 0.0);
	float least = 2.0;
	for (int i = 0; i < 4; i++) {
		vec2 o = i == 0 ? vec2(0.125, 0.375) : (i == 1 ? vec2(0.375, -0.125) : (i == 2 ? vec2(-0.125, -0.375) : vec2(-0.375, 0.125)));
		vec4 t = texture(TEXTURE, UV + dx * o.x + dy * o.y, -1.0);
		t.a *= shows;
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
	vec2 cut = wounds > 0 ? wound(spot) : vec2(0.0);
	if (cut.x > 0.0) {                       // the ink of the drawing stays on top of it
		float line = smoothstep(0.070, 0.115, dot(c.rgb, vec3(0.3, 0.59, 0.11)));
		c.rgb = mix(c.rgb, mix(wound_wet, wound_deep, cut.y), cut.x * line);
	}
#ifdef EDGE
	vec4 halo = vec4(0.0);
	vec3 drawn = c.rgb;
	c *= tint;
	if (gone) {
		without((UV / TEXTURE_PIXEL_SIZE - page.xy) * fine + paper, c);
	} else {
		light_of_edge(plus, UV / TEXTURE_PIXEL_SIZE, spot, drawn, c, halo, edge_mask, UV);
	}
#else
	c *= tint;
#endif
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
		if (cut.x > 0.5) {
			all = 4.0 * (wound_wet.r > 0.3 ? fig_red : fig_line);
		}
		c = vec4(all * 0.25, sum.a * 0.25 * tint.a);
	}
#ifdef EDGE
	if (halo.a > 0.0 && fig_stark < 0.5) {   // behind her, and only where she is not
		halo.a *= tint.a;
		float all = c.a + halo.a * (1.0 - c.a);
		c = vec4((c.rgb * c.a + halo.rgb * halo.a * (1.0 - c.a)) / max(all, 0.001), all);
	}
#endif
	COLOR = c;
}

shader_type canvas_item;
// Turns a finished drawing into a picture of light: dark tones deep, light ones pale, the ink a thin bright line, lines of the picture across
// it, a net, and at the bottom it is torn off before it reaches the floor. What is really there is never drawn with this.
#include "res://src/stark.gdshaderinc"
uniform vec3 deep : source_color = vec3(0.627, 0.290, 0.329);
uniform vec3 mid : source_color = vec3(0.941, 0.478, 0.396);
uniform vec3 pale : source_color = vec3(1.0, 0.796, 0.690);
uniform vec3 line : source_color = vec3(1.0, 0.871, 0.784);
uniform float solid = 0.86;
uniform float upto = 10000.0;               // so far down it has been drawn by now, in pixels from the feet
uniform float hot = 0.0;                    // 1: it is only light any more
uniform float clock = 0.0;                  // in steps of eight ticks
uniform float own = 0.0;                    // a number of its own
varying vec4 v;
varying vec2 spot;

void vertex() {
	v = COLOR;
	spot = VERTEX;
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float lum(vec4 t) {                         // what is not there counts as bright
	return t.a < 0.5 ? 1.0 : dot(t.rgb, vec3(0.3, 0.59, 0.11));
}

void fragment() {
	vec2 dx = dFdx(UV);
	vec2 dy = dFdy(UV);
	vec2 px = TEXTURE_PIXEL_SIZE;
	vec3 all = vec3(0.0);
	float there = 0.0;
	for (int i = 0; i < 4; i++) {
		vec2 o = i == 0 ? vec2(0.125, 0.375) : (i == 1 ? vec2(0.375, -0.125) : (i == 2 ? vec2(-0.125, -0.375) : vec2(-0.375, 0.125)));
		vec2 at = UV + dx * o.x + dy * o.y;
		vec4 t = textureLod(TEXTURE, at, 0.0);
		if (t.a < 0.5) {
			continue;
		}
		there += 0.25;
		float l = lum(t);
		vec3 c = l < 0.20 ? deep : (l < 0.52 ? mid : pale);
		// ink, or the edge of the figure: there is something else on both sides of it, or nothing beside it
		vec4 a = textureLod(TEXTURE, at + vec2(px.x * 4.5, 0.0), 0.0), b = textureLod(TEXTURE, at - vec2(px.x * 4.5, 0.0), 0.0);
		vec4 e = textureLod(TEXTURE, at + vec2(0.0, px.y * 4.5), 0.0), f = textureLod(TEXTURE, at - vec2(0.0, px.y * 4.5), 0.0);
		bool thin = l < 0.12 && ((lum(a) > 0.14 && lum(b) > 0.14) || (lum(e) > 0.14 && lum(f) > 0.14));
		if (thin || min(min(a.a, b.a), min(e.a, f.a)) < 0.5) {
			c = line;
		}
		all += c * 0.25;
	}
	vec3 c = all / max(there, 0.001);
	float a = there * solid;
	c = mix(c, line, step(fract(spot.x / 12.24), 0.085) * 0.28);                      // the net, upright only
	a *= mod(spot.y + 5000.0, 5.0) < 1.4 ? 0.66 : 1.0;                               // the lines it is made of
	float col = floor(spot.x / 2.45);                                                 // torn off above the floor, column by column
	float r = hash(vec2(col, own + floor(clock * 0.5 + hash(vec2(col, 3.0)) * 8.0)));
	float s = hash(vec2(col, own + 7.0));
	float cut = 72.0 * (0.10 + 0.30 * pow(r, 1.5) + (s < 0.22 ? 0.17 * r : 0.0));
	float up = -spot.y;
	float strand = s < 0.24 && fract(spot.x / 2.45) < 0.45 && up > 4.0 ? 0.55 : 0.0;
	a *= up > cut ? mix(0.45, 1.0, clamp((up - cut) / 20.0, 0.0, 1.0)) : strand;
	c = up > cut ? c : line;
	float left = upto - spot.y;                                                       // it is being drawn, from the top down
	a *= step(0.0, left);
	c = mix(c, vec3(1.0, 0.96, 0.90), max(hot, 1.0 - smoothstep(0.0, 12.0, left)));
	COLOR = vec4(fig_stark > 0.5 ? stark_of(c) : c, a * v.a);
}

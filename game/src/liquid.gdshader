shader_type canvas_item;
render_mode unshaded;
// Blood and oil in the air (liquid.gd): an even dark line where the amount reaches a half, a light and a shade on what is thick enough.
#include "res://src/stark.gdshaderinc"
uniform sampler2D flow : filter_linear, repeat_disable;
uniform vec4 fit;                           // from the level to the picture
uniform int behind = 0;
uniform vec4 blood : source_color;
uniform vec4 blood_dark : source_color;
uniform vec4 blood_light : source_color;
uniform vec4 oil : source_color;
uniform vec4 oil_dark : source_color;
uniform vec4 oil_light : source_color;
uniform float rim = 1.7;                    // the line, in pixels of the sheet at full HD
varying vec2 at;
varying flat vec4 tint;

void vertex() {
	at = VERTEX * fit.xy + fit.zw;
	tint = COLOR;
}

float much(vec2 uv) {
	vec2 a = texture(flow, uv).rg;
	return behind == 0 ? a.r : a.g;
}

void fragment() {
	vec4 all = texture(flow, at);
	float f = behind == 0 ? all.r : all.g;
	if (f < 0.02) {
		discard;
	}
	vec2 px = vec2(abs(dFdx(at.x)), abs(dFdy(at.y)));                   // one pixel of the sheet
	float s = 1.25;
	vec2 g = vec2(much(at + vec2(px.x * s, 0.0)) - much(at - vec2(px.x * s, 0.0)),
			much(at + vec2(0.0, px.y * s)) - much(at - vec2(0.0, px.y * s))) / (2.0 * s);
	float steep = max(length(g), 0.0015);
	float d = (f - 0.5) / steep;                                        // how far inside, in pixels
	float line = rim * max(1.0, 1.0 / (px.y * 1080.0));
	float a = clamp(d + line + 0.5, 0.0, 1.0);
	bool black = all.b > 0.5 * f;
	vec3 body = black ? oil.rgb : blood.rgb;
	vec3 dark = black ? oil_dark.rgb : blood_dark.rgb;
	float up = dot(g / steep, vec2(0.42, 0.91));                        // 1: the edge above it to the left, where the light is
	if (steep < 0.16 * px.y * 1080.0) {
		if (up > 0.45 && f > 0.70 && f < 0.86) {
			body = black ? oil_light.rgb : blood_light.rgb;
		} else if (up < -0.25 && f < 0.72) {
			body = mix(body, dark, 0.62);
		}
	}
	vec3 c = mix(dark, body, clamp(d + 0.5, 0.0, 1.0)) * tint.rgb;
	if (fig_stark > 0.5) {
		c = black ? fig_ink : fig_red;
	}
	COLOR = vec4(c, a * tint.a);
}

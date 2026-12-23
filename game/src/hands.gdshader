shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// The hands of the station clock, inked like everything else.
#include "res://src/look.gdshaderinc"
uniform int row_ink = 0;                    // palette rows
uniform int row_red = 0;
uniform float minute = 0.0;                 // turns, clockwise from the top
uniform float hour = 0.0;
uniform float second = 0.0;

float hand(vec2 p, float turn, float from, float to, float w0, float w1) {
	float a = turn * TAU;
	vec2 d = vec2(sin(a), cos(a));
	float along = dot(p, d);
	float side = abs(dot(p, vec2(d.y, -d.x)));
	float w = mix(w0, w1, clamp((along - from) / (to - from), 0.0, 1.0));
	return max(side - w, max(from - along, along - to));       // below zero inside
}

void fragment() {
	if (elsewhere(SCREEN_UV)) {
		discard;
	}
	bool fresh = is_new(SCREEN_UV);
	vec2 p = vec2(UV.x - 0.5, 0.5 - UV.y) * 2.0;
	float d = min(hand(p, hour, -0.16, 0.52, 0.055, 0.040), hand(p, minute, -0.20, 0.80, 0.036, 0.022));
	d = min(d, length(p) - 0.085);
	float red = min(hand(p, second, -0.24, 0.84, 0.0085, 0.0065), length(p) - 0.045);
	float px = fwidth(p.x);
	float a = clamp(0.5 - d / px, 0.0, 1.0);
	float b = clamp(0.5 - red / px, 0.0, 1.0);
	int ink = row_ink * 4 + (stark > 0.0 ? 3 : 0);             // in the negative they are light, like every line
	ALBEDO = mix(tone(ink, fresh), tone(row_red * 4, fresh), b);
	ALPHA = max(a, b);
}

shader_type canvas_item;
// Repaints a scenery layer for another hour of the day. The brightness of the painted colour picks a colour from
// the hour's ramp; whatever made the pixel special (brass, rust, cloth) is kept as an offset on top.
// A hard-edged circle spreading from the great dial separates the old hour from the new one.
uniform sampler2D noon : filter_linear, repeat_disable;
uniform sampler2D was : filter_linear, repeat_disable;
uniform sampler2D now : filter_linear, repeat_disable;
uniform mat3 accent_was = mat3(1.0);
uniform mat3 accent_now = mat3(1.0);
uniform float cool_was = 1.0;
uniform float cool_now = 1.0;
uniform vec2 centre = vec2(0.0);
uniform float radius = 1e6;
varying vec2 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

void fragment() {
	vec4 c = COLOR;
	float l = clamp(dot(c.rgb, vec3(0.299, 0.587, 0.114)), 0.002, 0.998);
	vec3 accent = c.rgb - textureLod(noon, vec2(l, 0.5), 0.0).rgb;
	float warm = smoothstep(0.02, 0.09, min(accent.r, -accent.b));
	vec3 a = textureLod(was, vec2(l, 0.5), 0.0).rgb + mix(accent * cool_was, accent_was * accent, warm);
	vec3 b = textureLod(now, vec2(l, 0.5), 0.0).rgb + mix(accent * cool_now, accent_now * accent, warm);
	vec3 o = distance(at, centre) < radius ? b : a;
	float lamp = smoothstep(0.72, 0.80, l) * smoothstep(0.22, 0.32, c.r - c.b);     // lit things stay lit at night
	COLOR = vec4(clamp(mix(o, c.rgb, lamp), 0.0, 1.0), c.a);
}

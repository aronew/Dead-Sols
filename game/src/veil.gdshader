shader_type canvas_item;
// Full-screen effects, all hard-edged: a circle that opens and closes around the hero, and red teeth
// around the screen when the hero is hurt. The teeth are redrawn every few frames, like drawn animation.
uniform vec2 centre = vec2(0.5);
uniform float iris = 1.0;
uniform float shape = 1.7778;      // width of the window over its height
uniform float hurt = 0.0;
uniform float low = 0.0;

const vec3 INK = vec3(0.063, 0.086, 0.102);
const vec3 CREAM = vec3(0.965, 0.925, 0.839);
const vec3 RED = vec3(0.725, 0.263, 0.227);

float chance(float n) {
	return fract(sin(n * 91.7 + 4.1) * 43758.55);
}

void fragment() {
	float px = fwidth(UV.y);
	// teeth: how deep the frame reaches in from the edge at this angle
	vec2 q = (UV - 0.5) * vec2(shape, 1.0);
	float turn = (atan(q.y, q.x) / TAU + 0.5) * 60.0;
	float tooth = 1.0 - abs(fract(turn) - 0.5) * 2.0;
	float drawing = floor(hurt * 8.0) + floor(TIME * 7.0) * step(hurt, 0.001);
	float deep = (0.058 * floor(hurt * 8.0) / 8.0 + 0.026 * low) * (0.13 + tooth * (0.42 + 0.70 * chance(floor(turn) + drawing * 61.0)));
	float edge = min(min(UV.x, 1.0 - UV.x) * shape, min(UV.y, 1.0 - UV.y));
	float on = step(0.002, deep);
	vec4 col = vec4(INK, on * (1.0 - smoothstep(-px, px, edge - deep - 0.0045)));
	col.rgb = mix(col.rgb, RED, on * (1.0 - smoothstep(-px, px, edge - deep)));
	// the circle
	float r = iris * 1.35 * shape;
	float d = length((UV - centre) * vec2(shape, 1.0));
	float shut = smoothstep(-px, px, d - r);
	float rim = shut * (1.0 - smoothstep(-px, px, d - r - 0.005)) * step(0.004, iris);
	COLOR = mix(col, vec4(mix(INK, CREAM, rim), 1.0), shut);
}

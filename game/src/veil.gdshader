shader_type canvas_item;
// Full-screen frame: a hard-edged eclipse for transitions, a crimson rim when hurt, a faint ink frame always.
uniform vec2 centre = vec2(0.5);
uniform float iris = 1.0;
uniform float hurt = 0.0;
uniform float low = 0.0;

void fragment() {
	vec2 p = (UV - centre) * vec2(1.7778, 1.0);
	float r = iris * 2.4;
	float shut = 1.0 - smoothstep(r - 0.002, r + 0.002, length(p));
	vec2 q = (UV - 0.5) * 2.0;
	float rim = pow(clamp(length(q * vec2(0.86, 0.92)) - 0.42, 0.0, 1.0), 1.8);
	float red = clamp(rim * (hurt * 1.6 + low * 0.7), 0.0, 0.85);
	float frame = smoothstep(0.80, 1.55, length(q)) * 0.30;
	vec3 ink = vec3(0.059, 0.047, 0.106);
	vec3 col = mix(ink, vec3(1.0, 0.23, 0.31), clamp(red * 3.0, 0.0, 1.0));
	float a = max(red, frame);
	COLOR = vec4(mix(ink, col, shut), max(a, 1.0 - shut));
}

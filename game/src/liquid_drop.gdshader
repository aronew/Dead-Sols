shader_type canvas_item;
render_mode unshaded, blend_add;
// All single drops at once. COLOR holds the amounts (liquid.gd), its last number how long the tail is, in radii; 1 is a round drop.
varying vec2 p;
varying flat vec4 is;

void vertex() {
	is = COLOR;
	p = vec2(UV.x * (1.0 + is.a) - is.a, UV.y * 2.0 - 1.0);
}

void fragment() {
	float q = dot(p, p);
	if (p.x < 0.0 && is.a > 1.05) {
		float u = -p.x / is.a;
		float w = mix(1.0, 0.10, u) * (1.0 - 0.75 * u * (1.0 - u));
		q = p.y * p.y / (w * w);
	}
	float f = max(1.0 - q, 0.0);
	COLOR = vec4(is.rgb * f * f, 1.0);
}

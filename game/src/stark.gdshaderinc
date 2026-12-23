// For everything on the sheet of the characters. On a stark frame each colour becomes light, shade or ink, and red stays red.
// Every drawing decides that for itself at its own full size, so its edges stay clean.
global uniform float fig_stark;             // 1 on such a frame
global uniform vec3 fig_light;              // effects
global uniform vec3 fig_shade;
global uniform vec3 fig_ink;
global uniform vec3 fig_red;
global uniform vec3 fig_fill;               // drawings; their fill and their line change places in a negative
global uniform vec3 fig_line;

bool is_red(vec3 c) {
	return c.r > 0.42 && c.r > 1.75 * c.g;
}

vec3 stark_of(vec3 c) {
	float lum = dot(c, vec3(0.3, 0.59, 0.11));
	if (is_red(c)) {
		return fig_red;
	}
	return lum < 0.36 ? fig_ink : (lum < 0.84 && c.b > c.r ? fig_shade : fig_light);
}

// Shared by everything that belongs to the place: the palette of the hour, the air between you and far things,
// and the edge of a new hour spreading across the picture.
uniform sampler2D pal_was : filter_nearest, repeat_disable, source_color;
uniform sampler2D pal_now : filter_nearest, repeat_disable, source_color;
uniform vec3 sky_a_was : source_color;
uniform vec3 sky_b_was : source_color;
uniform vec3 sky_a_now : source_color;
uniform vec3 sky_b_now : source_color;
uniform vec2 view = vec2(23.1, 13.0);       // cells on screen
uniform vec2 centre = vec2(0.0);            // where the new hour started, in cells from the top left of the screen
uniform float radius = 1e6;                 // how far it has come

bool is_new(vec2 uv) {
	return distance(uv * view, centre) < radius;
}

vec3 sky(vec2 uv, bool fresh) {
	float t = smoothstep(0.05, 0.95, uv.y);
	return fresh ? mix(sky_a_now, sky_b_now, t) : mix(sky_a_was, sky_b_was, t);
}

vec3 tone(int id, bool fresh) {
	ivec2 at = ivec2(id & 3, id >> 2);
	return fresh ? texelFetch(pal_now, at, 0).rgb : texelFetch(pal_was, at, 0).rgb;
}

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float soft(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

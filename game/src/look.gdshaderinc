// Shared by everything that belongs to the place: the palette of the hour, the air between you and far things,
// the edge of a new hour spreading across the picture, and the single stark frames that a heavy blow is worth.
uniform sampler2D pal_was : filter_nearest, repeat_disable, source_color;
uniform sampler2D pal_now : filter_nearest, repeat_disable, source_color;
uniform vec3 sky_a_was : source_color;
uniform vec3 sky_b_was : source_color;
uniform vec3 sky_a_now : source_color;
uniform vec3 sky_b_now : source_color;
uniform vec2 view = vec2(23.1, 13.0);       // cells on screen
uniform vec2 centre = vec2(0.0);            // where the new hour started, in cells from the top left of the picture
uniform float radius = 1e6;                 // how far it has come
uniform float stark = 0.0;                  // 1: the picture is only light, shade and ink
uniform vec3 stark_light : source_color = vec3(1.0);
uniform vec3 stark_shade : source_color = vec3(0.5);
uniform vec3 stark_ink : source_color = vec3(0.0);
uniform vec3 stark_solid : source_color = vec3(0.0);        // what is almost black anyway: spotted in, like on a manga page
uniform vec3 stark_sky : source_color = vec3(1.0);
uniform float hush = 0.0;                   // 1: the place falls back into the dark, and only the characters stay lit
uniform vec2 part = vec2(-9.0, 9.0);        // a room is drawn from here to here, 0 left to 1 right in the picture. Its neighbour takes over there

bool elsewhere(vec2 uv) {
	return uv.x < part.x || uv.x > part.y;
}

vec3 quiet(vec3 c) {
	return mix(c, c * vec3(0.12, 0.17, 0.20), hush);
}

bool is_new(vec2 uv) {
	return distance(uv * view, centre) < radius;
}

vec3 sky(vec2 uv, bool fresh) {
	float t = smoothstep(0.05, 0.95, uv.y);
	vec3 c = fresh ? mix(sky_a_now, sky_b_now, t) : mix(sky_a_was, sky_b_was, t);
	return quiet(mix(c, stark_sky, stark));
}

vec3 tone(int id, bool fresh) {
	ivec2 at = ivec2(id & 3, id >> 2);
	vec3 c = fresh ? texelFetch(pal_now, at, 0).rgb : texelFetch(pal_was, at, 0).rgb;
	if (stark > 0.0) {
		float paper = fresh ? texelFetch(pal_now, ivec2(1, at.y), 0).a : texelFetch(pal_was, ivec2(1, at.y), 0).a;
		vec3 s = at.x == 3 ? stark_ink : (paper < 0.5 ? stark_solid : (at.x == 0 ? stark_light : stark_shade));
		c = mix(c, s, stark);
	}
	return quiet(c);
}

// 1, or 0 for a thing that is not there at this hour, such as clouds in a clear sky.
float there(int id, bool fresh) {
	ivec2 at = ivec2(0, id >> 2);
	return fresh ? texelFetch(pal_now, at, 0).a : texelFetch(pal_was, at, 0).a;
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

// How deep something that stands in front of the hero, but has to be drawn behind, counts as: just behind the hero's sheet,
// with the nearer parts still in front of the farther ones. z: towards the viewer, 0 where the hero runs.
float tucked(float z) {
	return -0.02 + 0.004 * clamp(z, 0.0, 4.0);
}

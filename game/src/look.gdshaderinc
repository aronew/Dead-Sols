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
uniform sampler2D stains : filter_linear, repeat_enable;     // what has been spilled (stains.gd). red: blood, green: oil
uniform vec3 blood : source_color = vec3(0.6, 0.08, 0.1);
uniform vec3 blood_dark : source_color = vec3(0.4, 0.04, 0.07);
uniform vec3 blood_light : source_color = vec3(0.8, 0.18, 0.18);
uniform vec3 oil : source_color = vec3(0.09, 0.09, 0.11);
uniform vec3 oil_dark : source_color = vec3(0.05, 0.06, 0.07);
uniform vec3 oil_light : source_color = vec3(0.4, 0.5, 0.52);
uniform vec3 stark_red : source_color = vec3(0.7, 0.15, 0.11);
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

// How much has been spilled at a point of the level (height upwards), on a wall that faces the viewer and on a floor.
vec2 on_wall(vec3 p) {
	return textureLod(stains, vec2(p.x / 96.0, mod(17.0 - p.y, 32.0) * 24.0 / 1944.0), 0.0).rg * smoothstep(-10.0, -6.0, p.z);
}

vec2 on_floor(vec3 p) {
	float strip = 792.0 + mod(floor(17.5 - p.y), 16.0) * 72.0;
	return textureLod(stains, vec2(p.x / 96.0, (strip + clamp((p.z + 4.5) * 12.0, 0.5, 71.5)) / 1944.0), 0.0).rg;
}

// The front of a floor: what has reached the edge above runs down it.
vec2 over_edge(vec3 p) {
	float row = 17.0 - p.y;
	float down = fract(row);
	vec2 d = on_floor(vec3(p.x, 17.0 - floor(row), p.z - 0.12));
	float much = max(d.x, d.y);
	if (much < 0.3) {
		return vec2(0.0);
	}
	float run = (much - 0.25) * (0.10 + 1.1 * pow(soft(vec2(p.x * 7.0, floor(row))), 2.5));
	return d / much * clamp(0.5 + (run - down) * 6.0, 0.0, 1.0);
}

// Lays it over a colour. d: how much of both. q: the point on the surface, in cells. px: how much of a cell one pixel is. dim: 1 in shadow
vec3 spill(vec3 c, vec2 d, vec2 q, float px, float dim) {
	float much = max(d.x, d.y);
	if (much < 0.02) {
		return c;
	}
	bool black = d.y > d.x;
	float rough = 0.62 * soft(q * 6.0) + 0.38 * soft(q * 17.0 + 3.0) - 0.5;
	float e = much + rough * 0.34 * smoothstep(1.0, 0.6, much);
	float w = clamp(px * 3.0, 0.01, 0.2);
	float on = smoothstep(0.5 - w, 0.5 + w, e);
	// where there is less, it is a spray of single drops
	for (int i = 0; i < 2; i++) {
		float s = i == 0 ? 4.3 : 10.5;
		vec2 g = q * s + float(i) * 7.3;
		vec2 id = floor(g);
		float h = hash(id + 3.0);
		if (h < much * 1.35 - 0.02) {
			vec2 o = fract(g) - 0.5 - (vec2(hash(id + 11.0), hash(id + 23.0)) - 0.5) * 0.45;
			float r = 0.07 + 0.22 * fract(h * 37.0) * fract(h * 91.0);
			on = max(on, 1.0 - smoothstep(r - px * s * 0.7, r + px * s * 0.7, length(o)));
		}
	}
	vec3 k = black ? mix(oil, oil_dark, dim) : mix(blood, blood_dark, dim);
	k = mix(k, black ? oil_dark : blood_dark, 0.85 * (1.0 - smoothstep(0.53, 0.53 + max(w, 0.05), e)));
	float shine = smoothstep(0.70, 0.74, soft(vec2(q.x * 1.5, q.y * 5.0) + 11.0)) * smoothstep(0.62, 0.70, e) * (1.0 - 0.8 * dim);
	k = mix(k, black ? oil_light : blood_light, shine * (black ? 0.5 : 0.75));
	k = quiet(mix(k, black ? stark_ink : stark_red, stark));
	return mix(c, k, on * 0.96);
}

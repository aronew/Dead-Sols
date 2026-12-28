// Shared by everything that belongs to the place: the colours of this moment of the day, the air between you and far things,
// and the single stark frames that a heavy blow is worth.
uniform sampler2D pal : filter_linear, repeat_disable, source_color;      // art/hours.py. Across: the stops of the day. Down: every row four times
global uniform vec4 day;                    // where across we are, under a clear sky and under clouds. How cloudy it is. How many lamps are on
global uniform vec4 day_air;                // how hard it rains, how wet the floors are, and where the moon stands
global uniform vec4 day_sun;                // where the sun stands, in cells from the middle of the picture, its size, how bright. Below 0: stars
global uniform vec3 day_sky_0;              // the sky, from the top of the picture to its foot
global uniform vec3 day_sky_1;
global uniform vec3 day_sky_2;
global uniform vec3 day_sky_3;
global uniform vec3 day_tint;               // the light the characters stand in
uniform vec2 view = vec2(23.1, 13.0);       // cells on screen
uniform float stark = 0.0;                  // 1: the picture is only light, shade and ink
uniform vec3 stark_light : source_color = vec3(1.0);
uniform vec3 stark_shade : source_color = vec3(0.5);
uniform vec3 stark_ink : source_color = vec3(0.0);
uniform vec3 stark_solid : source_color = vec3(0.0);        // what is almost black anyway: spotted in, like on a manga page
uniform vec3 stark_sky : source_color = vec3(1.0);
uniform float hush = 0.0;                   // 1: the place falls back into the dark, and only the characters stay lit
uniform sampler2D stains : filter_linear, repeat_enable, hint_default_black;     // what has been spilled (stains.gd). red: blood, green: oil
uniform vec3 blood : source_color = vec3(0.6, 0.08, 0.1);
uniform vec3 blood_dark : source_color = vec3(0.4, 0.04, 0.07);
uniform vec3 blood_light : source_color = vec3(0.8, 0.18, 0.18);
uniform vec3 oil : source_color = vec3(0.09, 0.09, 0.11);
uniform vec3 oil_dark : source_color = vec3(0.05, 0.06, 0.07);
uniform vec3 oil_light : source_color = vec3(0.4, 0.5, 0.52);
uniform vec3 stark_red : source_color = vec3(0.7, 0.15, 0.11);
uniform vec2 part = vec2(-9.0, 9.0);        // a room is drawn from here to here, 0 left to 1 right in the picture. Its neighbour takes over there

uniform vec2 rows = vec2(-9.0, 9.0);        // and from here to here, 0 above to 1 below

bool elsewhere(vec2 uv) {
	return uv.x < part.x || uv.x > part.y || uv.y < rows.x || uv.y > rows.y;
}

vec3 quiet(vec3 c) {
	return mix(c, c * vec3(0.12, 0.17, 0.20), hush);
}

// Pale gold close to the roofs, almost white high up
vec3 sun_colour() {
	return mix(vec3(1.0, 0.89, 0.65), vec3(1.0, 0.97, 0.88), smoothstep(-1.0, 5.0, day_sun.y));
}

// How much of its glow lies over a point of the picture. In front of it far towers fade a little
float flare(vec2 uv) {
	float d = distance((uv - 0.5) * vec2(view.x, -view.y), day_sun.xy) - day_sun.z;
	return max(day_sun.w, 0.0) * exp(-max(d, 0.0) / 3.0);
}

vec3 heaven(float y) {
	vec3 c = mix(day_sky_0, day_sky_1, smoothstep(0.0, 0.30, y));
	c = mix(c, day_sky_2, smoothstep(0.22, 0.56, y));
	return mix(c, day_sky_3, smoothstep(0.48, 0.95, y));
}

vec3 sky(vec2 uv) {
	return quiet(mix(heaven(uv.y), stark_sky, stark));
}

// A little air lies between the hero and what stands behind her, so whatever she can stand on comes forward.
// z: towards the viewer, 0 where she runs
uniform float air = 0.17;
vec3 airy(vec3 c, float z) {
	return mix(c, quiet(heaven(0.62)), air * smoothstep(-1.7, -5.2, z) * (1.0 - stark));
}

// A row of the palette as it is now
vec4 now(int id) {
	float y = (float(id) + 0.5) / float(textureSize(pal, 0).y);
	vec4 c = textureLod(pal, vec2(day.x, y), 0.0);
	if (day.z > 0.001) {
		c = mix(c, textureLod(pal, vec2(day.y, y), 0.0), day.z);
	}
	return c;
}

vec3 tone(int id) {
	vec3 c = now(id).rgb;
	if (stark > 0.0) {
		int col = id & 3;
		float paper = texelFetch(pal, ivec2(0, (id & ~3) + 1), 0).a;
		vec3 s = col == 3 ? stark_ink : (paper < 0.5 ? stark_solid : (col == 0 ? stark_light : stark_shade));
		c = mix(c, s, stark);
	}
	return quiet(c);
}

// A window that lights up at dusk looks like any other pane until its moment has come.
int lit(int id) {
	int row = id & ~3;
	float when = texelFetch(pal, ivec2(0, row + 2), 0).a;
	return when > 0.95 || day.w > when / 0.902 ? id : int(texelFetch(pal, ivec2(0, row + 3), 0).a * 255.0 + 0.5) * 4 + (id & 3);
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

// What stands in front of the hero but has to be drawn behind her (floors, platforms, the ends of the walls between two rooms) is squeezed
// into a thin layer just behind her sheet. All of it evenly, so in there everything keeps its order to a hair, also between the corners of a face.
// clip: the point as the projection gives it. eye: how far the camera is from the hero's sheet. lift: how far the thing was pushed forward.
// Returns the depth in the picture. Good for up to 4 cells in front of her.
float tucked(vec4 clip, mat4 projection, float eye, float lift) {
	vec4 sheet = projection * vec4(0.0, 0.0, -eye, 1.0);
	vec4 layer = projection * vec4(0.0, 0.0, -eye - 0.02 + lift, 1.0);
	return layer.z / layer.w + (clip.z / clip.w - sheet.z / sheet.w) * 0.00225;
}

uniform vec2 between = vec2(-1e6, 1e6);     // a room is built on into the walls at its ends, and drawn from here to here: x in the level

bool walled(vec3 p) {
	return p.z > -1.5 && (p.x < between.x || p.x > between.y);
}

uniform vec2 port_at = vec2(1e6, 0.0);      // where a teleporter stands on the floor of this place: x and height in the level

// The foot of a teleporter (art/blender/capsule.py) is a thing by itself and is drawn behind the hero, but the lines and the light on the floor
// before her lie over it by themselves. So they end where it stands.
bool covered(vec3 p) {
	float x = abs(p.x - port_at.x);
	return p.z > 0.0 && abs(p.y - port_at.y) < 0.05 && (length(vec2(x, p.z)) < 1.2 || (x < 1.55 && p.z < 0.3));
}

// How much has been spilled at a point of the level (height upwards), on a wall that faces the viewer and on a floor.
vec2 on_wall(vec3 p) {
	return textureLod(stains, vec2(p.x / 96.0, mod(17.0 - p.y, 32.0) * 24.0 / 1944.0), 0.0).rg * smoothstep(-10.0, -6.0, p.z);
}

vec2 on_floor(vec3 p) {
	float strip = 792.0 + mod(floor(17.49 - p.y), 16.0) * 72.0;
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
	k = mix(k, black ? oil_light : blood_light, shine * (black ? 0.5 : 0.75)) * day_tint;
	k = quiet(mix(k, black ? stark_ink : stark_red, stark));
	return mix(c, k, on * 0.96);
}

#ifdef COVER
// What hides a secret place (cover=1 in the kit; Place.uncover). It goes in strokes of a broad brush that begin at the mouth of that place, so
// she never runs into something that is still there, and comes back from its far end. All of it is cut where it is seen, on the sheet the hero
// runs in: faces, lines, shadows and the mirror in the water go at the same spot, and what stands behind it is whole at any moment.
uniform vec4 cover_at = vec4(0.0, 0.0, 1.0, 12.0);      // where it opens: x and height in the level. Which way: 1 to the right. How far it reaches from there
uniform float cover_gone = 0.0;                         // 0: all of it is there, 1: nothing

uniform vec4 cover_stir = vec4(0.0);                    // something went through its leaves: where (x and height in the level), how hard (below 0: to the left), ticks ago
uniform int cover_loose[8];       // the rows of the palette that are leaves: only they give way

// A point of a leaf, moved. Neighbours go together, so a leaf swings and keeps its shape. On twos, like everything that is drawn.
vec3 stirred(vec3 p, vec3 to_level, float entry) {
	if (cover_stir.z == 0.0) {
		return p;
	}
	int row = int(entry + 0.5) >> 2;
	bool soft_one = false;
	for (int i = 0; i < 8; i++) {
		soft_one = soft_one || cover_loose[i] == row;
	}
	if (!soft_one) {
		return p;
	}
	vec2 q = p.xy + to_level.xy;
	vec2 d = (q - cover_stir.xy) / vec2(2.0, 2.6);
	float t = floor(cover_stir.w * 0.5) * 2.0;
	float near = exp(-dot(d, d));
	float late = max(t - 4.0 * length(d), 0.0);         // it runs outwards from there
	vec2 by = vec2(sin(late * 0.62 + q.x * 1.9 + q.y * 1.3), 0.6 * sin(late * 0.55 + q.x * 2.7 - q.y * 1.1)) * exp(-late / 13.0) * abs(cover_stir.z);
	by.x += cover_stir.z * 1.3 * exp(-late / 5.0) * min(late * 0.5, 1.0);
	return p + vec3(by * near, 0.0);
}

bool swept(vec2 q) {
	vec2 way = vec2(cover_at.z * 0.968, 0.250);         // the strokes rise a little on their way in
	vec2 p = q - cover_at.xy;
	float along = abs(dot(p, way));
	float over = dot(p, vec2(-way.y * cover_at.z, way.x * cover_at.z)) + 0.10 * sin(along * 0.9 + p.y);      // no ruler drew them
	float n = floor(over / 0.62 + 0.5);
	float r = hash(vec2(n, 5.0)), s = hash(vec2(n, 9.0));
	float off = abs(over / 0.62 - n + (r - 0.5) * 0.24) * 1.6;       // 0 in the middle of a stroke
	float late = clamp(abs(n) * 0.045, 0.0, 0.34) + 0.16 * s;       // the one at the height of her head is the first
	float tip = 2.6 * off * off + 0.25 * soft(vec2(over * 9.0, n * 3.0));        // it runs out in a point, a little frayed
	return along < (cover_gone * 1.5 - late) * (cover_at.w + 3.0) - tip;
}

// 0: nothing is left of it at this spot of the picture. 1: it is there. 2: that is its edge, in ink.
int covers(vec2 uv, vec3 from, float high) {
	if (cover_gone <= 0.0) {
		return 1;
	}
	vec2 q = from.xy + (uv - 0.5) * vec2(view.x, -view.y);
	if (swept(q)) {
		return 0;
	}
	float e = view.y * max(2.2 / 1080.0, 1.0 / high);
	return swept(q + vec2(e, 0.0)) || swept(q - vec2(e, 0.0)) || swept(q + vec2(0.0, e)) || swept(q - vec2(0.0, e)) ? 2 : 1;
}
#endif

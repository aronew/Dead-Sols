// Shared by the drawings that stand in a place, in light (holo.gdshader) and in flat paint (paint.gdshader): how their points move, and how
// wide their lines are. art/ink/figures.py makes their shapes. All sizes are shares of the figure's height: x from its middle, y from its foot.
#include "res://src/look.gdshaderinc"
uniform float ids[7];               // its rows of the palette, times four: deep, mid, light, line, ring, halo, dark
uniform float fog = 0.0;
uniform float is_light = 1.0;       // 0: paint, whose lines do not shine
uniform int poses = 0;              // how many it has, and which one is shown now
uniform int pose = 0;
uniform float angle = 0.0;          // how far a solid has turned
uniform int bends = 0;
uniform vec4 bend_at[4];            // the point it bends at, and the way that lies beyond it
uniform vec4 bend_by[4];            // how far out it is bent as much as it gets, and how much that is now
uniform float clock = 0.0;
const int FILL = 0;                 // what a point belongs to: a flat tone, a line of the drawing, a ring, the glow, a face of a solid, one of its edges
const int LINE = 1;
const int RING = 2;
const int GLOW = 3;
const int FACE = 4;
const int EDGE = 5;
const int BEAM = 6;                 // the column of light it stands in
const vec3 RAY = vec3(-0.451, -0.702, -0.551);      // how the light falls on a solid
varying flat vec4 k;                // its colour, what it is (and eight times the number of its ring), fog, how strong it is. Of a face: how squarely it stands to the light.
varying vec2 fig;                   // where on the figure it is, once it has moved. In the glow: where in its picture
varying vec3 pen;                   // of lines, in pixels: how far from their middle or their edge, half of their width, how far they shine. Of the column: how far
                                    // to the side (-1 to 1), how far up (0 to 1), half as wide as it is. Of a solid's faces: how much one sees them from the side
varying flat float size;            // how many pixels high the figure is

vec4 look_of(float id) {
	return vec4(tone(int(id + 0.5)), now(int(id + 0.5) & ~3).a);
}

// A face glides from one tone to the next while it turns
vec4 facing(float v) {
	return mix(mix(look_of(ids[0]), look_of(ids[1]), smoothstep(-0.03, 0.23, v)), look_of(ids[2]), smoothstep(0.36, 0.60, v));
}

// The air between it and the hero, as on the walls round it. z: towards the viewer
vec3 aired(vec3 c, float z, vec2 uv) {
	c = mix(airy(c, z), sky(uv), k.z);
	if (z < -24.0 && day_sun.w > 0.0 && stark < 0.5) {
		c = mix(c, sun_colour(), 0.42 * flare(uv) * smoothstep(-24.0, -70.0, z));
	}
	return c;
}

void vertex() {
	int held = int(UV.y);
	int kind = held & 7;
	int mine = held >> 3;                           // the pose or the ring it belongs to
	float unit = length(MODEL_MATRIX[1].xyz);
	vec3 p = VERTEX;
	vec3 q = CUSTOM0.xyz;
	float side = CUSTOM0.w;
	k = vec4(float(lit(int((UV.x < -0.5 ? ids[int(-UV.x - 0.5)] : UV.x) + 0.5))), float(held), max(fog, fract(UV.y) / 0.99), 1.0);
	if (kind <= LINE) {
		for (int i = 0; i < bends; i++) {
			vec2 d = p.xy - bend_at[i].xy;
			float a = bend_by[i].y * smoothstep(0.0, 1.0, dot(d, bend_at[i].zw) / bend_by[i].x);
			mat2 m = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
			p.xy = bend_at[i].xy + m * d;
			q.xy = m * q.xy;
		}
	}
	if (angle != 0.0 && (kind == FACE || kind == EDGE || kind == FILL)) {
		mat2 m = mat2(vec2(cos(angle), -sin(angle)), vec2(sin(angle), cos(angle)));
		p.xz = m * p.xz;
		q.xz = m * q.xz;
	}
	if (kind == RING) {                             // they glide up and down, each in its own time
		p.y += 0.022 * sin(TAU * (clock / (17.0 + 4.0 * float(mine)) + 0.37 * float(mine)));
	}
	vec4 at = MODELVIEW_MATRIX * vec4(p, 1.0);
	vec4 s = PROJECTION_MATRIX * at;
	size = unit * abs(PROJECTION_MATRIX[1][1]) * 0.5 * VIEWPORT_SIZE.y / s.w;
	q.y *= kind <= RING ? sign(PROJECTION_MATRIX[1][1]) : 1.0;      // the picture can be painted upside down (into a texture)
	float real = VIEWPORT_SIZE.y / 1080.0;
	float shine = is_light * clamp(0.008 * size, 1.0, 6.0 * real);
	float thin = max(0.55, 0.62 * real);            // half as wide as the thinnest line
	float pull = 0.0;                               // a hair nearer, so that lines lie on what they belong to
	vec2 move = vec2(0.0);
	pen = vec3(0.0);
	if (kind == LINE) {                             // a narrow shape: made wider where it would be thinner than a pixel, and fainter instead
		float have = q.z * size;
		float want = max(have, thin);
		float edge = side > 0.5 ? 0.5 + shine : -0.5;
		move = q.xy * (want - have + edge);
		pen = vec3(edge, 0.0, shine);
		k.w = have < want ? pow(have / want, 0.7) : 1.0;
		pull = max(0.01, 0.002 * unit);
	} else if (kind == RING) {
		float have = abs(q.z) * size;
		float w = max(have, thin);
		float r = w + 0.5 + shine;
		move = q.xy * sign(q.z) * r;
		pen = vec3(sign(q.z) * r, w, shine);
		k.w = side * sqrt(min(1.0, have / thin));
	} else if (kind == EDGE) {
		vec4 o = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(q, 1.0));
		vec2 d = (o.xy / o.w - s.xy / s.w) * VIEWPORT_SIZE;
		float len = length(d);
		d = len > 1e-4 ? d / len : vec2(1.0, 0.0);
		float w = max(0.0016 * size, thin);
		float r = w + 0.5 + shine;
		float hand = sign(side);
		move = vec2(-d.y, d.x) * hand * r - d * w * 0.5;
		pen = vec3((abs(side) > 1.5 ? -hand : hand) * r, w, shine);
		k.w = mine == 1 ? 0.22 : 1.0;               // the ones that are seen through the faces
		pull = 0.012 * unit;
	} else if (kind == FACE || kind == FILL) {
		vec3 eye = (CAMERA_POSITION_WORLD - MODEL_MATRIX[3].xyz) / unit;
		if (kind == FACE) {
			k.w = -dot(q, RAY) * (dot(q, eye) < side ? -1.0 : 1.0);   // the side of it that is seen
		}
		pen.x = dot(q, q) > 0.0 ? 1.0 - abs(dot(q, normalize(eye - p))) : 0.0;
	}
	s.xy += move * 2.0 / VIEWPORT_SIZE * s.w;
	if (pull > 0.0) {
		vec4 n = PROJECTION_MATRIX * (at + vec4(0.0, 0.0, pull, 0.0));
		s.z = n.z / n.w * s.w;
	}
	if (poses > 0 && kind <= LINE && mine != pose) {
		s = vec4(2.0, 2.0, 2.0, 1.0);               // the other drawings of the flip-book
	}
	fig = kind == GLOW ? CUSTOM0.xy : p.xy;
	pen.y = kind == GLOW ? p.x : pen.y;
	if (kind == BEAM) {
		pen = CUSTOM0.xyz;
	}
	POSITION = s;
}

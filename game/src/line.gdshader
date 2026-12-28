shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Ink. Every edge of the place is a ribbon that is widened here, in pixels, so a line is equally thin near and far.
// An edge between a face you see and one you do not is an outline; an edge between two you see is a lighter pencil line.
#include "res://src/look.gdshaderinc"
uniform float px = 2.1;             // width of an outline, in pixels of a 1080p picture
varying flat vec2 k;
varying float across;
varying float wide;
varying float ink;
varying float deep;                 // how far before the hero it is, in cells; below 0 behind her
varying vec3 spot;                  // the point in the level

void vertex() {
	vec3 end = CUSTOM0.xyz;
#ifdef COVER
	VERTEX = stirred(VERTEX, MODEL_MATRIX[3].xyz, UV.x);
	end = stirred(end, MODEL_MATRIX[3].xyz, UV.x);
#endif
	vec3 a = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 b = (MODELVIEW_MATRIX * vec4(end, 1.0)).xyz;
	float w = CUSTOM1.w;
	float kind = CUSTOM2.w;
	if (kind < 1.5) {
		vec3 n1 = (MODELVIEW_MATRIX * vec4(CUSTOM1.xyz, 0.0)).xyz;
		vec3 n2 = (MODELVIEW_MATRIX * vec4(CUSTOM2.xyz, 0.0)).xyz;
		vec3 m = (a + b) * 0.5;
		float f1 = -dot(n1, m), f2 = -dot(n2, m);
		if (f1 <= 0.0 && f2 <= 0.0) {
			w = 0.0;                                    // the far side
		} else if (kind > 0.5) {
			w *= f1 * f2 < 0.0 ? 1.0 : 0.0;             // round things only have an outline
		} else if (f1 * f2 > 0.0) {
			w *= 0.68;
		}
	}
	deep = a.z + 16.0;
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// a touch nearer than the faces it belongs to
	float pull = 1.0 - 0.0075;
	vec4 p = PROJECTION_MATRIX * vec4(a * pull, 1.0);
	vec4 q = PROJECTION_MATRIX * vec4(b * pull, 1.0);
	vec2 scale = VIEWPORT_SIZE * 0.5;
	vec2 d = (q.xy / q.w - p.xy / p.w) * scale;
	float len = length(d);
	d = len > 1e-4 ? d / len : vec2(1.0, 0.0);
	k = vec2(UV.x, mod(UV.y, 2.0));
	float real = VIEWPORT_SIZE.y / 1080.0;
	float far = mix(1.0, 0.62, smoothstep(22.0, 90.0, -a.z));
	wide = px * w * far * real;
	ink = min(1.0, wide / 0.9);                         // thinner than a pixel becomes fainter instead
	wide = max(wide, 0.9) * 0.5;
	float r = w > 0.001 ? wide + 1.0 : 0.0;
	float side = sign(CUSTOM0.w);
	across = (abs(CUSTOM0.w) > 1.5 ? -side : side) * r;
	vec2 o = (vec2(-d.y, d.x) * side * r - d * min(r, wide)) / scale;
	POSITION = vec4(p.xy + o * p.w, p.zw);
	if (UV.y > 1.5) {
		POSITION.z = tucked(p, PROJECTION_MATRIX, CAMERA_POSITION_WORLD.z, MODEL_MATRIX[3].z) * POSITION.w;
	}
}

void fragment() {
	if (elsewhere(SCREEN_UV) || walled(spot) || covered(spot)) {
		discard;
	}
#ifdef COVER
	if (covers(SCREEN_UV, CAMERA_POSITION_WORLD, VIEWPORT_SIZE.y) == 0) {
		discard;
	}
#endif
	ALBEDO = mix(airy(tone(int(k.x + 0.5)), deep), sky(SCREEN_UV), k.y);
	ALPHA = clamp(wide + 0.5 - abs(across), 0.0, 1.0) * ink;
}

shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, ambient_light_disabled, fog_disabled;
// Flat film colour. The mesh carries the row of the palette, so a new hour is only a new palette.
#include "res://src/look.gdshaderinc"
uniform int fall = -1;       // the row of the palette that is falling water, and the one of its strokes
uniform int fall_stroke = -1;
uniform float clock = 0.0;
uniform float soiled = 0.0;  // 1: what is spilled stays on it
varying flat vec2 k;         // palette entry, fog
varying vec3 at;
varying vec3 spot;           // the same point in the level

void vertex() {
	k = vec2(UV.x, mod(UV.y, 2.0));
	at = VERTEX;
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
	if (UV.y > 1.5) {        // floors and platforms in front of the hero: they let feet and shadows be drawn over them
		vec4 p = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX.xy, tucked(VERTEX.z), 1.0);
		POSITION.z = p.z / p.w * POSITION.w;
	}
}

void fragment() {
	if (elsewhere(SCREEN_UV)) {
		discard;
	}
	bool fresh = is_new(SCREEN_UV);
	int id = int(k.x + 0.5);
	if (id >> 2 == fall) {   // long strokes run down it, drawn on twos like everything that moves
		float t = floor(clock * 12.0) / 12.0;
		float n = 0.62 * soft(vec2(at.x * 7.0, at.y * 0.42 + t * 1.5)) + 0.38 * soft(vec2(at.x * 15.0 + 5.0, at.y * 0.75 + t * 2.4));
		id = n > 0.57 ? fall_stroke * 4 + (id & 3) : id;
	}
	vec3 c = tone(id, fresh);
	// a trace of brushwork, so large walls are painted and not printed
	vec3 n = abs(normalize(cross(dFdx(at), dFdy(at))));
	vec2 p = n.z > 0.6 ? at.xy : (n.y > 0.6 ? at.xz : at.zy);
	float far = max(1.0, -at.z * 0.09);
	p /= far;
	c *= 1.0 + 0.045 * (soft(p * 0.9) - 0.5) + 0.030 * (soft(p * vec2(4.6, 0.5) + 7.0) - 0.5) + 0.018 * (soft(p * 9.0) - 0.5);
	if (soiled > 0.5) {
		vec2 dx = dFdx(spot.xy) + dFdy(spot.xy);
		float px = 0.5 * (abs(dx.x) + abs(dx.y));
		float dim = (id & 3) == 0 ? 0.0 : 1.0;
		if (n.z > 0.6 && spot.z > -10.0) {
			c = spill(c, spot.z < 0.25 ? on_wall(spot) : over_edge(spot), spot.xy, px, dim);
		} else if (n.y > 0.6 && CAMERA_POSITION_WORLD.y > spot.y) {
			c = spill(c, on_floor(spot), spot.xz, px * 2.0, dim);
		}
	}
	ALBEDO = mix(c, sky(SCREEN_UV, fresh), k.y);
}

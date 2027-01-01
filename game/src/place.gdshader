shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, ambient_light_disabled, fog_disabled;
// Flat film colour. The mesh carries the row of the palette, so the day can go by without touching it.
#include "res://src/look.gdshaderinc"
uniform int fall = -1;       // the row of the palette that is falling water, and the one of its strokes
uniform int fall_stroke = -1;
uniform float clock = 0.0;
uniform int moon = -1;       // the row of the palette the moon of this area is painted with
uniform vec2 moon_by = vec2(0.0);      // so far it is drawn from where it was built (scenery.gd: _one_sky)
uniform float soiled = 0.0;  // 1: what is spilled stays on it
varying flat vec2 k;         // palette entry, fog
varying vec3 at;
varying vec3 spot;           // the same point in the level
varying flat float clean;    // 1: nothing that is spilled stays on it (clean=1 in the kit)

#ifdef COVER
varying flat float bare;     // 1: only a shadow it throws
#endif

void vertex() {
	k = vec2(float(lit(int(UV.x + 0.5))), mod(UV.y, 2.0));
#ifdef COVER
	VERTEX = stirred(VERTEX, MODEL_MATRIX[3].xyz, UV.x);
#endif
	if (moon >= 0 && VERTEX.z < -60.0 && int(UV.x + 0.5) >> 2 == moon) {
		VERTEX.xy += moon_by;
	}
	at = VERTEX;
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
	float front = mod(UV.y, 4.0);
	clean = step(3.5, mod(UV.y, 8.0));
#ifdef COVER
	bare = step(7.5, UV.y);
#endif
	if (front > 1.5) {       // floors and platforms in front of the hero: they let feet and shadows be drawn over them
		POSITION.z = tucked(POSITION, PROJECTION_MATRIX, CAMERA_POSITION_WORLD.z, MODEL_MATRIX[3].z) * POSITION.w;
	}
}

void fragment() {
	if (elsewhere(SCREEN_UV) || walled(spot)) {
		discard;
	}
#ifdef COVER
	int there = covers(SCREEN_UV, CAMERA_POSITION_WORLD, VIEWPORT_SIZE.y);
	if (there == 0) {
		discard;
	}
#endif
	int id = int(k.x + 0.5);
	if (id >> 2 == fall) {   // long strokes run down it, drawn on twos like everything that moves
		float t = floor(clock * 12.0) / 12.0;
		float n = 0.62 * soft(vec2(at.x * 7.0, at.y * 0.42 + t * 1.5)) + 0.38 * soft(vec2(at.x * 15.0 + 5.0, at.y * 0.75 + t * 2.4));
		id = n > 0.57 ? fall_stroke * 4 + (id & 3) : id;
	}
	vec3 c = tone(id);
	// a trace of brushwork, so large walls are painted and not printed
	vec3 n = abs(normalize(cross(dFdx(at), dFdy(at))));
	vec2 p = n.z > 0.6 ? at.xy : (n.y > 0.6 ? at.xz : at.zy);
	float far = max(1.0, -at.z * 0.09);
	p /= far;
	c *= 1.0 + 0.045 * (soft(p * 0.9) - 0.5) + 0.030 * (soft(p * vec2(4.6, 0.5) + 7.0) - 0.5) + 0.018 * (soft(p * 9.0) - 0.5);
	if (soiled > 0.5 && clean < 0.5) {
		vec2 dx = dFdx(spot.xy) + dFdy(spot.xy);
		float px = 0.5 * (abs(dx.x) + abs(dx.y));
		float dim = (id & 3) == 0 ? 0.0 : 1.0;
		if (n.z > 0.6 && spot.z > -10.0) {
			c = spill(c, spot.z < 0.25 ? on_wall(spot) : over_edge(spot), spot.xy, px, dim);
		} else if (n.y > 0.6 && CAMERA_POSITION_WORLD.y > spot.y) {
			c = spill(c, on_floor(spot), spot.xz, px * 2.0, dim);
		}
	}
#ifdef COVER
	if (there == 2 && bare < 0.5) {
		c = tone(int(k.x + 0.5) | 3);
	}
#endif
	c = mix(airy(c, spot.z), sky(SCREEN_UV), k.y);
	if (spot.z < -24.0 && day_sun.w > 0.0 && stark < 0.5) {
		c = mix(c, sun_colour(), 0.42 * flare(SCREEN_UV) * smoothstep(-24.0, -70.0, spot.z));
	}
	ALBEDO = c;
}

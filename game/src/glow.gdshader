shader_type spatial;
render_mode unshaded, cull_back, blend_mix, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Light one can see through: what the sun lays on a wall by day, what the lamps lay there at night, and the shafts of it in the air.
// Its rows of the palette have an alpha, and most hours do without them.
#include "res://src/look.gdshaderinc"
uniform int moon = -1;       // the row of the palette of this area's moon, its spots are the row behind it, and how far it is drawn from where it was built
uniform vec2 moon_by = vec2(0.0);
varying flat float k;
varying vec3 spot;           // the point in the level

void vertex() {
	k = UV.x;
	if (moon >= 0 && VERTEX.z < -60.0 && int(k + 0.5) >> 2 == moon + 1) {
		VERTEX.xy += moon_by;
	}
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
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
	int id = int(k + 0.5);
	ALBEDO = tone(id);
	ALPHA = now(id & ~3).a * (1.0 - stark) * (1.0 - 0.6 * hush);
}

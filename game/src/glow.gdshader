shader_type spatial;
render_mode unshaded, cull_back, blend_mix, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Light one can see through: what the sun lays on a wall by day, what the lamps lay there at night, and the shafts of it in the air.
// Its rows of the palette have an alpha, and most hours do without them.
#include "res://src/look.gdshaderinc"
varying flat float k;
varying vec3 spot;           // the point in the level

void vertex() {
	k = UV.x;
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

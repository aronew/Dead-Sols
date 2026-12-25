shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_always, shadows_disabled, ambient_light_disabled, fog_disabled;
// Drawn before the faces of a solid in light: nothing one sees, only how near they are. So of all its faces only the nearest shows, and the
// town behind it, but not its own far side.
#include "res://src/holo.gdshaderinc"

void fragment() {
	if (elsewhere(SCREEN_UV) || stark > 0.5) {
		discard;
	}
	ALBEDO = vec3(0.0);
	ALPHA = 0.0;
}

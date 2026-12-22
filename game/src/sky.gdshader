shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
#include "res://src/look.gdshaderinc"

void vertex() {
	vec4 p = PROJECTION_MATRIX * vec4(0.0, 0.0, -900.0, 1.0);
	POSITION = vec4(VERTEX.xy * 2.0, p.z / p.w, 1.0);
}

void fragment() {
	ALBEDO = sky(SCREEN_UV, is_new(SCREEN_UV));
}

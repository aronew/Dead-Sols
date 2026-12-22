shader_type spatial;
render_mode unshaded, cull_disabled, blend_premul_alpha, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// The characters are drawn flat, on a sheet of their own. This puts the sheet into the place, at the depth the hero runs in.
uniform sampler2D stage : filter_nearest, repeat_disable, source_color;

void vertex() {
	vec4 p = PROJECTION_MATRIX * VIEW_MATRIX * vec4(CAMERA_POSITION_WORLD.xy, 0.0, 1.0);
	POSITION = vec4(VERTEX.xy * 2.0, p.z / p.w, 1.0);
}

void fragment() {
	vec4 c = texture(stage, SCREEN_UV);
	ALBEDO = c.rgb;
	ALPHA = c.a;
}

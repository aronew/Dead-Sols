shader_type spatial;
render_mode unshaded, cull_disabled, blend_premul_alpha, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// The characters are drawn flat, on a sheet of their own. This puts the sheet into the place, at the depth the hero runs in.
uniform sampler2D stage : filter_linear, repeat_disable;

void vertex() {
	vec4 p = PROJECTION_MATRIX * VIEW_MATRIX * vec4(CAMERA_POSITION_WORLD.xy, 0.0, 1.0);
	POSITION = vec4(VERTEX.xy * 2.0, p.z / p.w, 1.0);
}

void fragment() {
	vec2 size = vec2(textureSize(stage, 0));
	vec2 px = vec2(abs(dFdx(SCREEN_UV.x)), abs(dFdy(SCREEN_UV.y)));        // one pixel of the picture
	vec4 c;
	if (px.y * size.y < 1.01) {
		c = texelFetch(stage, ivec2(SCREEN_UV * size), 0);                  // pixel for pixel
	} else {
		// The sheet is finer than the picture: the average of the pixel's four quarters.
		vec2 q = px * 0.25;
		c = 0.25 * (textureLod(stage, SCREEN_UV - q, 0.0) + textureLod(stage, SCREEN_UV + q, 0.0)
				+ textureLod(stage, SCREEN_UV + vec2(q.x, -q.y), 0.0) + textureLod(stage, SCREEN_UV + vec2(-q.x, q.y), 0.0));
	}
	ALBEDO = c.rgb;
	ALPHA = c.a;
}

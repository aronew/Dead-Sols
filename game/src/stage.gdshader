shader_type spatial;
render_mode unshaded, cull_disabled, blend_premul_alpha, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// The characters are drawn flat, on a sheet of their own. This puts the sheet into the place, at the depth the hero runs in.
uniform sampler2D stage : filter_nearest, repeat_disable, source_color;
uniform float stark = 0.0;                  // 1: light and ink only; what is red stays red
uniform vec3 stark_light : source_color = vec3(1.0);
uniform vec3 stark_shade : source_color = vec3(0.5);
uniform vec3 stark_ink : source_color = vec3(0.0);
uniform vec3 stark_sky : source_color = vec3(1.0);

void vertex() {
	vec4 p = PROJECTION_MATRIX * VIEW_MATRIX * vec4(CAMERA_POSITION_WORLD.xy, 0.0, 1.0);
	POSITION = vec4(VERTEX.xy * 2.0, p.z / p.w, 1.0);
}

float tone_at(vec2 at) {
	vec4 t = texture(stage, at);
	return t.a < 0.4 ? 1.0 : dot(t.rgb / t.a, vec3(0.3, 0.6, 0.1));
}

void fragment() {
	vec4 c = texture(stage, SCREEN_UV);
	if (stark > 0.5 && c.a > 0.02) {
		vec3 q = c.rgb / c.a;
		vec2 d = 1.0 / vec2(textureSize(stage, 0));        // a thin line stays whole: look one pixel to every side
		float lum = dot(q, vec3(0.3, 0.6, 0.1));
		lum = min(lum, min(min(tone_at(SCREEN_UV + vec2(d.x, 0.0)), tone_at(SCREEN_UV - vec2(d.x, 0.0))), min(tone_at(SCREEN_UV + vec2(0.0, d.y)), tone_at(SCREEN_UV - vec2(0.0, d.y)))));
		bool red = q.r > 0.22 && q.r > 2.6 * q.g;
		c.rgb = (red ? vec3(0.50, 0.055, 0.04) : (lum > 0.16 ? stark_sky : stark_ink)) * c.a;
	}
	ALBEDO = c.rgb;
	ALPHA = c.a;
}

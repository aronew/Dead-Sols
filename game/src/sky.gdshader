shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// The sky: a slow gradient, the flat disc of the sun with a few rings of light round it, and at night some stars.
#include "res://src/look.gdshaderinc"

void vertex() {
	vec4 p = PROJECTION_MATRIX * vec4(0.0, 0.0, -900.0, 1.0);
	POSITION = vec4(VERTEX.xy * 2.0, p.z / p.w, 1.0);
}

void fragment() {
	vec3 c = heaven(SCREEN_UV.y);
	vec2 p = (SCREEN_UV - 0.5) * vec2(view.x, -view.y);              // cells from the middle of the picture, upwards
	float px = view.y / VIEWPORT_SIZE.y;
	if (day_sun.w > 0.001) {
		float d = distance(p, day_sun.xy), r = day_sun.z;
		vec3 disc = sun_colour();
		vec3 ring = smoothstep(r + vec3(0.8, 2.1, 4.3) + px, r + vec3(0.8, 2.1, 4.3) - px, vec3(d));
		c = mix(c, disc, (dot(ring, vec3(0.16, 0.12, 0.09)) + 0.26 * exp(-d / 6.0)) * day_sun.w);
		c = mix(c, disc, smoothstep(r + px, r - px, d) * day_sun.w);
	} else if (day_sun.w < -0.001) {
		vec2 g = p / 0.85;
		vec2 id = floor(g);
		float h = hash(id + 5.0);
		if (h < 0.34) {
			vec2 o = (fract(g) - 0.2 - 0.6 * vec2(hash(id + 11.0), hash(id + 29.0))) * 0.85;
			float r = px * (0.7 + 1.3 * fract(h * 53.0) * fract(h * 53.0));
			float on = smoothstep(r + px * 0.6, r - px * 0.6, length(o));
			c = mix(c, vec3(0.85, 0.92, 1.0), on * 0.75 * smoothstep(-1.5, 4.0, p.y) * -day_sun.w);
		}
	}
	ALBEDO = quiet(mix(c, stark_sky, stark));
}

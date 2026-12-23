shader_type spatial;
render_mode unshaded, cull_back, blend_mix, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// What hangs in the sky: clouds, the moon. Every hour has its own, and they come and go with it.
#include "res://src/look.gdshaderinc"
uniform int moon = -1;       // its rows of the palette: this one and the next
uniform int streak = -1;     // the thin clouds: they pass in front of the sun. It shines through the big ones
uniform vec4 moon_at;        // where it was built: x, height, how far away
varying flat vec2 k;         // palette entry, fog
varying vec3 at;

void vertex() {
	k = UV;
	at = VERTEX;
	vec4 p = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	int row = int(UV.x + 0.5) >> 2;
	if (row == moon || row == moon + 1) {
		p.xy = day_air.zw * (moon_at.z + 16.0) / 16.0 + VERTEX.xy - moon_at.xy;
	}
	POSITION = PROJECTION_MATRIX * p;
}

void fragment() {
	int id = int(k.x + 0.5);
	vec3 c = tone(id);
	c *= 1.0 + 0.030 * (soft(at.xy * 0.030) - 0.5) + 0.020 * (soft(at.xy * vec2(0.16, 0.05) + 7.0) - 0.5);
	if (day_sun.w > 0.001 && id >> 2 != streak) {
		float d = distance((SCREEN_UV - 0.5) * vec2(view.x, -view.y), day_sun.xy) - day_sun.z;
		float px = view.y / VIEWPORT_SIZE.y;
		vec2 ring = smoothstep(vec2(0.0, 0.8) + px, vec2(0.0, 0.8) - px, vec2(d)) * day_sun.w;
		c = mix(c, sun_colour(), 0.80 * ring.x + (1.0 - ring.x) * (0.30 * ring.y + 0.25 * flare(SCREEN_UV)));
	}
	ALBEDO = mix(c, stark_sky, stark);
	ALPHA = now(id & ~3).a;
}

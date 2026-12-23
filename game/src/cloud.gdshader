shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, ambient_light_disabled, fog_disabled;
// What hangs in the sky: clouds, the moon. Each hour shows only its own.
#include "res://src/look.gdshaderinc"
varying flat vec2 k;         // palette entry, fog
varying vec3 at;

void vertex() {
	k = UV;
	at = VERTEX;
	POSITION = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
}

void fragment() {
	bool fresh = is_new(SCREEN_UV);
	int id = int(k.x + 0.5);
	if (there(id, fresh) < 0.5) {
		discard;
	}
	vec3 c = tone(id, fresh);
	c *= 1.0 + 0.030 * (soft(at.xy * 0.030) - 0.5) + 0.020 * (soft(at.xy * vec2(0.16, 0.05) + 7.0) - 0.5);
	ALBEDO = mix(c, stark_sky, stark);
}

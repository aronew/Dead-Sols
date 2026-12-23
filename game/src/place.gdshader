shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, ambient_light_disabled, fog_disabled;
// Flat film colour. The mesh carries the row of the palette, so a new hour is only a new palette.
#include "res://src/look.gdshaderinc"
varying flat vec2 k;         // palette entry, fog
varying vec3 at;

void vertex() {
	k = vec2(UV.x, mod(UV.y, 2.0));
	at = VERTEX;
	POSITION = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
	if (UV.y > 1.5) {        // floors and platforms in front of the hero: they let feet and shadows be drawn over them
		vec4 p = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX.xy, tucked(VERTEX.z), 1.0);
		POSITION.z = p.z / p.w * POSITION.w;
	}
}

void fragment() {
	if (elsewhere(SCREEN_UV)) {
		discard;
	}
	bool fresh = is_new(SCREEN_UV);
	vec3 c = tone(int(k.x + 0.5), fresh);
	// a trace of brushwork, so large walls are painted and not printed
	vec3 n = abs(normalize(cross(dFdx(at), dFdy(at))));
	vec2 p = n.z > 0.6 ? at.xy : (n.y > 0.6 ? at.xz : at.zy);
	float far = max(1.0, -at.z * 0.09);
	p /= far;
	c *= 1.0 + 0.045 * (soft(p * 0.9) - 0.5) + 0.030 * (soft(p * vec2(4.6, 0.5) + 7.0) - 0.5) + 0.018 * (soft(p * 9.0) - 0.5);
	ALBEDO = mix(c, sky(SCREEN_UV, fresh), k.y);
}

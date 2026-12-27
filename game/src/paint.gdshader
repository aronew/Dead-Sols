shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
// A drawing in flat paint: signs, posters, people. Its lines are drawn over it by holo.gdshader.
#include "res://src/holo.gdshaderinc"

uniform float strength = 1.0;       // less while somebody comes or goes: then he is there in strokes that lie, as in water

void fragment() {
	if (elsewhere(SCREEN_UV)) {
		discard;
	}
	if (strength < 0.999 && hash(vec2(floor(fig.y * 34.0), 3.0)) * 0.98 + 0.01 > strength) {
		discard;
	}
	vec3 c = (int(k.y + 0.5) & 7) == FACE ? facing(k.w).rgb : tone(int(k.x + 0.5));
	ALBEDO = aired(c, (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).z, SCREEN_UV);
}

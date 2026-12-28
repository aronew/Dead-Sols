shader_type canvas_item;
// The white bird, in plain colours like everybody (flat.gdshader). Where it flies into a hole in a wall it leaves the light: what of it is in there
// already is dark, what is still outside is white, and the edge of the shadow runs over it as it goes through.
#include "res://src/stark.gdshaderinc"
uniform vec3 hole = vec3(0.0);              // where the dark begins, in pixels of the stage, and which way it goes on: 1 to the right, -1 to the left. 0: it is light everywhere
uniform float cell = 83.0;                  // how large one cell is there
varying float deep;

void vertex() {
	vec2 p = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy - hole.xy;
	deep = hole.z == 0.0 ? -1.0 : (p.x * hole.z + p.y * 0.30) / cell;      // the edge leans the way the light falls
}

void fragment() {
	if (fig_stark > 0.5) {
		COLOR.rgb = stark_of(COLOR.rgb);
	} else if (deep > 0.62) {
		COLOR.rgb *= vec3(0.22, 0.31, 0.32);
	} else if (deep > 0.0) {
		COLOR.rgb *= vec3(0.56, 0.66, 0.69);
	}
}

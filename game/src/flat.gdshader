shader_type canvas_item;
// Everything that is drawn in plain colours: effects, cloth, arrows, shadows on the floor.
#include "res://src/stark.gdshaderinc"

void fragment() {
	if (fig_stark > 0.5) {
		COLOR.rgb = stark_of(COLOR.rgb);
	}
}

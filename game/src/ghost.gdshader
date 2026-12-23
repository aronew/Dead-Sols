shader_type canvas_item;
// An afterimage: the shape of a drawing, filled with one colour.
#include "res://src/stark.gdshaderinc"
varying vec4 v;

void vertex() {
	v = COLOR;
}

void fragment() {
	COLOR = vec4(fig_stark > 0.5 ? stark_of(v.rgb) : v.rgb, texture(TEXTURE, UV).a * v.a);
}

shader_type canvas_item;
render_mode unshaded, blend_add;
// One drop or a stretch of a ribbon: strongest in its middle, a half where its edge will be seen, nothing further out.

void fragment() {
	float f = max(1.0 - dot(UV, UV), 0.0);
	COLOR = vec4(COLOR.rgb * f * f, 1.0);
}

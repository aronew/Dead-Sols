shader_type canvas_item;
// Flashes the fills and leaves the ink lines alone, so a hit still reads as a drawing.
uniform vec4 flash : source_color = vec4(1.0, 0.96, 0.85, 0.0);

void fragment() {
	vec4 c = COLOR;          // already the texture times the node's tint
	float lum = dot(c.rgb, vec3(0.3, 0.59, 0.11));
	c.rgb = mix(c.rgb, flash.rgb, flash.a * smoothstep(0.07, 0.16, lum));
	COLOR = c;
}

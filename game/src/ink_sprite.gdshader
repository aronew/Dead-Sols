shader_type canvas_item;
// Flashes the fills and leaves the ink alone, so a hit still reads as a drawing.
uniform vec4 flash : source_color = vec4(1.0, 0.96, 0.85, 0.0);
uniform vec3 ink : source_color = vec3(0.0706, 0.0588, 0.1255);

void fragment() {
	vec4 c = COLOR;          // already the texture times the node's tint
	if (flash.a > 0.0) {
		float lum = dot(c.rgb, vec3(0.3, 0.59, 0.11));
		float fill = smoothstep(0.07, 0.16, lum);
		// The line round the outside is too thin to be told from a fill by its darkness, so find it by the empty space next to it.
		vec2 d = TEXTURE_PIXEL_SIZE * 2.5;
		float a = min(texture(TEXTURE, UV + vec2(d.x, 0.0)).a, texture(TEXTURE, UV - vec2(d.x, 0.0)).a);
		a = min(a, min(texture(TEXTURE, UV + vec2(0.0, d.y)).a, texture(TEXTURE, UV - vec2(0.0, d.y)).a));
		float inside = smoothstep(0.25, 0.85, a);
		c.rgb = mix(c.rgb, mix(ink, flash.rgb, inside), flash.a * max(fill, 1.0 - inside));
	}
	COLOR = c;
}

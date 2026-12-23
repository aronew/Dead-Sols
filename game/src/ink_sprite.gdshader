shader_type canvas_item;
// Washes the fills with one colour and leaves the ink alone, so a hit still reads as a drawing.
uniform vec4 flash : source_color = vec4(1.0, 0.96, 0.85, 0.0);
uniform vec3 ink : source_color = vec3(0.047, 0.063, 0.086);

void fragment() {
	vec4 c = COLOR;          // already the texture times the node's tint
	if (flash.a > 0.0) {
		// How dark the drawing is here at its full size. A line is thinner than two pixels on screen, so looking a little to every
		// side keeps it whole. Outside of the figure everything counts as ink, which gives the outline.
		float lum = 1.0;
		for (int i = 0; i < 5; i++) {
			vec2 d = vec2(i == 1 ? 1.1 : (i == 2 ? -1.1 : 0.0), i == 3 ? 1.1 : (i == 4 ? -1.1 : 0.0));
			vec4 t = textureLod(TEXTURE, UV + d * TEXTURE_PIXEL_SIZE, 0.0);
			lum = min(lum, t.a < 0.5 ? 0.0 : dot(t.rgb, vec3(0.3, 0.59, 0.11)));
		}
		c.rgb = mix(c.rgb, mix(ink, flash.rgb, smoothstep(0.072, 0.115, lum)), flash.a);
	}
	COLOR = c;
}

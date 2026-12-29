shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Rain the way it is drawn on film: long thin pale strokes, nearly upright. One sheet of it hangs at a fixed depth, so walls and
// trains in front of it hide it, and under a roof it stays dry.
#include "res://src/look.gdshaderinc"
uniform float deep = 0.0;                   // how far behind the hero this sheet hangs, in cells
uniform float clock = 0.0;
uniform float amount = 1.0;
uniform float gap = 0.8;                    // cells between two strokes
uniform float stroke = 1.5;                 // length of a stroke
uniform float bold = 1.2;                   // width in pixels of a 1080p picture
uniform vec4 roofs[8];                      // from x, to x, height, 1 if it is there
uniform vec2 roofs_deep[8];                 // from, to
uniform vec2 roofs_part[8];                 // the strip of the picture that belongs to its room
uniform sampler2D open : filter_nearest, repeat_disable, hint_default_white;     // of a tall level: where the rain gets to, a pixel for every cell
uniform vec4 open_box = vec4(0.0);          // from x, from height, how wide, how high. Without it there is no such picture
uniform float lean = 0.085;                 // how far it slants: a train that rides meets it

void vertex() {
	vec4 p = PROJECTION_MATRIX * VIEW_MATRIX * vec4(CAMERA_POSITION_WORLD.xy, -deep, 1.0);
	POSITION = vec4(VERTEX.xy * 2.0, p.z / p.w, 1.0);
}

void fragment() {
	float far = (16.0 + deep) / 16.0;
	vec2 at = CAMERA_POSITION_WORLD.xy + (SCREEN_UV - 0.5) * vec2(view.x, -view.y) * far;
	float pixel = view.y * far / VIEWPORT_SIZE.y;
	float a = 0.0;
	for (int layer = 0; layer < 2; layer++) {
		float id = float(layer) * 31.0 + deep;
		float w = gap * (1.0 + 0.6 * float(layer));
		float u = (at.x - at.y * lean) / w + float(layer) * 0.37;
		float col = floor(u);
		float speed = 27.0 * (0.92 + 0.16 * hash(vec2(col, id)));
		float period = stroke * (6.0 + 3.0 * hash(vec2(col, id + 3.0)));
		float v = (at.y + clock * speed) / period + hash(vec2(col, id + 7.0));
		float drop = floor(v);
		float f = fract(v) * period / stroke;                 // 0 at the foot of the stroke, 1 at its top
		float x = 0.12 + 0.76 * hash(vec2(col + drop * 7.0, id + 11.0));
		float off = abs(fract(u) - x) * w / pixel;             // in pixels
		float half_w = 0.5 * bold * VIEWPORT_SIZE.y / 1080.0;
		float on = step(f, 1.0) * clamp(half_w + 0.5 - off, 0.0, 1.0) * min(1.0, smoothstep(0.0, 0.05, f) * smoothstep(1.0, 0.55, f) * 1.4);
		a = max(a, on * (0.65 + 0.35 * hash(vec2(drop, col + id))));
	}
	for (int i = 0; i < 8; i++) {
		if (roofs[i].w > 0.5 && SCREEN_UV.x > roofs_part[i].x && SCREEN_UV.x < roofs_part[i].y && at.y < roofs[i].z && deep > roofs_deep[i].x && deep < roofs_deep[i].y) {
			float x = at.x + (roofs[i].z - at.y) * lean;       // where this stroke came past the roof
			if (x > roofs[i].x && x < roofs[i].y) {
				a = 0.0;
			}
		}
	}
	if (open_box.z > 0.5 && deep < 4.0) {                     // among the houses it only rains where nothing keeps it off
		vec2 q = deep < 0.0 ? CAMERA_POSITION_WORLD.xy + (SCREEN_UV - 0.5) * vec2(view.x, -view.y) : at;
		a *= textureLod(open, clamp((vec2(q.x, -q.y) - vec2(open_box.x, -open_box.y)) / open_box.zw, 0.0, 1.0), 0.0).r;
	}
	ALBEDO = mix(sky(vec2(0.0, 0.3)), stark > 0.5 ? stark_ink : vec3(1.0), 0.55);
	ALPHA = a * amount;
}

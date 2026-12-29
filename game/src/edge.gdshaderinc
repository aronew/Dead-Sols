// The light of a weapon that has been worked on. For every drawing the game knows how the weapon lies in it (edge.gd), so a pixel of the
// drawing can be found again on a little map of the weapon: how far it is from the outline of the blade, from its cutting edge, from
// its back. A gun has no edge: there it is the lines on it that are lit, and the outline of the light that stands beside it: out of its
// muzzle, between its rails. A round guard has no light. Everything is flat and has a hard end. What is no weapon (edge_mask) is never
// touched: hands, sleeves, her face.
uniform sampler2D edge_map : filter_linear, repeat_disable;
uniform sampler2D edge_mask : filter_linear, repeat_disable;
uniform bool edge_alone = false;            // the picture shows nothing but the weapon: on her back, on a card
uniform int lays = 0;
uniform vec4 lay_m[2];                      // from pixels of the stage, seen from her feet, to pixels of the map
uniform vec2 lay_t[2];
uniform vec4 lay_r[2];                      // its part of the map
uniform vec3 lay_s[2];                      // where along it the light begins and ends, and what it is: 0 a blade, 1 a blade in its scabbard, 2 a gun, 3 an empty scabbard: dark, 4 a chain that runs around it, 5 a blade in plates that lie close together, 6 a gun broken open: that is the picture on top
uniform vec4 page;                          // the part of the page that is drawn,
uniform vec2 paper;                         // where that lies, seen from her feet, in pixels of the stage,
uniform float fine = 0.5;                   // and how large a pixel of the page is there
uniform vec4 page2 = vec4(0.0);             // the same of the picture that takes turns with others on top of it: all of it is weapon
uniform vec2 paper2;
uniform float fine2 = 0.5;
uniform float ground = 1e6;                 // the weapon is stuck in the floor
uniform int plus = 1;                       // 0 plain, 1 for +, 2 for ++,
uniform int beside = -1;                    // and the same of the second one, if that is a weapon of its own (a sword she puts away)
uniform int look = 0;                       // which of the three (Edge.WEARS),
uniform int look2 = 0;                      // and that of the second one
uniform vec3 e_core : source_color = vec3(1.0);
uniform vec3 e_vivid : source_color = vec3(1.0);
uniform vec3 e_deep : source_color = vec3(1.0);
uniform vec3 e_pale : source_color = vec3(1.0);
uniform vec3 e_core2 : source_color = vec3(1.0);
uniform vec3 e_vivid2 : source_color = vec3(1.0);
uniform vec3 e_deep2 : source_color = vec3(1.0);
uniform vec3 e_pale2 : source_color = vec3(1.0);
uniform float beat = 0.0;
uniform float coarse = 1.0;                 // how many times thicker the light is than on her, for a picture that is drawn smaller

uniform bool gone = false;                  // she holds nothing: the weapon is taken out of the drawing (Hero.slung)
uniform vec2 hilt = vec2(0.0);              // where its grip is on the map

const float RIM = 1.5 / 144.0;              // how wide the ink around a weapon is
const float FAR_ = 0.2;

bool within(vec2 p, vec4 r) {
	return all(greaterThanEqual(p, r.xy)) && all(lessThanEqual(p, r.xy + r.zw));
}

// Which of the two pictures this is. on: the pixel on its page.
bool is_over(vec2 on, vec2 spot_) {
	return page2.z > 0.0 && within(on, page2) && distance((on - page2.xy) * fine2 + paper2, spot_) < distance((on - page.xy) * fine + paper, spot_);
}

float on_page(vec2 on, vec2 spot_) {
	return is_over(on, spot_) || within(on, page) ? 1.0 : 0.0;
}

float wob(float x, float s) {
	float i = floor(x);
	float f = x - i;
	f = f * f * (3.0 - 2.0 * f);
	return mix(fract(sin(i * 91.7 + s) * 437.5), fract(sin((i + 1.0) * 91.7 + s) * 437.5), f) * 2.0 - 1.0;
}

// Her hand is empty. From the fist to the point of the blade nothing is left, and where the guard was the fist has its line.
void without(vec2 at, inout vec4 c) {
	vec2 q = (vec2(dot(lay_m[0].xy, at), dot(lay_m[0].zw, at)) + lay_t[0] - hilt) / 144.0;       // in cells from the grip: x to the point, y down
	bool guard = q.x < 0.14;
	if (q.x > 0.055 && q.y > (guard ? -0.13 : -0.16) && q.y < (guard ? 0.13 : 0.075)) {
		c.a = 0.0;
	} else if (q.x > 0.039 && q.x <= 0.055 && abs(q.y) < 0.075) {
		c.rgb = vec3(0.047, 0.063, 0.086);
	}
}

// worked: how far it has been worked on (plus). drawn: the drawing as it is, before the hour of the day falls on it.
void light_of_edge(int worked, vec2 on, vec2 spot_, vec3 drawn, inout vec4 c, inout vec4 halo, sampler2D mask, vec2 uv) {
	bool over = is_over(on, spot_);
	vec2 at = over ? (on - page2.xy) * fine2 + paper2 : (on - page.xy) * fine + paper;
	float unit = max(length(vec2(dFdx(at.x), dFdy(at.x))), 0.05) / 72.0;               // a pixel of the screen, in cells
	float best = 9.0;
	vec3 m = vec3(1.0);
	float far = 0.0;                                           // how far along it, in cells from where the light begins,
	float long = 1.0;                                          // and how long that part is
	float shut = 0.0;
	float gun = 0.0;
	bool empty = false;
	bool chain = false;
	bool plates = false;
	bool open = lays > 1 && lay_s[1].z == 6.0 && page2.z > 2.0;                        // and not only its empty place
	float high = 0.0;                                          // how far across it, in cells
	bool second = false;
	for (int i = 0; i < lays; i++) {
		vec2 q = vec2(dot(lay_m[i].xy, at), dot(lay_m[i].zw, at)) + lay_t[i];
		if (lay_s[i].z == 6.0 ? !(open && over) : open && over) {
			continue;
		}
		if (q.x < 0.5 || q.y < 0.5 || q.x > lay_r[i].z - 0.5 || q.y > lay_r[i].w - 0.5) {
			continue;
		}
		vec3 t = texture(edge_map, (lay_r[i].xy + q) / vec2(textureSize(edge_map, 0))).rgb;
		float sd = (t.r - 0.5) * 2.0 * FAR_;
		if (sd < best) {
			best = sd;
			gun = lay_s[i].z == 2.0 || lay_s[i].z == 6.0 ? 1.0 : 0.0;
			m = vec3(sd, t.g * FAR_, gun > 0.5 ? (t.b - 0.5) * 2.0 * FAR_ : t.b * FAR_);
			far = (q.x - lay_s[i].x) / 144.0;
			long = (lay_s[i].y - lay_s[i].x) / 144.0;
			shut = lay_s[i].z == 1.0 ? 1.0 : 0.0;
			empty = lay_s[i].z == 3.0;
			chain = lay_s[i].z == 4.0;
			plates = lay_s[i].z == 5.0;
			high = q.y / 144.0;
			second = i == 1 && beside >= 0;
		}
	}
	int step_ = second ? beside : worked;
	if (best > 0.17 || empty || step_ == 0) {
		return;
	}
	float mine = (over || edge_alone) ? 1.0 : smoothstep(0.25, 0.50, texture(mask, uv).r);
	float ONE = coarse / 83.0;                                 // a pixel at 1080p, in cells
	#define COV(x) clamp(0.5 - (x) / unit, 0.0, 1.0)
	float air = at.y > ground ? 0.0 : 1.0;
	float lum = dot(drawn, vec3(0.3, 0.59, 0.11));
	float full = float(step_) - 1.0;                            // 0 for +, 1 for ++
	float bright = smoothstep(0.42, 0.60, lum);
	float dark = 1.0 - smoothstep(0.16, 0.30, lum);
	float body = COV(m.x) * mine;
	float line = COV(abs(m.x - RIM * 0.4) - RIM * 1.1) * dark * mine;              // the ink around it
	float before = gun > 0.5 ? 1.0 : COV(m.y - m.z - 0.004);                       // the side its edge is on
	float t = far / max(long, 0.01);                                               // 0 where the blade begins, 1 at its tip
	float edge_ = max(COV(m.y - RIM - ONE * 0.5) * mine, line * before * step(0.88, t) * (1.0 - gun));      // the ink along its edge, and around its point
	float flame = open ? 1.0 : m.z + ONE * 0.45 * wob(beat * 1.7 + far * 2.0, 8.0);             // a gun: the light that stands beside it
	int way = second ? look2 : look;
	vec3 core = second ? e_core2 : e_core;
	vec3 vivid = second ? e_vivid2 : e_vivid;
	vec3 deep = second ? e_deep2 : e_deep;
	vec3 pale = second ? e_pale2 : e_pale;
	if (way == 0) {                                           // LONG: a longer edge, made of light
		c.rgb = mix(c.rgb, vivid, edge_ * step(0.0, t));
		if (full > 0.5 && gun > 0.5) {
			halo = vec4(mix(vivid, pale, COV(flame + ONE * 1.7)), COV(flame) * air);
		} else if (full > 0.5) {
			c.rgb = mix(c.rgb, core, body * bright * (1.0 - shut) * COV(m.y - 0.062));
			float rise = shut > 0.5 ? 0.50 + 0.20 * smoothstep(-0.02, 0.14, far) * exp(-max(far - 0.14, 0.0) * 7.0) : pow(max(sin(3.14159 * pow(clamp(t / (1.0 + 0.16 / long), 0.0, 1.0), 1.35)), 0.0), 0.75);     // like the crescent of a swing
			float w = RIM + ONE * (1.0 + (6.2 + 1.7 * wob(far * 4.6 - beat, 3.0)) * rise * clamp(long / 0.9, 0.62, 1.0));
			if (chain) {                                           // its teeth are longer, on both sides
				w = RIM + ONE * (3.4 + 5.6 * fract(far * 5.5 - beat * 2.0));
			}
			w *= 1.0 - smoothstep(0.90, 1.0 + 0.15 / long, t) * (shut > 0.5 ? 1.0 : 0.75);
			w *= mix(smoothstep(0.985, 1.05, t), 1.0, before);
			float is = step(0.0, t) * step(0.0005, w);
			halo = vec4(vivid, COV(m.y - w) * is * air);
			halo.rgb = mix(halo.rgb, pale, COV(m.y - RIM * 0.6 - w * 0.38));
		}
	} else if (way == 1) {                                    // NIGHT: the wave of a tempered blade
		float wave = 0.5 + 0.5 * wob(far * 13.0, 5.0) + 0.25 * wob(far * 29.0, 1.0);
		float into = full < 0.5 ? 1.1 + 2.0 * wave : (chain || coarse > 1.0 ? 0.9 + 3.0 * wave : 1.2 + 4.4 * wave);      // only a large blade has room for a high one
		if (gun > 0.5) {                                       // its lines run across it, and so do their waves. They lie on its bands, also in a small picture
			into = (full < 0.5 ? into : 2.5 + 0.9 * wob(high * 17.0, 5.0)) / coarse;
		}
		if (full < 0.5) {
			c.rgb = mix(c.rgb, vivid, COV(m.y - ONE * into) * body);
		} else {
			float lit = shut > 0.5 ? 1.0 - smoothstep(0.16, 0.18, far) : 1.0;
			c.rgb = mix(c.rgb, deep, body * (gun > 0.5 ? 1.0 - dark : bright));
			c.rgb = mix(c.rgb, vivid, max(COV(m.y - ONE * into) * body, line * step(0.0, t) * (1.0 - shut)));
			c.rgb = mix(c.rgb, mix(vivid, core, lit * (1.0 - gun)), max(COV(m.y - RIM - ONE * 0.2) * mine, edge_));
			float crest = max(wob(far * 6.5 - beat * 0.8, 11.0), 0.0) * smoothstep(0.0, 0.15, t) * (1.0 - smoothstep(0.80, 1.0, t)) * (1.0 - shut);
			halo = vec4(mix(vivid, core, lit * COV(m.x - RIM - ONE * 0.4)), COV(m.x - RIM - ONE * mix(1.9 + 3.0 * crest, 1.0, shut)) * before * step(t, 1.0) * air);
			if (gun > 0.5) {                                       // a thin pale line around it, and the light out of its muzzles
				halo = mix(vec4(core, COV(m.x - RIM - ONE * 1.1 / coarse) * air), vec4(mix(vivid, core, COV(flame + ONE * 1.7)), 1.0), COV(flame) * air);
			}
		}
	} else if (way == 2) {                                    // TAIL: only the tip, the rest is its thread (Lightline)
		// It begins as a thin wedge on the edge and has the whole width at the end, as if the blade had been dipped into it.
		float from_ = (full > 0.5 ? 0.42 : 0.20) * clamp(long, 0.5, 1.4) * (plates ? 0.45 : 1.0);
		float into = far - long + from_;                       // how far within the light, in cells
		float wedge = COV(m.y - into * (full > 0.5 ? 0.36 : 0.26) - ONE * 0.4 * wob(beat, 5.0));
		if (gun > 0.5) {
			float part = step(0.0, into + 0.08);
			c.rgb = mix(c.rgb, vivid, edge_ * step(0.0, t) * max(part, full));
			halo = vec4(mix(vivid, core, COV(flame + ONE * 1.5)), COV(flame) * full * air);
		} else {
			c.rgb = mix(c.rgb, vivid, wedge * mine * step(0.0, into) * max(body, edge_));
			c.rgb = mix(c.rgb, core, full * COV(m.y - (into - 0.10) * 0.24) * body * step(0.10, into) * COV(ONE * 1.6 - m.y) * (plates ? 0.0 : 1.0));
			halo = vec4(vivid, full * COV(m.x - RIM - ONE * min(into * 11.0, 2.2)) * step(0.0, into) * before * step(t, 1.0) * air);
		}
	}
	halo.a *= over || open ? 0.0 : 1.0;                                 // the drawing below has it already, and there it lies behind her
}

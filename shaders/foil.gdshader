// Holographic foil drawn over a card face (as a next pass, added on top): a rainbow sheen that shifts
// with the viewing angle and slowly with time, plus twinkling glints. full = whole card (Lendária,
// Brilhante); otherwise only the frame shines (Épica).
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back, fog_disabled;

uniform sampler2D face : source_color, filter_linear_mipmap;
uniform float strength = 0.5;
uniform bool full = false;

vec3 hsv(float h, float s, float v) {
	vec3 k = vec3(1.0, 2.0 / 3.0, 1.0 / 3.0);
	vec3 p = abs(fract(vec3(h) + k) * 6.0 - 3.0);
	return v * mix(vec3(1.0), clamp(p - 1.0, 0.0, 1.0), s);
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void fragment() {
	vec4 c = texture(face, UV);
	float facing = dot(NORMAL, VIEW);
	float h = fract(UV.x * 0.7 + UV.y * 0.45 + facing * 1.8 + TIME * 0.04);
	vec3 rainbow = hsv(h, 0.55, 1.0);
	// a bright diagonal band that sweeps across as the card tilts
	float band = smoothstep(0.18, 0.0, abs(fract(UV.x * 0.6 - UV.y * 0.9 + facing * 2.0 + TIME * 0.12) - 0.5));
	float edge = min(min(UV.x, 1.0 - UV.x), min(UV.y * 0.715, (1.0 - UV.y) * 0.715));
	float m = full ? 1.0 : 1.0 - smoothstep(0.035, 0.05, edge);
	// twinkles
	vec2 g = UV * vec2(36.0, 50.0);
	vec2 cell = floor(g);
	float r = hash(cell);
	float d = length(fract(g) - 0.5);
	float tw = step(0.965, r) * smoothstep(0.35, 0.0, d) * pow(0.5 + 0.5 * sin(TIME * (2.0 + r * 5.0) + r * 40.0), 8.0);
	float lum = dot(c.rgb, vec3(0.3, 0.59, 0.11));
	vec3 col = rainbow * (0.25 + 0.75 * lum) * (0.35 + band * 0.9) * m + vec3(tw) * m * 1.5;
	ALBEDO = col * strength * c.a;
}

// The holographic sheen for card pictures in menus (shop, collection): a rainbow band sweeping across.
shader_type canvas_item;

vec3 hsv(float h, float s, float v) {
	vec3 k = vec3(1.0, 2.0 / 3.0, 1.0 / 3.0);
	vec3 p = abs(fract(vec3(h) + k) * 6.0 - 3.0);
	return v * mix(vec3(1.0), clamp(p - 1.0, 0.0, 1.0), s);
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float h = fract(UV.x * 0.7 + UV.y * 0.4 + TIME * 0.15);
	float band = smoothstep(0.2, 0.0, abs(fract(UV.x * 0.6 - UV.y * 0.9 + TIME * 0.25) - 0.5));
	vec3 sheen = hsv(h, 0.5, 1.0) * (0.12 + band * 0.45);
	COLOR = vec4(c.rgb + sheen * c.a, c.a) * COLOR;
}

shader_type spatial;
// Plays a flipbook sheet (cols x rows frames) with additive blending.
// Greyscale sheets are tinted and keep their hottest parts white; coloured sheets play as they are.
render_mode blend_add, unshaded, cull_disabled, depth_draw_never, shadows_disabled;

uniform sampler2D sheet : source_color, filter_linear;
uniform int cols = 8;
uniform int rows = 6;
uniform float frame = 0.0;
uniform vec4 tint : source_color = vec4(1.0);
uniform bool colored = false;
uniform float intensity = 1.4;
uniform bool billboard = false;

void vertex() {
	if (billboard) {
		MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
		MODELVIEW_MATRIX = MODELVIEW_MATRIX * mat4(
			vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0),
			vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0),
			vec4(0.0, 0.0, length(MODEL_MATRIX[2].xyz), 0.0),
			vec4(0.0, 0.0, 0.0, 1.0));
	}
}

void fragment() {
	int f = clamp(int(frame), 0, cols * rows - 1);
	vec2 cell = vec2(float(f % cols), float(f / cols));
	vec2 uv = (cell + clamp(UV, vec2(0.002), vec2(0.998))) / vec2(float(cols), float(rows));
	vec3 c = texture(sheet, uv).rgb;
	vec3 col;
	if (colored) {
		col = c * intensity;
	} else {
		float l = c.r;
		col = tint.rgb * l * intensity + vec3(pow(l, 5.0)) * 0.9;
	}
	ALBEDO = col * tint.a;
}

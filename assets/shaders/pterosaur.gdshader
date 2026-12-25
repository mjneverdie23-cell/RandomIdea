// Distant pterosaurs: leathery colour plus a wing beat that alternates with gliding.
shader_type spatial;
render_mode cull_disabled;

uniform vec4 tint : source_color = vec4(0.24, 0.18, 0.15, 1.0);

void vertex() {
	float seed = MODEL_MATRIX[3].x * 0.13;
	float effort = smoothstep(-0.2, 0.7, sin(TIME * 0.45 + seed));
	float reach = abs(VERTEX.x);
	VERTEX.y += sin(TIME * 5.5 + seed - reach * 0.55) * reach * 0.26 * effort + reach * 0.07;
}

void fragment() {
	ALBEDO = tint.rgb;
	ROUGHNESS = 0.8;
	BACKLIGHT = vec3(0.30, 0.16, 0.08);
}

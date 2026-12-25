// Volcanic smoke column: scrolling noise shaped into a leaning, widening plume.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;

uniform sampler2D noise_map : filter_linear_mipmap, repeat_enable;
uniform vec4 dark : source_color = vec4(0.40, 0.36, 0.36, 1.0);
uniform vec4 light : source_color = vec4(0.88, 0.76, 0.68, 1.0);

void vertex() {
	// Face the camera around the vertical axis only.
	vec3 to_camera = CAMERA_POSITION_WORLD - (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float a = atan(to_camera.x, to_camera.z);
	float c = cos(a);
	float s = sin(a);
	VERTEX = vec3(c * VERTEX.x + s * VERTEX.z, VERTEX.y, -s * VERTEX.x + c * VERTEX.z);
}

void fragment() {
	float h = 1.0 - UV.y;
	float n1 = texture(noise_map, vec2(UV.x * 0.8, UV.y * 0.7 + TIME * 0.006)).g;
	float n2 = texture(noise_map, vec2(UV.x * 1.9 + 0.3, UV.y * 1.7 + TIME * 0.011)).r;
	float puff = (n1 - 0.5) * 1.6 + (n2 - 0.5) * 0.7;
	float centre = 0.27 + h * h * 0.36;
	float width = 0.05 + h * 0.20;
	float d = abs(UV.x - centre + puff * 0.10) / width;
	float body = smoothstep(1.0, 0.25, d + puff * 0.5);
	ALBEDO = mix(dark.rgb, light.rgb, clamp(0.45 + (centre - UV.x) / width * 0.35 + puff * 0.4 + h * 0.25, 0.0, 1.0));
	ALPHA = body * smoothstep(1.0, 0.45, h) * 0.85;
}

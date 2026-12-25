// Alpha-tested leaf cards that sway in the wind and glow when backlit.
shader_type spatial;
render_mode cull_disabled, depth_prepass_alpha, diffuse_lambert_wrap;

uniform sampler2D albedo_map : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 tint : source_color = vec4(1.0);
uniform float alpha_cut : hint_range(0.0, 1.0) = 0.38;
uniform float sway = 0.06;
uniform float sway_speed = 1.3;
uniform float translucency : hint_range(0.0, 1.0) = 0.35;

varying float variation;

void vertex() {
	vec3 origin = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float height = max(0.0, world.y - origin.y);
	float phase = origin.x * 0.7 + origin.z * 0.9;
	float gust = 0.6 + 0.4 * sin(TIME * 0.37 + origin.x * 0.05);
	vec2 bend = vec2(sin(TIME * sway_speed + phase + world.y * 0.6), cos(TIME * sway_speed * 0.83 + phase * 1.3 + world.x));
	VERTEX += (inverse(MODEL_MATRIX) * vec4(bend.x, 0.0, bend.y, 0.0)).xyz * sway * gust * min(height, 3.0);
	variation = fract(sin(dot(origin.xz, vec2(12.98, 78.23))) * 43758.5);
	// Leaning normals upwards lights a clump as one soft volume instead of flat cards.
	NORMAL = normalize(mix(NORMAL, vec3(0.0, 1.0, 0.0), 0.55));
}

void fragment() {
	vec4 sample = texture(albedo_map, UV);
	vec3 color = sample.rgb * tint.rgb * mix(0.72, 1.18, variation);
	ALBEDO = mix(color, color * vec3(1.12, 1.0, 0.72), variation * 0.5) * mix(0.45, 1.0, COLOR.r);
	ALPHA = sample.a;
	ALPHA_SCISSOR_THRESHOLD = alpha_cut;
	ROUGHNESS = 0.82;
	SPECULAR = 0.25;
	BACKLIGHT = color * translucency;
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
}

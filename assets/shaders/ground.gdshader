// Valley floor: trodden earth down the lanes, moss and litter towards the cliffs.
// `lane_mask` is baked from the walkable grid: R = distance from the nearest wall.
shader_type spatial;

uniform sampler2D dirt_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D dirt_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D dirt_orm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_map : filter_linear_mipmap, repeat_enable;
uniform sampler2D lane_mask : filter_linear, repeat_disable;
uniform vec4 map_rect = vec4(0.0, 0.0, 1.0, 1.0); // origin xz, size xz
uniform float scale = 0.30;

varying vec3 world_position;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = world_position.xz;
	vec2 uv = p * scale;
	// Rotated second sample hides the repeat across wide sites.
	vec2 uv2 = mat2(vec2(0.79, 0.61), vec2(-0.61, 0.79)) * p * scale * 0.37;
	float noise = texture(noise_map, p * 0.023).r * 0.55 + texture(noise_map, p * 0.09).g * 0.45;
	vec3 mask = texture(lane_mask, (p - map_rect.xy) / map_rect.zw).rgb;

	vec3 dirt = mix(texture(dirt_albedo, uv).rgb, texture(dirt_albedo, uv2).rgb, 0.4);
	vec3 moss = mix(texture(moss_albedo, uv * 1.15).rgb, texture(moss_albedo, uv2).rgb, 0.4);
	vec3 orm = texture(dirt_orm, uv).rgb;
	float path = smoothstep(0.16, 0.46, mask.r * 0.8 + (noise - 0.42) * 1.35 + (orm.r - 0.9) * 0.5);

	float wet = smoothstep(0.44, 0.34, texture(noise_map, p * 0.017 + 0.4).b) * path * smoothstep(0.35, 0.8, mask.r) * 0.75;
	vec3 color = mix(moss, dirt * mix(vec3(1.12, 1.05, 0.96), vec3(0.52), wet), path);
	ALBEDO = color * mix(0.55, 1.0, COLOR.r);
	NORMAL_MAP = mix(texture(moss_normal, uv * 1.15).rgb, texture(dirt_normal, uv).rgb, path);
	NORMAL_MAP_DEPTH = mix(0.9, 0.25, wet);
	ROUGHNESS = mix(0.96, mix(orm.g, 0.22, wet), path);
	AO = mix(1.0, orm.r, path) * COLOR.r;
	AO_LIGHT_AFFECT = 0.3;
}

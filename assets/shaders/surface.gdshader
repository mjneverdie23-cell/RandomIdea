// Standard look for every solid prop: tiling PBR maps, baked vertex occlusion and
// optional moss that settles on upward-facing surfaces.
shader_type spatial;

uniform sampler2D albedo_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_map : filter_linear_mipmap, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform vec2 uv_scale = vec2(1.0);
uniform float normal_strength : hint_range(0.0, 2.0) = 1.0;
uniform float roughness_scale : hint_range(0.0, 2.0) = 1.0;
uniform float moss_amount : hint_range(0.0, 1.0) = 0.0;

varying vec3 world_position;
varying float up;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	up = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
}

void fragment() {
	vec2 uv = UV * uv_scale;
	vec3 orm = texture(orm_map, uv).rgb;
	vec3 color = texture(albedo_map, uv).rgb * tint.rgb;
	float moss = 0.0;
	if (moss_amount > 0.0) {
		// Cavities collect moss first, so the texture's own relief shapes the edge.
		float patches = texture(noise_map, world_position.xz * 0.13 + world_position.y * 0.07).g;
		moss = smoothstep(0.95 - moss_amount * 0.45, 1.25 - moss_amount * 0.35, up + (1.0 - orm.r) * 0.5 + (patches - 0.5) * 1.5);
		color = mix(color, texture(moss_map, world_position.xz * 0.45).rgb * 0.9, moss);
	}
	ALBEDO = color * mix(0.72, 1.0, COLOR.r);
	AO = orm.r * COLOR.r;
	AO_LIGHT_AFFECT = 0.15;
	ROUGHNESS = clamp(orm.g * roughness_scale + moss * 0.1, 0.05, 1.0);
	METALLIC = orm.b;
	NORMAL_MAP = texture(normal_map, uv).rgb;
	NORMAL_MAP_DEPTH = normal_strength * (1.0 - moss * 0.6);
}

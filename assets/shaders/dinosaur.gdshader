// Dinosaur hide: tinted scales with a pale belly, stripes along the body and an
// accent colour for crests and feathers.
// Vertex colour: R = occlusion, G = belly, B = accent.
shader_type spatial;

uniform sampler2D albedo_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_map : filter_linear_mipmap, repeat_enable;
uniform vec4 back_color : source_color = vec4(0.3, 0.3, 0.2, 1.0);
uniform vec4 belly_color : source_color = vec4(0.8, 0.7, 0.5, 1.0);
uniform vec4 accent_color : source_color = vec4(0.7, 0.3, 0.1, 1.0);
uniform float stripes : hint_range(0.0, 1.0) = 0.5;

void fragment() {
	vec2 uv = UV * 1.6;
	vec3 scales = texture(albedo_map, uv).rgb;
	vec3 orm = texture(orm_map, uv).rgb;
	vec3 blotch = texture(noise_map, UV * 0.55).rgb;
	float belly = smoothstep(0.25, 0.75, COLOR.g + (blotch.r - 0.5) * 0.5);

	// Broken bands across the back that fade out towards the belly.
	float band = sin((UV.y + (blotch.g - 0.5) * 0.55) * 15.0) * 0.5 + 0.5;
	float stripe = smoothstep(0.52, 0.74, band * 0.8 + blotch.b * 0.35) * (1.0 - belly) * stripes;

	vec3 skin = mix(back_color.rgb, belly_color.rgb, belly);
	skin *= mix(0.80, 1.22, blotch.r);
	skin = mix(skin, back_color.rgb * 0.30, stripe);
	skin = mix(skin, accent_color.rgb * mix(0.7, 1.25, blotch.g), COLOR.b);

	ALBEDO = skin * mix(0.45, 1.35, scales.r) * mix(0.45, 1.0, COLOR.r);
	NORMAL_MAP = texture(normal_map, uv).rgb;
	NORMAL_MAP_DEPTH = mix(1.0, 0.35, COLOR.b);
	ROUGHNESS = clamp(orm.g * 0.92, 0.35, 1.0);
	SPECULAR = 0.42;
	AO = orm.r * COLOR.r;
	AO_LIGHT_AFFECT = 0.15;
	RIM = 0.18;
	RIM_TINT = 0.6;
}

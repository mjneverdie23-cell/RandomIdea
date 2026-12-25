// Triplanar canyon rock with sediment bands, moss on ledges and damp, dusty feet.
shader_type spatial;

uniform sampler2D rock_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_orm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D dirt_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_map : filter_linear_mipmap, repeat_enable;
uniform float scale = 0.19;
uniform vec4 band_warm : source_color = vec4(0.80, 0.68, 0.56, 1.0);
uniform vec4 band_cool : source_color = vec4(0.70, 0.69, 0.65, 1.0);
uniform float moss_amount : hint_range(0.0, 1.0) = 0.6;

varying vec3 world_position;
varying vec3 world_normal;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

vec3 unpack(vec3 n, float strength) {
	vec2 xy = (n.xy * 2.0 - 1.0) * strength;
	return vec3(xy, sqrt(max(0.0, 1.0 - dot(xy, xy))));
}

void fragment() {
	vec3 n = normalize(world_normal);
	vec3 w = pow(abs(n), vec3(5.0));
	w /= w.x + w.y + w.z;
	vec3 p = world_position * scale;
	vec2 uv_x = vec2(p.z, -p.y);
	vec2 uv_y = p.xz;
	vec2 uv_z = vec2(p.x, -p.y);

	vec3 color = texture(rock_albedo, uv_x).rgb * w.x + texture(rock_albedo, uv_y).rgb * w.y + texture(rock_albedo, uv_z).rgb * w.z;
	// A second, larger octave breaks up visible tiling on long walls.
	vec3 broad = texture(rock_albedo, uv_x * 0.23).rgb * w.x + texture(rock_albedo, uv_y * 0.23).rgb * w.y + texture(rock_albedo, uv_z * 0.23).rgb * w.z;
	color = mix(color, broad, 0.35);
	vec3 orm = texture(rock_orm, uv_x).rgb * w.x + texture(rock_orm, uv_y).rgb * w.y + texture(rock_orm, uv_z).rgb * w.z;

	vec3 blotch = texture(noise_map, vec2(world_position.x + world_position.z, world_position.y * 2.2) * 0.031).rgb;
	float band = sin((world_position.y + blotch.r * 3.2) * 1.35) * 0.5 + 0.5;
	color *= mix(band_cool.rgb, band_warm.rgb, smoothstep(0.2, 0.85, band * 0.7 + blotch.g * 0.4)) * mix(1.25, 1.7, blotch.b);
	// Rain streaks running down from the rim.
	float streak = texture(noise_map, vec2((world_position.x + world_position.z) * 0.16, world_position.y * 0.012)).g;
	color *= mix(1.0, 0.68, smoothstep(0.52, 0.75, streak) * (1.0 - w.y));

	float patches = texture(noise_map, world_position.xz * 0.06 + world_position.y * 0.05).g;
	float ledge = smoothstep(0.30, 0.72, n.y + (1.0 - orm.r) * 0.45 + (patches - 0.5) * 1.1);
	float moss = ledge * moss_amount;
	color = mix(color, texture(moss_albedo, world_position.xz * 0.35).rgb * 0.95, moss);
	float dust = (1.0 - smoothstep(0.0, 1.1, world_position.y + (orm.r - 0.8))) * 0.75;
	color = mix(color, texture(dirt_albedo, uv_x * 1.4 * w.x + uv_z * 1.4 * w.z).rgb, dust * (1.0 - moss));

	vec3 nx = unpack(texture(rock_normal, uv_x).rgb, 1.15);
	vec3 ny = unpack(texture(rock_normal, uv_y).rgb, 1.15);
	vec3 nz = unpack(texture(rock_normal, uv_z).rgb, 1.15);
	// Whiteout blending keeps detail on all three projections.
	vec3 wx = vec3(nx.z * sign(n.x), nx.y, nx.x) + vec3(n.x, n.y, n.z) * vec3(0.0, 1.0, 1.0);
	vec3 wy = vec3(ny.x, ny.z * sign(n.y), -ny.y) + vec3(n.x, 0.0, n.z);
	vec3 wz = vec3(nz.x, nz.y, nz.z * sign(n.z)) + vec3(n.x, n.y, 0.0);
	vec3 bumped = normalize(wx * w.x + wy * w.y + wz * w.z);
	NORMAL = normalize((VIEW_MATRIX * vec4(mix(bumped, n, moss * 0.5), 0.0)).xyz);

	ALBEDO = color * mix(0.6, 1.0, COLOR.r);
	AO = orm.r * COLOR.r;
	AO_LIGHT_AFFECT = 0.15;
	ROUGHNESS = clamp(orm.g + moss * 0.1, 0.4, 1.0);
}

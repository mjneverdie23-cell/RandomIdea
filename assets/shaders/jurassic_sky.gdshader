// Humid afternoon sky: warm haze low down, layered clouds, soft sun.
shader_type sky;

uniform sampler2D cloud_noise : filter_linear_mipmap, repeat_enable;
uniform vec3 zenith : source_color = vec3(0.16, 0.35, 0.58);
uniform vec3 mid_sky : source_color = vec3(0.44, 0.62, 0.74);
uniform vec3 horizon : source_color = vec3(0.90, 0.80, 0.64);
uniform vec3 ground : source_color = vec3(0.30, 0.32, 0.24);
uniform float cloud_cover : hint_range(0.0, 1.0) = 0.52;

void sky() {
	float y = EYEDIR.y;
	float sun = LIGHT0_ENABLED ? max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0) : 0.0;
	vec3 color = mix(horizon, mid_sky, smoothstep(0.0, 0.26, y));
	color = mix(color, zenith, smoothstep(0.18, 0.85, y));
	color += LIGHT0_COLOR * (pow(sun, 6.0) * 0.16 + pow(sun, 60.0) * 0.35);
	if (y > 0.015) {
		vec2 uv = EYEDIR.xz / (y + 0.16);
		float n = texture(cloud_noise, uv * 0.105).r * 0.62 + texture(cloud_noise, uv * 0.29 + 0.37).r * 0.27 + texture(cloud_noise, uv * 0.83 + 0.71).r * 0.11;
		float density = smoothstep(1.0 - cloud_cover, 1.18 - cloud_cover * 0.75, n);
		float lit = texture(cloud_noise, uv * 0.105 + LIGHT0_DIRECTION.xz * 0.02).r;
		vec3 cloud = mix(vec3(0.66, 0.66, 0.70), vec3(1.0, 0.95, 0.86), clamp(0.55 + (n - lit) * 3.5, 0.0, 1.0));
		cloud += LIGHT0_COLOR * pow(sun, 8.0) * 0.35;
		color = mix(color, cloud, density * smoothstep(0.015, 0.22, y) * 0.88);
	}
	if (!AT_CUBEMAP_PASS) {
		color += LIGHT0_COLOR * smoothstep(0.9994, 0.9998, sun) * 6.0;
	}
	COLOR = mix(ground, color, smoothstep(-0.08, 0.0, y));
}

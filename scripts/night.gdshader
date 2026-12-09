shader_type canvas_item;
// Full-screen "memory decay", one look per night (set from main.gd: night = 1..6).
// 1 warm, 2 darker edges, 3 ghost double image + slow drift (looping),
// 4 flicker, grain and tears (reshuffled), 5 warped, smeared, dark (broken), 6 pale fog (empty).
uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap;
uniform int night = 1;

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

void fragment() {
	vec2 uv = SCREEN_UV;
	float t = TIME;
	float n = float(night);
	// drift / warp
	if (night >= 3) {
		float a = night == 3 ? 0.0015 : (night == 4 ? 0.002 : (night == 5 ? 0.012 : 0.003));
		uv.x += sin(uv.y * 9.0 + t * 0.7) * a;
		uv.y += cos(uv.x * 7.0 + t * 0.5) * a * 0.6;
	}
	// night 4: a horizontal tear now and then
	if (night == 4) {
		float band = step(0.985, hash(vec2(floor(t * 3.0), floor(uv.y * 40.0))));
		uv.x += band * 0.02;
	}
	vec3 c = textureLod(screen, uv, 0.0).rgb;
	// ghost: a second, offset copy (memories overlapping)
	if (night == 3 || night == 5) {
		float off = night == 3 ? 0.006 : 0.02;
		vec3 g = textureLod(screen, uv + vec2(off * sin(t * 0.3), off * 0.5), night == 5 ? 2.0 : 0.0).rgb;
		c = mix(c, g, night == 3 ? 0.3 : 0.5);
	}
	// grain
	float grain = hash(uv * 900.0 + t) - 0.5;
	c += grain * (night >= 4 ? 0.07 : 0.025);
	// flicker
	if (night >= 4) {
		c *= 1.0 - 0.06 * step(0.92, hash(vec2(floor(t * 12.0), 1.0)));
	}
	// night 5: crushed, posterised shadows
	if (night == 5) {
		c = floor(c * 6.0) / 6.0;
	}
	// night 6: pale fog, everything far away
	if (night == 6) {
		float grey = dot(c, vec3(0.3, 0.59, 0.11));
		c = mix(vec3(grey), vec3(0.62, 0.6, 0.57), 0.45);
	}
	// vignette, stronger each night
	vec2 d = SCREEN_UV - 0.5;
	float v = smoothstep(0.75, 0.25 - n * 0.02, length(d * vec2(1.0, 0.8)));
	c *= mix(1.0, v, 0.25 + n * 0.05);
	COLOR = vec4(c, 1.0);
}

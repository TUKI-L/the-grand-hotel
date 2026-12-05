shader_type canvas_item;
// Drains colour from the room art as the nights go on (0 = full colour, 1 = night 6).
uniform float fade : hint_range(0.0, 1.0) = 0.0;

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float grey = dot(c.rgb, vec3(0.299, 0.587, 0.114));
	vec3 col = mix(c.rgb, vec3(grey), fade * 0.85);
	col *= 1.0 - fade * 0.35;
	COLOR = vec4(col, c.a) * COLOR;
}

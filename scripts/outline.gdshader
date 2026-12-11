shader_type canvas_item;
// Hover highlight for guests: a soft line just outside the sprite's silhouette.
uniform vec4 col : source_color = vec4(1.0, 0.9, 0.7, 0.9);
uniform float width = 5.0;   // in texture pixels

void fragment() {
	vec2 px = TEXTURE_PIXEL_SIZE * width;
	float a = texture(TEXTURE, UV).a;
	float m = 0.0;
	for (int i = 0; i < 12; i++) {
		float ang = float(i) * 0.5236;
		m = max(m, texture(TEXTURE, UV + vec2(cos(ang), sin(ang)) * px).a);
	}
	COLOR = vec4(col.rgb, col.a * m * (1.0 - a));
}

#version 300 es
// Lantai studio: hanya menggelapkan latar di tempat bayangan jatuh
precision highp float;
precision highp sampler2DShadow;
in vec3 vPos;
in vec4 vBayang;
uniform sampler2DShadow uPeta;
uniform sampler2D uTinggi;
uniform vec4 uKotakTinggi;
uniform vec4 uLantai;
uniform vec4 uMode;
out vec4 oWarna;
void main() {
    vec3 p = vBayang.xyz / vBayang.w * 0.5 + 0.5;
    float t = 1.0 / float(textureSize(uPeta, 0).x);
    float j = 0.0;
    if (p.x > 0.0 && p.x < 1.0 && p.y > 0.0 && p.y < 1.0) {
        for (int y = -2; y <= 2; y++)
            for (int x = -2; x <= 2; x++)
                j += 1.0 - texture(uPeta, vec3(p.xy + vec2(float(x), float(y)) * t * 2.2, p.z - 0.0015));
        j /= 25.0;
    }
    vec2 uv = (vPos.xy - uKotakTinggi.xy) * vec2(-1.0, 1.0) / (2.0 * uKotakTinggi.z) + 0.5;
    float k = 0.0, b = 0.0;
    for (int i = 0; i < 20; i++) {
        float a = float(i) * 2.39996, r = sqrt((float(i) + 0.5) / 20.0) * 0.075;
        float h = texture(uTinggi, uv + vec2(cos(a), sin(a)) * r).r * uKotakTinggi.w;
        float w = 1.0 - float(i) / 30.0;
        k += w * (1.0 - smoothstep(0.0, 40.0, h));
        b += w;
    }
    k /= b;
    float pudar = 1.0 - smoothstep(0.45, 1.0, length(vPos.xy - uLantai.xy) / uLantai.z);
    float g = 1.0 - (1.0 - 0.24 * j) * (1.0 - 0.50 * k);
    oWarna = vec4(vec3(0.05, 0.06, 0.09), g * pudar * mix(1.0, 1.35, uMode.z));
}

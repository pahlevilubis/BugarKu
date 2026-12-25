#version 300 es
precision highp float;
precision highp sampler2DShadow;
in vec3 vPos;
in vec3 vNor;
in vec4 vWarna;
in vec4 vBayang;
uniform sampler2DShadow uPeta;
uniform sampler2D uTinggi;          // ketinggian badan dilihat dari atas (bayangan lembut)
uniform vec4 uKotakTinggi;          // pusat x,y + setengah lebar + tinggi maks
uniform vec3 uMata;
uniform vec3 uArahKunci;
uniform vec3 uArahIsi;
uniform vec4 uMode;                 // z: gelap
uniform float uTembus;              // keburaman benda (dinding)
out vec4 oWarna;
float bayangan(vec4 s) {
    vec3 p = s.xyz / s.w * 0.5 + 0.5;
    if (p.x < 0.0 || p.x > 1.0 || p.y < 0.0 || p.y > 1.0 || p.z > 1.0) return 1.0;
    float t = 1.0 / float(textureSize(uPeta, 0).x);
    float j = 0.0;
    for (int y = -1; y <= 1; y++)
        for (int x = -1; x <= 1; x++)
            j += texture(uPeta, vec3(p.xy + vec2(float(x), float(y)) * t * 2.0, p.z - 0.002));
    return j / 9.0;
}
float sentuh(vec3 pos) {
    if (vNor.z < 0.5 || pos.z > 4.0) return 1.0;
    vec2 uv = (pos.xy - uKotakTinggi.xy) * vec2(-1.0, 1.0) / (2.0 * uKotakTinggi.z) + 0.5;
    float j = 0.0, b = 0.0;
    for (int i = 0; i < 16; i++) {
        float a = float(i) * 2.39996, r = sqrt((float(i) + 0.5) / 16.0) * 0.055;
        float h = texture(uTinggi, uv + vec2(cos(a), sin(a)) * r).r * uKotakTinggi.w;
        float w = 1.0 - float(i) / 24.0;
        j += w * (1.0 - smoothstep(0.0, 32.0, h));
        b += w;
    }
    return 1.0 - 0.62 * j / b;
}
void main() {
    vec3 N = normalize(vNor);
    vec3 warna = pow(vWarna.rgb, vec3(2.2));
    float nk = max(dot(N, uArahKunci), 0.0);
    float bay = bayangan(vBayang);
    float isi = clamp(dot(N, uArahIsi) * 0.5 + 0.5, 0.0, 1.0);
    float langit = N.z * 0.5 + 0.5;
    vec3 sekitar = mix(vec3(0.30, 0.27, 0.26), vec3(0.50, 0.53, 0.58), langit);
    vec3 c = warna * (sekitar + vec3(1.0, 0.97, 0.92) * 1.9 * nk * bay + vec3(0.62, 0.72, 0.85) * 0.40 * isi * isi);
    c *= sentuh(vPos);
    c *= mix(0.64, 0.52, uMode.z);
    c = (c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14);
    oWarna = vec4(pow(clamp(c, 0.0, 1.0), vec3(1.0 / 2.2)), vWarna.a * uTembus);
}

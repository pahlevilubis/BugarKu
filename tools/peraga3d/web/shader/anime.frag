#version 300 es
// Pewarnaan gaya gambar anime: dua tingkat terang, pinggir bercahaya, kilau rambut, garis tepi
precision highp float;
precision highp sampler2DShadow;
in vec3 vPos;
in vec3 vNor;
in vec2 vUV;
in vec4 vBayang;
uniform sampler2D uWarna;
uniform sampler2D uOtot;
uniform sampler2DShadow uPeta;
uniform vec3 uMata;
uniform vec3 uArahKunci;
uniform vec3 uArahTepi;
uniform vec4 uMode;                 // x: mode otot 0..1, y: kuat sorot, z: gelap 0..1, w: 1 = garis tepi
uniform vec4 uJenis;                // x: kuat bayangan jatuh (negatif = muka, lebih terang), y: rambut, z: tanpa cahaya (mata), w: 1 = pakai peta otot
uniform float uAlfa;                // kain dengan tepi terpotong: 1 = halus (MSAA), 2 = potongan tegas
out vec4 oWarna;

float bayangan(vec4 s) {
    vec3 p = s.xyz / s.w * 0.5 + 0.5;
    if (p.x < 0.0 || p.x > 1.0 || p.y < 0.0 || p.y > 1.0 || p.z > 1.0) return 1.0;
    float t = 1.0 / float(textureSize(uPeta, 0).x);
    float j = 0.0;
    for (int y = -1; y <= 1; y++)
        for (int x = -1; x <= 1; x++)
            j += texture(uPeta, vec3(p.xy + vec2(float(x), float(y)) * t * 1.3, p.z - 0.0045));
    return j / 9.0;
}

void main() {
    vec4 tex = texture(uWarna, vUV);
    float buram = uJenis.z > 0.5 ? tex.a : 1.0;
    if (uAlfa > 1.5) {
        if (tex.a < 0.5) discard;
    } else if (uAlfa > 0.5) {
        buram = clamp((tex.a - 0.5) / max(fwidth(tex.a), 0.0001) + 0.5, 0.0, 1.0);
        if (buram < 0.02) discard;
    }
    vec3 w = tex.rgb;
    float kulit = smoothstep(0.02, 0.10, w.r - w.b) * step(w.g, w.r) * step(0.5, w.r) * (1.0 - uMode.x);
    float abu = dot(w, vec3(0.3, 0.5, 0.2));
    w = mix(w, mix(vec3(0.90, 0.91, 0.93), vec3(0.66, 0.68, 0.73), uMode.z) * (0.78 + 0.24 * abu), uMode.x * 0.95);
    if (uMode.w > 0.5) {            // garis tepi: warna dasar yang digelapkan
        oWarna = vec4(pow(w, vec3(2.2)) * vec3(0.40, 0.33, 0.44), buram);
        return;
    }
    vec3 N = normalize(vNor);
    vec3 V = normalize(uMata - vPos);
    bool belakang = !gl_FrontFacing;
    if (belakang) N = -N;
    float nk = dot(N, uArahKunci) + (uJenis.x < 0.0 ? 0.26 : 0.0);
    float bay = uJenis.x > 0.0 ? mix(1.0, smoothstep(0.30, 0.70, bayangan(vBayang)), uJenis.x) : 1.0;
    float terang = min(smoothstep(-0.05, 0.07, nk + 0.03), bay);
    if (belakang) terang = 0.0;
    vec3 teduh = mix(vec3(0.72, 0.755, 0.90), vec3(0.955, 0.745, 0.70), kulit);
    vec3 c = w * mix(teduh, vec3(1.0), terang);
    c *= mix(vec3(0.90, 0.90, 0.95), vec3(1.0), smoothstep(-0.95, -0.35, nk));
    c *= 0.965 + 0.05 * N.z;

    if (uJenis.y > 0.5) {           // cincin kilau rambut
        float h = dot(N, normalize(V * 0.55 + uArahKunci * 0.35 + vec3(0.0, 0.0, 0.55))) + (abu - 0.89) * 0.9;
        float cincin = smoothstep(0.900, 0.935, h) * (1.0 - smoothstep(0.985, 1.01, h) * 0.5);
        c = mix(c, vec3(1.0), cincin * mix(0.25, 0.80, terang) * (1.0 - 0.6 * uMode.x));
    }
    float f = 1.0 - clamp(dot(N, V), 0.0, 1.0);
    float pinggir = smoothstep(0.62, 0.78, f) * smoothstep(-0.15, 0.55, dot(N, uArahTepi));
    c += (w * 0.5 + 0.5) * pinggir * 0.20;
    if (uJenis.z > 0.5) c = w;

    // sorot otot: utama = merah jingga, pendukung = kuning jingga
    if (uJenis.w > 0.5) {
        vec2 o = texture(uOtot, vUV).rg;
        float kuat = smoothstep(0.10, 0.62, o.r) * uMode.y;
        vec3 api = mix(vec3(1.0, 0.74, 0.27), vec3(1.0, 0.37, 0.20), smoothstep(0.40, 0.90, o.g));
        c = mix(c, api * mix(vec3(0.86, 0.74, 0.74), vec3(1.0), terang) + pinggir * 0.10, kuat);
    }
    c *= mix(1.0, 0.94, uMode.z);
    oWarna = vec4(clamp(c, 0.0, 1.0), buram);
}

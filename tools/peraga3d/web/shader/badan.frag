#version 300 es
precision highp float;
precision highp sampler2DShadow;
in vec3 vPos;
in vec3 vNor;
in vec2 vUV;
in vec4 vBayang;
uniform sampler2D uWarna;
uniform sampler2D uDetail;          // RG = normal, B = kilap
uniform sampler2D uOtot;            // otot yang bekerja (sudah digabung untuk gerakan ini)
uniform sampler2DShadow uPeta;
uniform vec3 uMata;
uniform vec3 uArahKunci;            // ke arah lampu utama
uniform vec3 uArahIsi;
uniform vec3 uArahTepi;
uniform vec4 uMode;                 // x: mode otot 0..1, y: kuat sorot, z: gelap 0..1, w: 1 = pakai normal map
uniform float uAlfa;                // 0 = buram, >0 = rambut dengan tepi MSAA, <0 = rambut dengan potongan tegas
out vec4 oWarna;

float bayangan(vec4 s, float nl) {
    vec3 p = s.xyz / s.w * 0.5 + 0.5;
    if (p.x < 0.0 || p.x > 1.0 || p.y < 0.0 || p.y > 1.0 || p.z > 1.0) return 1.0;
    float t = 1.0 / float(textureSize(uPeta, 0).x);
    float z = p.z - 0.0012 - 0.003 * (1.0 - nl);
    float j = 0.0;
    for (int y = -1; y <= 1; y++)
        for (int x = -1; x <= 1; x++)
            j += texture(uPeta, vec3(p.xy + vec2(float(x), float(y)) * t * 1.5, z));
    return j / 9.0;
}

vec3 normalDetail(vec3 N, vec3 tn) {
    vec3 dp1 = dFdx(vPos), dp2 = dFdy(vPos);
    vec2 du1 = dFdx(vUV), du2 = dFdy(vUV);
    vec3 dp2p = cross(dp2, N), dp1p = cross(N, dp1);
    vec3 T = dp2p * du1.x + dp1p * du2.x;
    vec3 B = dp2p * du1.y + dp1p * du2.y;
    float k = max(dot(T, T), dot(B, B));
    if (k < 1e-12) return N;
    float inv = inversesqrt(k);
    return normalize(T * inv * tn.x - B * inv * tn.y + N * tn.z);
}

void main() {
    vec4 tex = texture(uWarna, vUV);
    float buram = 1.0;
    if (uAlfa > 0.0) {                       // tepi halus lewat MSAA (alpha to coverage)
        buram = clamp((tex.a - uAlfa) / max(fwidth(tex.a), 0.0001) + 0.5, 0.0, 1.0);
        if (buram < 0.02) discard;
    } else if (uAlfa < 0.0 && tex.a < -uAlfa) discard;
    vec3 warna = pow(tex.rgb, vec3(2.2));
    vec3 N = normalize(vNor);
    vec3 V = normalize(uMata - vPos);
    if (uAlfa != 0.0 && dot(N, V) < 0.0) N = -N;
    float kilap = 0.15;
    if (uMode.w > 0.5) {
        vec3 d = texture(uDetail, vUV).rgb;
        vec2 xy = d.xy * 2.0 - 1.0;
        N = normalDetail(N, vec3(xy * 0.9, sqrt(max(0.05, 1.0 - dot(xy, xy)))));
        kilap = d.z;
    }
    float kulit = smoothstep(0.03, 0.16, tex.r - tex.b) * step(tex.g, tex.r);

    // mode otot: badan jadi abu-abu, otot yang bekerja menyala
    float abu = dot(warna, vec3(0.3, 0.5, 0.2));
    vec3 tanah = mix(vec3(0.62), vec3(0.42), uMode.z);
    warna = mix(warna, tanah * (0.75 + 0.6 * abu), uMode.x * 0.94);
    kulit *= 1.0 - uMode.x;
    kilap *= 1.0 - uMode.x * 0.6;

    float nk = dot(N, uArahKunci);
    float bay = bayangan(vBayang, clamp(nk, 0.0, 1.0));
    float bungkus = 0.28 * kulit + 0.08;
    float kunci = clamp((nk + bungkus) / (1.0 + bungkus), 0.0, 1.0);
    kunci *= mix(bay, 1.0, 0.12);
    // tepi gelap kulit sedikit kemerahan (cahaya tembus kulit)
    vec3 merah = mix(vec3(1.0), vec3(1.0, 0.72, 0.62), kulit * smoothstep(0.55, 0.0, abs(kunci - 0.18) * 2.2) * 0.55);

    float isi = clamp(dot(N, uArahIsi) * 0.5 + 0.5, 0.0, 1.0);
    float langit = N.z * 0.5 + 0.5;
    vec3 sekitar = mix(vec3(0.30, 0.27, 0.26), vec3(0.50, 0.53, 0.58), langit);
    vec3 c = warna * (sekitar + vec3(1.0, 0.97, 0.92) * 2.05 * kunci * merah + vec3(0.62, 0.72, 0.85) * 0.42 * isi * isi);

    vec3 H = normalize(uArahKunci + V);
    float s = pow(max(dot(N, H), 0.0), mix(18.0, 48.0, kilap)) * (0.10 + kilap * 0.9) * bay * step(0.0, nk);
    c += vec3(1.0, 0.98, 0.95) * s * 0.55;
    float f = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 3.5);
    c += (warna * 0.6 + 0.10) * f * (0.35 + 1.1 * max(dot(N, uArahTepi), 0.0));

    // sorot otot: utama = merah jingga, pendukung = kuning jingga
    vec2 o = uMode.w > 0.5 ? texture(uOtot, vUV).rg : vec2(0.0);      // r: bentuk otot, g: seberapa kuat bekerja
    float kuat = smoothstep(0.10, 0.62, o.r) * uMode.y;
    vec3 api = mix(vec3(1.0, 0.47, 0.10), vec3(0.98, 0.115, 0.020), smoothstep(0.40, 0.90, o.g)) * (0.72 + 0.30 * o.r);
    vec3 nyala = api * (0.50 + 0.95 * kunci + 0.35 * isi) + vec3(1.0, 0.85, 0.7) * s * 0.35 + vec3(0.35, 0.12, 0.04) * f;
    c = mix(c, nyala, kuat);

    float ab = dot(c, vec3(0.3, 0.55, 0.15));
    c = mix(vec3(ab), c, 0.94) * 0.60;
    c = (c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14);   // kurva film
    oWarna = vec4(pow(clamp(c, 0.0, 1.0), vec3(1.0 / 2.2)), buram);
}

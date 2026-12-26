#version 300 es
precision highp float;
precision highp sampler2D;
// Naya dari gambar diam: tiap titik layar mencari asalnya di gambar setelah digeser oleh napas, kepala, rambut, dan jaket.
// Rumusnya sama dengan geser() di tools/naya2d/gerak.py. Semua ukuran dalam piksel gambar.
in vec2 vP;
uniform sampler2D uBadan, uLatar, uWajah, uPetaA, uPetaB;
uniform vec2 uPetaUk, uLatarUk, uWajahUk;
uniform vec4 uBadanKotak;
uniform vec4 uKepala; // putaran (radian), turun, pusat leher x, y
uniform vec2 uNapas;  // naik, melebar
uniform vec3 uRambut; // fase ayunan
uniform vec3 uKain;   // jaket x, jaket y, untai depan x
uniform vec4 uMataKi, uMataKa, uMulut;       // letak potongan wajah: x, y, lebar, tinggi
uniform vec3 uUbinKi, uUbinKa, uUbinMulut;   // letak di uWajah dan dipakai (1) atau tidak (0)
uniform vec4 uLatarGeser; // pusat x, y, geser x, perbesaran
uniform float uRedup;
out vec4 oWarna;

vec3 pasang(vec3 dasar, vec2 s, vec4 kotak, vec3 ubin) {
    vec2 q = clamp(s - kotak.xy, vec2(0.5), kotak.zw - 0.5);
    vec3 c = texture(uWajah, (q + ubin.xy) / uWajahUk).rgb;
    vec2 tepi = smoothstep(vec2(1.0), vec2(8.0), min(s - kotak.xy, kotak.xy + kotak.zw - s));
    return mix(dasar, c, tepi.x * tepi.y * ubin.z);
}

void main() {
    vec4 a = texture(uPetaA, vP / uPetaUk); // kepala, napas, rambut, fase rambut
    vec4 b = texture(uPetaB, vP / uPetaUk); // jaket, untai depan, dada
    vec2 d = vec2(-(vP.y - uKepala.w), vP.x - uKepala.z) * uKepala.x * a.x;
    d.y += a.x * uKepala.y - uNapas.x * a.y;
    d.x += (vP.x - 870.0) * uNapas.y * b.z;
    float u = uRambut.x - 3.1 * a.w;
    d.x += a.z * (17.0 * sin(u) + 6.0 * sin(uRambut.y - 5.0 * a.w));
    d.y += a.z * (6.0 * sin(u + 1.2) + 2.5 * sin(uRambut.z - 4.0 * a.w));
    d += b.x * uKain.xy + vec2(b.y * uKain.z, 0.0);

    vec2 s = vP - d;
    vec4 c = texture(uBadan, (s - uBadanKotak.xy) / uBadanKotak.zw, -0.4);
    vec3 w = pasang(pasang(pasang(c.rgb, s, uMataKi, uUbinKi), s, uMataKa, uUbinKa), s, uMulut, uUbinMulut);
    vec2 l = (vP - uLatarGeser.xy) / uLatarGeser.w + uLatarGeser.xy + vec2(uLatarGeser.z, 0.0);
    vec3 latar = texture(uLatar, l / uLatarUk).rgb;
    oWarna = vec4((w + latar * (1.0 - c.a)) * uRedup, 1.0);
}

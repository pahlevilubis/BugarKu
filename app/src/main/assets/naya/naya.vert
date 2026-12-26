#version 300 es
precision highp float;
// Satu segitiga yang menutupi seluruh layar, tanpa penyangga titik.
uniform vec4 uKamera; // kiri, atas, lebar, tinggi bagian gambar yang terlihat
out vec2 vP;
void main() {
    vec2 q = vec2(float((gl_VertexID & 1) * 4 - 1), float((gl_VertexID & 2) * 2 - 1));
    vP = uKamera.xy + (q * vec2(0.5, -0.5) + 0.5) * uKamera.zw;
    gl_Position = vec4(q, 0.0, 1.0);
}

#version 300 es
// Benda diam (kursi, dinding, matras, botol) dan peta bayangannya
precision highp float;
layout(location=0) in vec3 aPos;
layout(location=1) in vec3 aNor;
layout(location=2) in vec4 aWarna;
uniform mat4 uVP;
uniform mat4 uCahaya;
uniform vec4 uGerak[3];      // matriks 3x4 benda
out vec3 vPos;
out vec3 vNor;
out vec4 vWarna;
out vec4 vBayang;
void main() {
    vec4 p = vec4(aPos, 1.0);
    vPos = vec3(dot(uGerak[0], p), dot(uGerak[1], p), dot(uGerak[2], p));
    vNor = vec3(dot(uGerak[0].xyz, aNor), dot(uGerak[1].xyz, aNor), dot(uGerak[2].xyz, aNor));
    vWarna = aWarna;
    vBayang = uCahaya * vec4(vPos + vNor * 0.6, 1.0);
    gl_Position = uVP * vec4(vPos, 1.0);
}

#version 300 es
// Badan peraga: skinning 4 tulang. uTulang = 3 baris matriks (3x4) per tulang.
precision highp float;
layout(location=0) in vec3 aPos;
layout(location=1) in vec3 aNor;
layout(location=2) in vec2 aUV;
layout(location=3) in vec4 aTulang;
layout(location=4) in vec4 aBobot;
uniform vec4 uTulang[204];
uniform mat4 uVP;
uniform mat4 uCahaya;
out vec3 vPos;
out vec3 vNor;
out vec2 vUV;
out vec4 vBayang;
void main() {
    ivec4 b = ivec4(aTulang) * 3;
    vec4 r0 = uTulang[b.x] * aBobot.x + uTulang[b.y] * aBobot.y + uTulang[b.z] * aBobot.z + uTulang[b.w] * aBobot.w;
    vec4 r1 = uTulang[b.x + 1] * aBobot.x + uTulang[b.y + 1] * aBobot.y + uTulang[b.z + 1] * aBobot.z + uTulang[b.w + 1] * aBobot.w;
    vec4 r2 = uTulang[b.x + 2] * aBobot.x + uTulang[b.y + 2] * aBobot.y + uTulang[b.z + 2] * aBobot.z + uTulang[b.w + 2] * aBobot.w;
    vec4 p = vec4(aPos, 1.0);
    vPos = vec3(dot(r0, p), dot(r1, p), dot(r2, p));
    vNor = vec3(dot(r0.xyz, aNor), dot(r1.xyz, aNor), dot(r2.xyz, aNor));
    vUV = aUV;
    vBayang = uCahaya * vec4(vPos + normalize(vNor) * 0.6, 1.0);
    gl_Position = uVP * vec4(vPos, 1.0);
}

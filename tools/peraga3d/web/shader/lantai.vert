#version 300 es
precision highp float;
layout(location=0) in vec2 aPos;     // -1..1
uniform mat4 uVP;
uniform mat4 uCahaya;
uniform vec4 uLantai;                // pusat x,y + jari-jari
out vec3 vPos;
out vec4 vBayang;
void main() {
    vPos = vec3(uLantai.xy + aPos * uLantai.z, 0.0);
    vBayang = uCahaya * vec4(vPos, 1.0);
    gl_Position = uVP * vec4(vPos, 1.0);
}

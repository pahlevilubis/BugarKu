#version 300 es
precision highp float;
layout(location=0) in vec2 aPos;
out vec2 vP;
void main() { vP = aPos * 0.5 + 0.5; gl_Position = vec4(aPos, 0.999, 1.0); }

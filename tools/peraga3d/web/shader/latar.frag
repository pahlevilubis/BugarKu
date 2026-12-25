#version 300 es
precision highp float;
in vec2 vP;
uniform vec4 uMode;
out vec4 oWarna;
void main() {
    float d = length((vP - vec2(0.5, 0.42)) * vec2(1.0, 0.85));
    vec3 t = mix(vec3(0.972, 0.976, 0.984), vec3(0.868, 0.882, 0.904), smoothstep(0.05, 0.80, d));
    vec3 g = mix(vec3(0.225, 0.245, 0.285), vec3(0.105, 0.115, 0.135), smoothstep(0.0, 0.75, d));
    float butir = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) / 255.0;
    oWarna = vec4(mix(t, g, uMode.z) + butir, 1.0);
}

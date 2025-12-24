#version 330 core

layout(location = 0) in vec2 vt_uvs;
layout(location = 2) in vec3 vt_pos;

uniform vec2 vt_scale;
uniform vec2 vt_position;
uniform vec2 vt_screen;
uniform int  vt_flip_y;

out vec2 uvs;

void main(){
    vec2 vertex_pos = vt_pos.xy;

    vec2 pos_ndc = vec2(
        (vt_position.x / vt_screen.x) * 2.0 - 1.0,
        1.0 - (vt_position.y / vt_screen.y) * 2.0
    );

    vec2 scl_ndc = vec2(
        vt_scale.x / vt_screen.x,
        vt_scale.y / vt_screen.y
    );

    gl_Position = vec4(pos_ndc + (vertex_pos * scl_ndc), 0.0, 1.0);
    if (vt_flip_y != 0)
        uvs = vec2(vt_uvs.x, 1.0 - vt_uvs.y);
    else
        uvs = vt_uvs;
}

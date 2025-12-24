#version 330 core

layout (location = 0) in vec3 vt_pos;
layout (location = 1) in vec2 vt_uv;

out vec2 uvs;

void main(){
   uvs = uvs;
   gl_Position = vec4(vt_pos, 1.0);
   return;
}

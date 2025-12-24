#version 330 core

uniform sampler2D fg_albedo;
in vec2 uvs;

out vec4 FragColor;

void main(){
   vec4 texColor = texture(fg_albedo, uvs);
   FragColor = texColor;
}

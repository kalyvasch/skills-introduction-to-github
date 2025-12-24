#version 330 core

uniform sampler2D fg_albedo;
uniform int fg_total_y;
uniform int fg_size_y;
uniform int fg_pos;
in vec2 uvs;

void main(){
   vec2 nuvs = uvs;
   float height = float(fg_size_y) / float(fg_total_y);
   nuvs.y       = nuvs.y * height + height * (float(fg_pos) - 1.0);

   vec4 sprite_clr = texture(fg_albedo, nuvs);

   gl_FragColor = sprite_clr;
}

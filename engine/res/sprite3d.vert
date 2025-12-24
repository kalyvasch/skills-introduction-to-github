#version 330 core

layout(location = 0) in vec2 vt_uvs;
layout(location = 1) in vec3 vt_normal;
layout(location = 2) in vec2 vt_pos;

uniform mat4 vt_cam_matrix;
uniform mat4 vt_prj_matrix;
uniform vec3 vt_bilpos;

out vec3 normal;
out vec2 uvs;

void main(){
   normal = vt_normal;
   uvs = vec2(vt_uvs.x, 1.0 - vt_uvs.y);

    vec3 camRight = vec3(
        vt_cam_matrix[0][0],
        vt_cam_matrix[1][0],
        vt_cam_matrix[2][0]
    );

    vec3 camUp = vec3(
        vt_cam_matrix[0][1],
        vt_cam_matrix[1][1],
        vt_cam_matrix[2][1]
    );

    // build billboard vertex in world space
    vec3 worldpos =
        vt_bilpos +
        camRight * vt_pos.x +
        camUp    * vt_pos.y;

   gl_Position = vt_prj_matrix * vt_cam_matrix * vec4(worldpos, 1.0);
   return;
}
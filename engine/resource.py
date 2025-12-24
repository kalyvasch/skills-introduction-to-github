from  enum				   import IntEnum;
from .error				   import *;
from .file				   import *;
from stb				   import image;
from OpenGL.GL			   import *;
from glfw			       import *;
from pywavefront.wavefront import *;
from ctypes				   import *;
import numpy;
import glm;

class gl_data_format_t(IntEnum):
   v3f         = GL_V3F;
   c3f_v3f     = GL_C3F_V3F;
   n3f_v3f     = GL_N3F_V3F;
   t2f_v3f     = GL_T2F_V3F;
   t2f_c3f_v3f = GL_T2F_C3F_V3F;
   t3f_n3f_v3f = GL_T2F_N3F_V3F;
#--

vert_formats = {
   'V3F'        : GL_V3F,
   'C3F_V3F'    : GL_C3F_V3F,
   'N3F_V3F'    : GL_N3F_V3F,
   'T2F_V3F'    : GL_T2F_V3F,
   'T2F_C3F_V3F': GL_T2F_C3F_V3F,
   'T2F_N3F_V3F': GL_T2F_N3F_V3F,
}

resources = [];

def free_resources():
   for res in resources:
      res.free();
   #--
   return;
#--

class resource_t:
   def __init__(self):
      global resources;
      resources.append(self);
      return;
   #--

   def free(self):
      return;
   #--
#--

class animres_t(resource_t):
   def __init__(self, path : str):
      super().__init__();

      file  = file_t(path);
      lines = file.get_lines();

      self.img      = None;
      self.duration = 0.03;
      self.size_y   = -1;

      self.anims = {};

      await_frames = False;
      last_anim : str;

      for line in lines:
         if line.startswith("#"):
            continue;
         #--

         parts = line.split(' ');

         if len(parts) == 2:
            parts[1] = parts[1][:-1]; # strip the dumb little newline
         #--

         match parts[0]:
            case "img":
               self.img = imageres_t(to_realpath(parts[1]));
               await_frames = False;
            #--
            case "dur":
               self.duration = float(parts[1]);
               await_frames = False;
            #--
            case "siz":
               self.size_y = int(parts[1]);
               await_frames = False;
            #--
            case "ani":
               last_anim = parts[1];
               self.anims[last_anim] = [];
               await_frames = True;
            #--
            case "max":
               self.max_frames = int(parts[1]);
               await_frames = False;
            #--
            case _:
               if await_frames:
                  self.anims[last_anim].append(int(parts[0]));
                  continue;
               #--

               fault("bad statement for anim : " + line);
            #--
         #--
      #--

      #print(self.anims);

      if self.img == None:
         fault("missing image in anim : " + path);
      #--

      if self.size_y == -1:
         fault("missing image size in anim : " + path);
      #--

      return;
   #--

   def free(self):
      return;
   #--
#--

class modelres_t(resource_t):
   def __init__(self, path : str):
      super().__init__();

      scene = Wavefront(to_realpath(path));

      #for now
      mat = list(scene.materials.items())[0][1];

      self.format    = vert_formats.get(mat.vertex_format);
      self.gl_data   = (GLfloat * len(mat.vertices))(*mat.vertices);
      self.tri_count = int(len(mat.vertices) / mat.vertex_size);

      if mat.texture:
         self.image = imageres_t(mat.texture.find());
      #--

      self.vao_id = glGenVertexArrays(1);
      self.vbo_id = glGenBuffers(1);

      glBindVertexArray(self.vao_id);
      glBindBuffer(GL_ARRAY_BUFFER, self.vbo_id);
      glBufferData(GL_ARRAY_BUFFER, self.gl_data, GL_STATIC_DRAW);

      stride = mat.vertex_size * 4;

      match (self.format):
         case gl_data_format_t.t3f_n3f_v3f:
            # T2F -> 2 floats for texture coords
            glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(0));
            glEnableVertexAttribArray(0);

            # N3F -> 3 floats for normals
            glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(8));
            glEnableVertexAttribArray(1);

            # V3F -> 3 floats for position
            glVertexAttribPointer(2, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(20));
            glEnableVertexAttribArray(2);
         case _:
            fault("uknown opengl vertex array format");
      #--

      glBindVertexArray(0);

      return;
   #--

   def free(self):
      glDeleteBuffers(1, [self.vbo_id]);
      glDeleteVertexArrays(1, [self.vao_id]);
      return;
   #--
#--

class soundres_t:
   def __init__(self, path : str):
      return;
   #--
#--

class imageres_t(resource_t):
   total_samplers = 0;

   def __init__(self, path : str):
      super().__init__();

      self.data = image.load(path);
      self.id   = glGenTextures(1);
      self.sampler_id = imageres_t.total_samplers;

      glBindTexture(GL_TEXTURE_2D, self.id);

      if self.data.shape[2] != 4:
         fault("bad image format, must be RGBA, at " + path);
      #--

      glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
      glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, self.data.shape[0], self.data.shape[1], 0, GL_RGBA, GL_UNSIGNED_BYTE, numpy.asarray(self.data, dtype=numpy.uint8));
      glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
      glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
      glGenerateMipmap(GL_TEXTURE_2D);

      imageres_t.total_samplers += 1;
      return;
   #--

   def get_size(self):
      return glm.vec2(self.data.shape[0], self.data.shape[1]);
   #--

   def free(self):
      return;
   #--
#--

class shader_type_t(IntEnum):
   vertex   = GL_VERTEX_SHADER;
   fragment = GL_FRAGMENT_SHADER;
#--

class shaderres_t(resource_t):
   def __init__(self, path : str, shader_type : shader_type_t):
      super().__init__();

      file   = file_t(path);
      source = file.get_content();

      self.shader_id = glCreateShader(int(shader_type));

      glShaderSource(self.shader_id, source);
      glCompileShader(self.shader_id);

      if not glGetShaderiv(self.shader_id, GL_COMPILE_STATUS):
         fault("failed to compile shader : " + path + "\n" + glGetShaderInfoLog(self.shader_id).decode("utf-8"));
         return;
      #--

      return;
   #--

   def free(self):
      glDeleteShader(self.shader_id);
      return;
   #--

   def get_shader_id(self):
      return self.shader_id;
   #--
#--

class materialres_t(resource_t):
   def from_shaders(self, vert : shaderres_t, frag : shaderres_t):
      self.program_id = glCreateProgram();

      glAttachShader(self.program_id, vert.get_shader_id());
      glAttachShader(self.program_id, frag.get_shader_id());

      glLinkProgram(self.program_id);

      if not glGetProgramiv(self.program_id, GL_LINK_STATUS):
         fault("failed to link shader program\n" + glGetProgramInfoLog(self.program_id).decode("utf-8"));
         return None;
      #--

      return self;
   #--

   def free(self):
      glDeleteProgram(self.program_id);
      return;
   #--

   def from_paths(self, vert : str, frag : str):
      vert_shader = shaderres_t(vert, shader_type_t.vertex);
      frag_shader = shaderres_t(frag, shader_type_t.fragment);

      return self.from_shaders(vert_shader, frag_shader);
   #--

   def use(self):
      glUseProgram(self.program_id);
      return;
   #--

   def set_bool(self, name : str, value : bool):
      glUniform1i(glGetUniformLocation(self.program_id, name), int(value));
      return;
   #--

   def set_int(self, name : str, value : int):
      glUniform1i(glGetUniformLocation(self.program_id, name), value);
      return;
   #--

   def set_float(self, name : str, value : float):
      glUniform1f(glGetUniformLocation(self.program_id, name), value);
      return;
   #--

   def set_mat4(self, name : str, value):
      glUniformMatrix4fv(glGetUniformLocation(self.program_id, name), 1, GL_FALSE, glm.value_ptr(value));
      return;
   #--

   def set_vec2(self, name : str, value):
      glUniform2fv(glGetUniformLocation(self.program_id, name), 1, glm.value_ptr(value));
      return;
   #--

   def set_vec3(self, name : str, value):
      glUniform3fv(glGetUniformLocation(self.program_id, name), 1, glm.value_ptr(value));
      return;
   #--

   def set_sampler2d(self, name : str, image):
      glUniform1i(glGetUniformLocation(self.program_id, name), image.sampler_id);
      glActiveTexture(image.sampler_id + GL_TEXTURE0);
      glBindTexture(GL_TEXTURE_2D, image.id);
      return;
   #--
#--

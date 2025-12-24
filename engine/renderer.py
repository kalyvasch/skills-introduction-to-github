from   OpenGL.GL  import *;
from  .window     import *;
from  .actor      import *;
import glm;

class renderer_t:
   def __init__(self, window : window_t):
      self.clear = glm.vec3();
      self.win  = window;
      return;
   #--

   def set_clearclr(self, color):
      self.clear = color;
      return;
   #--

   def render(self):
      newsize = glfwGetWindowSize(self.win.get_internal());
      glViewport(0, 0, newsize[0], newsize[1]);
      get_cur_camera().set_screensize(newsize[0], newsize[1]);

      glClearColor(self.clear.x, self.clear.y, self.clear.z, 1.0);
      glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);

      glEnable(GL_CULL_FACE);
      glCullFace(GL_BACK);

      glEnable(GL_DEPTH_TEST);
      glDepthFunc(GL_LESS);

      scene_render();
      self.win.swap_buffs();
      return;
   #--
#--

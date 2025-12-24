import glm;

from glfw       import *;
from OpenGL.GL  import *;

from .actor     import *;
from .delta     import *;
from .error     import *;
from .file      import *;
from .input     import *;
from .renderer  import *;
from .resource  import *;
from .window    import *;
from .physics   import *;
from .audio     import *;

def init():
   init_delta();

   if not glfwInit():
      fault("Failed to initialize GLFW");
   #--

   glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 3);
   glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 3);
   glfwWindowHint(GLFW_OPENGL_PROFILE, GLFW_OPENGL_CORE_PROFILE);
   glfwWindowHint(GLFW_DEPTH_BITS, 24);

   return;
#--

def die():
   free_resources();
   glfwTerminate();

   return;
#--

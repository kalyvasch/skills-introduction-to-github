from  glfw   import *;
from .error  import *;
from .window import *;
from .file   import *;
from .actor  import *;

input_code_map = {
   "a"         : GLFW_KEY_A,
   "b"         : GLFW_KEY_B,
   "c"         : GLFW_KEY_C,
   "d"         : GLFW_KEY_D,
   "e"         : GLFW_KEY_E,
   "f"         : GLFW_KEY_F,
   "g"         : GLFW_KEY_G,
   "h"         : GLFW_KEY_H,
   "i"         : GLFW_KEY_I,
   "j"         : GLFW_KEY_J,
   "k"         : GLFW_KEY_K,
   "l"         : GLFW_KEY_L,
   "m"         : GLFW_KEY_M,
   "n"         : GLFW_KEY_N,
   "o"         : GLFW_KEY_O,
   "p"         : GLFW_KEY_P,
   "q"         : GLFW_KEY_Q,
   "r"         : GLFW_KEY_R,
   "s"         : GLFW_KEY_S,
   "t"         : GLFW_KEY_T,
   "u"         : GLFW_KEY_U,
   "v"         : GLFW_KEY_V,
   "w"         : GLFW_KEY_W,
   "x"         : GLFW_KEY_X,
   "y"         : GLFW_KEY_Y,
   "z"         : GLFW_KEY_Z,
   "lshift"    : GLFW_KEY_LEFT_SHIFT,
   "rshift"    : GLFW_KEY_RIGHT_SHIFT,
   "space"     : GLFW_KEY_SPACE,
   "esc"       : GLFW_KEY_ESCAPE,
   "lmouse"    : GLFW_MOUSE_BUTTON_LEFT,
   "rmouse"    : GLFW_MOUSE_BUTTON_RIGHT,
   "uarrow"    : GLFW_KEY_UP,
   "darrow"    : GLFW_KEY_DOWN,
   "larrow"    : GLFW_KEY_LEFT,
   "rarrow"    : GLFW_KEY_RIGHT,
   "f1"        : GLFW_KEY_F1,
   "f2"        : GLFW_KEY_F2,
   "f3"        : GLFW_KEY_F3,
   "f4"        : GLFW_KEY_F4,
   "f5"        : GLFW_KEY_F5,
   "f6"        : GLFW_KEY_F6,
   "f7"        : GLFW_KEY_F7,
   "f8"        : GLFW_KEY_F8,
   "f9"        : GLFW_KEY_F9,
   "f10"       : GLFW_KEY_F10,
};

inputmap_dict = {};
inputmap_window : window_t; # this kinda sucks
key_states = {};

def key_state_cb(window, key, scancode, action, mods):
   key_states[key] = action;
   return;
#--

def btn_state_cb(window, button, action, mods):
   key_states[button] = action;
   return;
#--

def reg_inputmap(path : str, window : window_t):
   global inputmap_window;
   inputmap_window = window;

   file : file_t = file_t(path);

   lines = file.get_lines();

   for line in lines:
      arr = line.split();
      inputmap_dict[arr[0]] = name_to_glscancode(arr[1]);
   #--

   glfwSetKeyCallback(window.win, key_state_cb);
   glfwSetMouseButtonCallback(window.win, btn_state_cb);

   return;
#--

def name_to_glscancode(name : str):
   global inputmap_dict;
   return input_code_map.get(name);
#--

def get_key_state(name :str, window : window_t = None):
   global inputmap_window;
   global inputmap_dict;
   global key_states;

   if not window:
      window = inputmap_window;
   #--

   code  = inputmap_dict.get(name, input_code_map.get(name, None)); # do a default code so we can force check against a codename.
   state = key_states.get(code);

   return state;
#--

def key_pressed(name : str, window : window_t = None):
   global inputmap_window;

   if window == None:
      window = inputmap_window;
   #--

   code = inputmap_dict.get(name, input_code_map.get(name, None));
   if code in [GLFW_MOUSE_BUTTON_LEFT, GLFW_MOUSE_BUTTON_RIGHT]:
      return glfwGetMouseButton(window.win, code) == GLFW_PRESS;
   #--

   state = get_key_state(name, window);
   return state == GLFW_PRESS or state == GLFW_REPEAT;
#--

def key_just_pressed(name : str, window : window_t = None):
   global key_states;

   state = get_key_state(name, window);

   if state == GLFW_PRESS:
      code = inputmap_dict.get(name, input_code_map.get(name, None));
      key_states[code] = GLFW_RELEASE;
   #--

   return state == GLFW_PRESS;
#--

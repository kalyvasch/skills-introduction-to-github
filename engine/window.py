from glfw      import *;
from glfw.GLFW import *;
from .actor    import *;
from .error    import *;

default_size_x: int = 800;
default_size_y: int = 600;

class window_t:
    def __init__(self, title):
        self.title = title;
        self.win = glfwCreateWindow(default_size_x, default_size_y, self.title, None, None);

        if not self.win:
            fault("Failed to make window");

        self.make_cur();
        set_cursor_pos_callback(self.win, self.mouse_callback);

        self.set_mouse_capture(True);
        glfwFocusWindow(self.win);
        return;
    #--

    def __del__(self):
        glfwDestroyWindow(self.win)
        return

    def mouse_callback(self, window, x, y):
       scene_mouse(x, y);
       return;
    #--

    def set_mouse_capture(self, capture : bool):
       if capture:
          glfwSetInputMode(self.win, GLFW_CURSOR, GLFW_CURSOR_DISABLED);
          self.mouse_captured = True;
       #--
       else:
          glfwSetInputMode(self.win, GLFW_CURSOR, GLFW_CURSOR_NORMAL);
          self.mouse_captured = False;
       #--
       return;
    #--

    def toggle_mouse_capture(self):
       self.set_mouse_capture(not self.mouse_captured);
       return;
    #--

    def make_cur(self):
        glfwMakeContextCurrent(self.win)
        return

    def set_size(self, w, h):
        glfwSetWindowSize(self.win, w, h)
        return

    def swap_buffs(self):
        glfwSwapBuffers(self.win)
        return

    def is_alive(self):
        return not glfwWindowShouldClose(self.win)

    def close(self):
        glfwSetWindowShouldClose(self.win, True)
        return

    def get_internal(self):
        return self.win

    def get_width(self):
        w, h = glfwGetWindowSize(self.win)
        return w

    def get_height(self):
        w, h = glfwGetWindowSize(self.win)
        return h


def poll_events():
    glfwPollEvents()
    return

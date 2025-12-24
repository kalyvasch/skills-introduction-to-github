from   math import cos, radians, sin, tan;
import glm;
import json;
import importlib;

from OpenGL.GL import *;

from .error    import *;
from .resource import *;
from .file     import *;

cur_camera = None;
cur_scene  = [];

def load_scene(path : str):
   global cur_scene;
   cur_scene = [];

   file = file_t(path);
   data = json.loads(file.get_content());

   for objstr in data:
      parts       = objstr.partition('.');
      module_name = parts[0];
      class_name  = parts[2];

      # get class
      module_real = importlib.import_module(module_name);
      class_real  = getattr(module_real, class_name);

      # create instances
      for args_list in data[objstr]:
         #for args in args_list:
         inst = class_real(*args_list); # class is responsible for its scene lifecylce (add, remove, etc)
         #--
      #--
   #--

   return;
#--

def scene_add(actor):
   global cur_scene;

   cur_scene.append(actor);
   actor.enter();
   return;
#--

def scene_remove(actor):
   global cur_scene;
   cur_scene.remove(actor);
   actor.exit();
   return;
#--

def scene_delta(dtime):
   global cur_scene;
   for actor in cur_scene:
      if not actor.is_paused():
         actor.delta(dtime);
      #--
   #--
   return;
#--

def scene_mouse(x, y):
   global cur_scene;
   for actor in cur_scene:
      if not actor.is_paused():
         actor.mouse(x, y);
      #--
   #--
   return;
#--

def scene_render():
   global cur_scene;
   for actor in cur_scene:
      actor.render();
   #--
   return;
#--

def get_scene():
   global cur_scene;
   return cur_scene;
#--

class actor_base_t:
   def __init__(self):
      self.paused = False;
      scene_add(self);
      return;
   #--

   def is_paused(self):
      return self.paused;
   #--

   def set_paused(self, paused):
      self.paused = paused;
      self.pause_changed();
      return;
   #--

   # virtual methods

   def render(self):
      return;
   #--

   def enter(self):
      return;
   #--

   def exit(self):
      return;
   #--

   def delta(self, dtime : float):
      return;
   #--

   def mouse(self, x, y):
      return;
   #--

   def pause_changed(self):
      return;
   #--
#--

class actorui_t(actor_base_t):
    def __init__(self, path, frag_path = ":res/ui.frag"):
        super().__init__()

        self.pos = glm.vec2();
        self.size = glm.vec2();
        self.centered = True;
        self.flip_y = False;

        if path != None:
           self.image = imageres_t(to_realpath(path));
           self.size = self.image.get_size();
        #--

        self.mat_res = materialres_t().from_paths(":res/ui.vert", frag_path);
        self.mesh_res = modelres_t(":res/primitive.obj");

        self.visible = True;
        return

    # --

    def set_image(self, image):
       self.image = image;
       return;
    #--

    def set_visible(self, vis):
       self.visible = vis;
       return;
    #--

    def render(self):
        if not self.visible:
            return
        # --

        camera = get_cur_camera()
        screen_size = camera.get_screensize()

        if self.centered:
            self.pos = screen_size * 0.5

        depth_test_enabled = glIsEnabled(GL_DEPTH_TEST)

        glDisable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        glClear(GL_DEPTH_BUFFER_BIT)

        self.mat_res.use()
        self.mat_res.set_vec2("vt_position", self.pos)
        self.mat_res.set_vec2("vt_scale", self.size)
        self.mat_res.set_vec2("vt_screen", screen_size)
        self.mat_res.set_int("vt_flip_y", 1 if self.flip_y else 0)

        self.mat_res.set_sampler2d("fg_albedo", self.image)

        glBindVertexArray(self.mesh_res.vao_id)
        glDrawArrays(GL_TRIANGLES, 0, self.mesh_res.tri_count)

        glBindVertexArray(0)

        if depth_test_enabled:
            glEnable(GL_DEPTH_TEST)
        return

    # --


# --

class actor3d_t(actor_base_t):

   def __init__(self, parent = None):
      super().__init__()

      self.pos = glm.vec3()
      self.rot = glm.vec3()
      self.scl = glm.vec3(1, 1, 1)
      self.front = glm.vec3()

      self.parent = parent;

      return
   #--

   def set_parent(self, actor):
      if actor is self:
         fault("attempt to make actor's parent itself");
      #--

      self.parent = actor;
      return;
   #--

   def get_global_rot(self):
      if not self.parent:
         return self.rot;
      #--

      return self.parent.get_global_rot() + self.rot;
   #--

   def get_global_pos(self):
      if not self.parent:
         return self.pos;
      #--

      return self.parent.get_global_pos() + self.pos;
   #--

   def get_global_scl(self):
      if not self.parent:
         return self.scl;
      #--

      return self.parent.get_global_scl() * self.scl;
   #--

   def get_front(self):
      dir = glm.vec3()

      rot = self.get_global_rot();

      dir.x = cos(glm.radians(rot.y)) * cos(glm.radians(rot.x))
      dir.y = sin(glm.radians(rot.x))
      dir.z = sin(glm.radians(rot.y)) * cos(glm.radians(rot.x))

      self.front = glm.normalize(dir)
      return self.front
    #--

   def get_right(self):
      self.get_front()
      self.right = glm.normalize(glm.cross(self.front, glm.vec3(0, 1, 0)))
      return self.right
    #--

   def get_up(self):
      self.get_right()
      self.up = glm.normalize(glm.cross(self.right, self.front))
      return self.up
   #--
#--

class sprite_t:
   def __init__(self, material, path):
      self.res = animres_t(path);
      self.mat = material;

      self.playing    = False;
      self.frame_time = 0.0;
      self.now_frames = [];
      self.now_count  = 0;
      self.index      = 0;

      self.set_size_y(self.res.size_y);
      self.set_total_size_y(int(self.res.img.get_size().y));
      self.set_duration(self.res.duration);
      self.set_pos_relative(0);
      return;
   #--

   def set_duration(self, dur):
      self.duration = dur;
   #--

   def set_pos(self, pos):
      self.mat.use();
      self.mat.set_int("fg_pos", pos);
      return;
   #--

   def set_pos_relative(self, pos):
      self.set_pos(self.res.max_frames - pos + 1);
      return;
   #--

   def set_size_y(self, y):
      self.mat.use();
      self.mat.set_int("fg_size_y", y);
      self.size_y = y;
      return;
   #--

   def set_total_size_y(self, y):
      self.mat.use();
      self.mat.set_int("fg_total_y", y);
      self.total_y = y;
      return;
   #--

   def get_anim(self, name):
      return self.res.anims.get(name);
   #--

   def play(self, name):
      self.playing    = True;
      self.frame_time = 0.0;

      self.now_frames = self.get_anim(name);
      self.now_count  = len(self.now_frames);
      self.index      = 0;

      self.set_pos_relative(self.now_frames[0]);
      return;
   #--

   def end(self):
      self.playing    = False;
      self.frame_time = 0.0;
      self.now_frames = [];
      self.now_count  = 0;
      self.index      = 0;
      self.set_pos_relative(0);
      return;
   #--

   def progress(self, dtime):
      if self.playing:
         self.frame_time += dtime;
         if self.frame_time >= self.duration:
            self.frame_time -= self.duration;

            if self.index >= self.now_count:
               self.end();
            #--
            else:
               self.set_pos_relative(self.now_frames[self.index]);
               self.index += 1;
            #--
         #--
      #--

      return;
   #--

#--

class sprite2d_t(actorui_t):
   def __init__(self, path):
      super().__init__(None, ":res/animated.frag");
      self.sprite = sprite_t(self.mat_res, path);
      self.set_image(self.sprite.res.img);
      return;
   #--

   def play(self, name):
      self.sprite.play(name);
      return;
   #--

   def end(self):
      self.sprite.end();
      return;
   #--

   def progress(self, dtime):
      self.sprite.progress(dtime);
      return;
   #--

   def delta(self, dtime):
      self.progress(dtime);
      return;
   #--
#--

class camera3d_t(actor3d_t):
   front = glm.vec3(0, 0, -1)

   def __init__(self, fov=75, near=0.1, far=1000.0):
        super().__init__()
        self.fov = fov
        self.near = near
        self.far = far
        self.aspect = 1
        self.screen = glm.vec2(800, 600)
        return

   # --

   def set_screensize(self, x, y):
      if y != 0:
         self.aspect = x / y
      else:
         self.aspect = 1.0
      self.screen = glm.vec2(x, y)
      return

   # --

   def get_screensize(self):
      return self.screen

   # --

   def get_view_matrix(self):
      self.get_front()
      self.get_up()

      pos = self.get_global_pos();

      return glm.lookAt(pos, pos + self.front, self.up)

   # --

   def get_projection_matrix(self):
      return glm.perspective(glm.radians(self.fov), self.aspect, self.near, self.far)

   # --

   def make_cur(self):
      global cur_camera
      cur_camera = self
      return
# --


def get_cur_camera():
   global cur_camera
   return cur_camera
# --

class mesh3d_t(actor3d_t):
   def __init__(self, pos, rot, mesh_path: str, vert_path: str, frag_path: str):
      super().__init__()
      self.mesh_res = modelres_t(mesh_path);
      self.mat_res = materialres_t().from_paths(vert_path, frag_path);
      self.visible = True;
      self.pos = glm.vec3(pos);
      self.rot = glm.vec3(rot);

      if hasattr(self.mesh_res, "image") and self.mesh_res.image:
         self.image = self.mesh_res.image;
      #--

      return;
   #--

   def set_image(self, img):
      self.image = img;
      return;
   #--

   def get_model_matrix(self):
      # We have to scale the matrix, then rotate it, then move it, in that order
      # We are not smart enough to implement this ourselves, so we use glm

      base_mat = glm.mat4(1.0); # identity matrix

      scl_mat = glm.scale(base_mat, self.get_global_scl());
      pos_mat = glm.translate(base_mat, self.get_global_pos());

      rot = self.get_global_rot();

      rot_mat = base_mat;
      rot_mat = glm.rotate(rot_mat, glm.radians(rot.x), glm.vec3(1, 0, 0));
      rot_mat = glm.rotate(rot_mat, glm.radians(rot.y), glm.vec3(0, 1, 0));
      rot_mat = glm.rotate(rot_mat, glm.radians(rot.z), glm.vec3(0, 0, 1));

      return pos_mat * rot_mat * scl_mat;
   #--

   def set_visible(self, visible):
      self.visible = visible;
      return;
   #--

   def is_visible(self):
      return self.visible;
   #--

   def render(self):
      if not get_cur_camera():
         return;
      #--

      if not self.visible:
         return;
      #--

      glEnable(GL_DEPTH_TEST);
      glDepthMask(GL_TRUE);
      glDepthFunc(GL_LESS);


      #glDisable(GL_BLEND);

      self.mat_res.use();

      self.mat_res.set_mat4("vt_cam_matrix", get_cur_camera().get_view_matrix());
      self.mat_res.set_mat4("vt_prj_matrix", get_cur_camera().get_projection_matrix());
      self.mat_res.set_mat4("vt_mod_matrix", self.get_model_matrix());

      self.mat_res.set_sampler2d("fg_albedo", self.image);

      glBindVertexArray(self.mesh_res.vao_id);
      glDrawArrays(GL_TRIANGLES, 0, self.mesh_res.tri_count);

      glBindVertexArray(0);
      return;
   #--
#--

class sprite3d_t(mesh3d_t):
   def __init__(self, pos, path):
      super().__init__(glm.vec3(pos), glm.vec3(), ":res/primitive.obj", ":res/sprite3d.vert", ":res/animated.frag");
      self.sprite = sprite_t(self.mat_res, path);
      self.set_image(self.sprite.res.img);
      return;
   #--

   def play(self, name):
      self.sprite.play(name);
      return;
   #--

   def end(self):
      self.sprite.end();
      return;
   #--

   def progress(self, dtime):
      self.sprite.progress(dtime);
      return;
   #--

   def delta(self, dtime):
      self.mat_res.use();
      self.mat_res.set_vec3("vt_bilpos", self.get_global_pos());
      self.progress(dtime);
      return;
   #--
#--

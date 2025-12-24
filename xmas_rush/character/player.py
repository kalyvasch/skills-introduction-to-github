import engine;
from  .user_shared import *;
from  .weapon      import *;

# player actor hierarchy:
#
# player
# -> head
#      -> camera
#      -> view ray (later)
# -> aabb

class player_t(user_t, engine.body3d_t):
   def __init__(self, pos, rot):
      super().__init__(pos, rot);

      self.head = engine.actor3d_t();
      self.head.set_parent(self);

      self.rot = engine.glm.vec3(rot);

      self.camera.make_cur();
      self.camera.set_parent(self.head);

      self.height  = 2.0;

      self.head.pos.y = self.height;

      self.base_fov = self.camera.fov;
      self.sprint_fov_offset = 6.0;
      self.cur_fov_offset = 0.0;

      self.twep = weapon_t(self);

      return;
   #--

   def delta(self, dtime):
      handle_switch_wish();

      wishdir = engine.glm.vec3(0);
      wishdir.z = engine.key_pressed("walk_fwrd")  - engine.key_pressed("walk_bwrd");
      wishdir.x = engine.key_pressed("walk_right") - engine.key_pressed("walk_left");

      j = engine.key_pressed("jump");
      s = engine.key_pressed("sprint");
      self.move_fps(dtime, wishdir, j, s);

      target = 0.0;
      if self.sprinting and engine.glm.length(self.velocity) > 0.1:
         target = self.sprint_fov_offset;
      #--

      k = 10.0 * dtime;
      if k > 1.0:
         k = 1.0;
      #--
      self.cur_fov_offset += (target - self.cur_fov_offset) * k;
      self.camera.fov = self.base_fov + self.cur_fov_offset;

      self.cam_keys(dtime);
      self.clamp_cam();
      return;
   #--

   def pause_changed(self):
      if hasattr(self, "twep") and self.twep:
         self.twep.set_paused(self.paused);
         self.twep.set_visible(not self.paused);
      #--
      return;
   #--

   def life_end(self):
      lives -= 1;

      if lives == 0:
         # show a game over screen later
         # respawn from start
         pass;
      #--

      # respawn
      return;
   #--
#--

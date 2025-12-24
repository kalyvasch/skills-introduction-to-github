import engine;
from  .user_shared import *;

class flycam_t(user_t, engine.actor3d_t):
   def __init__(self, pos, rot):
      super().__init__(pos, rot);

      self.accel = 8.0;
      self.speed = 6.0;
      self.wishdir = engine.glm.vec3(0);
      self.velocity = engine.glm.vec3(0);

      self.camera.set_parent(self);
      return;
   #--

   def delta(self, dtime):
      handle_switch_wish();

      self.wishdir = engine.glm.vec3(0)
      self.wishdir.z = engine.key_pressed("walk_fwrd")  - engine.key_pressed("walk_bwrd");
      self.wishdir.x = engine.key_pressed("walk_right") - engine.key_pressed("walk_left");

      new_pos = engine.glm.vec3(0);
      new_pos += self.camera.get_right() * self.wishdir.x;
      new_pos += self.camera.get_front() * self.wishdir.z;
      new_pos += self.camera.get_up()    * self.wishdir.y;

      self.pos += new_pos * dtime * self.speed;

      self.cam_keys(dtime);
      self.clamp_cam();
      return;
   #--
#--

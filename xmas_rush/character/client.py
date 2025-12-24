import engine;

from  .user_shared import *;
from  .player      import *;
from  .flycam      import *;

class client_t:
   def __init__(self, pos = engine.glm.vec3(0), rot = engine.glm.vec3(0)):
      #super().__init__();
      reg_client(self);

      rot = engine.glm.vec3(rot);
      pos = engine.glm.vec3(pos);

      self.player = player_t(pos, rot);
      self.flycam = flycam_t(pos, rot);

      self.mode = "flycam";

      self.player.set_paused(True);
      self.flycam.set_paused(False);

      self.flycam.pos = engine.glm.vec3(self.player.pos) + engine.glm.vec3(self.player.head.pos);
      self.flycam.camera.rot = engine.glm.vec3(self.player.camera.rot);
      self.flycam.camera.make_cur();

      crosshair = engine.actorui_t("ui/crosshair.png")
      crosshair.pos = engine.glm.vec2(400, 300)
      crosshair.size = engine.glm.vec2(32, 32)
      return;
   #--

   def switch_cam(self):
      if self.mode == "player":
         self.mode = "flycam";

         # The lock happened because we were pausing/unpausing in the middle of an actor's
         # delta, but that actor would still continue running its movement/physics for the
         # rest of the frame. That can leave AABBs/pos desynced and makes input feel frozen.
         # Fix: do the state switch here, and the controlled actors early-return if paused.

         self.flycam.pos = engine.glm.vec3(self.player.pos) + engine.glm.vec3(self.player.head.pos);
         self.flycam.rot = self.player.rot;
         self.flycam.camera.rot = engine.glm.vec3(self.player.camera.rot);

         self.player.set_paused(True);
         self.flycam.set_paused(False);
         self.flycam.camera.make_cur();
      else:
         self.mode = "player";

         self.player.pos = engine.glm.vec3(self.flycam.pos);
         self.player.rot = self.flycam.rot;
         self.player.camera.rot = engine.glm.vec3(self.flycam.camera.rot);

         self.player.aabb.from_pos_size(self.player.pos, self.player.size);
         #self.player.move_and_collide(engine.glm.vec3(0));
         self.player.pos = (self.player.aabb.min + self.player.aabb.max) * 0.5;

         self.flycam.set_paused(True);
         self.player.set_paused(False);
         self.player.camera.make_cur();
      #--
      return;
   #--
#--

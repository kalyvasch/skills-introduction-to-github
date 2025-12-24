import engine;

class weapon_t(engine.sprite2d_t):
   def __init__(self, player):
      super().__init__("ui/wep/glock.anim");
      self.centered = False
      self.flip_y = True
      self.margin = engine.glm.vec2(0, 0)

      self.p = False;

      self.camtarget  = 0;
      self.lasttarget = 0;

      self.rise = 0.010;

      engine.reg_sound("glock_fire", "sound/pistol_shot.mp3");
      engine.reg_sound("glock_load", "sound/pistol_reload.mp3");
      engine.reg_sound("empty"     , "sound/empty.mp3")

      self.maxammo = 9;
      self.ammo    = 9;

      return;
   #--

   def shoot(self):
      if self.ammo == 0:
         engine.play_sound("empty");
         return;
      #--

      self.end();
      self.play("fire");
      engine.play_sound("glock_fire");
      self.camtarget = self.lasttarget + self.rise;
      self.ammo -= 1;

      return;
   #--

   def reload(self):
      if self.sprite.playing or self.ammo == self.maxammo:
         return;
      #--

      self.play("reload");
      engine.play_sound("glock_load");
      self.ammo = self.maxammo;

      return;
   #--

   def delta(self, dtime):
      cam = engine.get_cur_camera()
      screen = cam.get_screensize()

      if engine.key_just_pressed("fire"):
         self.shoot();
      #--

      if engine.key_just_pressed("reload"):
         self.reload();
      #--

      self.lasttarget = engine.lerp(self.lasttarget, self.camtarget, dtime * 8.5);
      self.camtarget  = engine.lerp(self.camtarget, 0.0, dtime * 3);
      cam.rot.x      += self.lasttarget;

      self.pos = engine.glm.vec2(screen.x - self.size.x * 0.5 - self.margin.x,
                                 screen.y - self.size.y * 0.5 - self.margin.y);
      self.size = screen * 1.02; # sorry for the magic number, a frame from the spritesheet peeks into view by accident

      self.progress(dtime);
      return;
   #--
#--

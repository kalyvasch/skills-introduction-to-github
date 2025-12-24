import engine;
from ..globals import *;


def handle_switch_wish():
   global client;
   global sw;

   if engine.key_just_pressed("switch_cam"):
      client.switch_cam();
   #--

   return;
#--

def reg_client(c):
   global client;
   client = c;
   return;
#--

class user_t:
   u_fmouse = True;
   u_lastmx = 0;
   u_lastmy = 0;
   u_msense = 0.10;
   u_ksense = 1000.10;
   u_xof    = 0;
   u_yof    = 0;

   def __init__(self, pos, rot):
      super().__init__();
      self.pos = pos;
      self.rot = rot;
      self.camera = engine.camera3d_t();
      return;
   #--

   def clamp_cam(self):
      self.camera.rot.x = max(min(self.camera.rot.x, 89), -89);
      return;
   #--

   def handle_cam(self, new_xof, new_yof):
      user_t.u_yof = new_yof;
      user_t.u_xof = new_xof;

      self.rot.y        += user_t.u_xof * user_t.u_msense;
      self.camera.rot.x += user_t.u_yof * user_t.u_msense;
      self.clamp_cam();
      return;
   #--

   def cam_keys(self, dtime):
      cam_pitch = engine.key_pressed("cam_up")    - engine.key_pressed("cam_down");
      cam_yaw   = engine.key_pressed("cam_right") - engine.key_pressed("cam_left");

      if cam_pitch:
         y = cam_pitch * dtime * user_t.u_ksense;
         self.handle_cam(0, y);
      #--

      if cam_yaw:
         x = cam_yaw * dtime * user_t.u_ksense;
         self.handle_cam(x, 0);
      #--

      return;
   #--

   def mouse(self, x, y):
      if user_t.u_fmouse:
         user_t.u_fmouse = False;
         user_t.u_lastmx = x;
         user_t.u_lastmy = y;
      #--

      user_t.u_xof = x - user_t.u_lastmx;
      user_t.u_yof = user_t.u_lastmy - y;

      user_t.u_lastmx = x;
      user_t.u_lastmy = y;

      self.handle_cam(user_t.u_xof, user_t.u_yof);
   #--
#--

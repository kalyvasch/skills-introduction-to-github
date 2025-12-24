from .file     import *;
from playsound import playsound;
import threading;

soundlib = {};

def reg_sound(name, path):
   global soundlib;
   soundlib[name] = to_realpath(path);
   return;
#--

def get_soundlib():
   global soundlib;
   return soundlib;
#--

def play_sound(name):
   global soundlib;
   play_sound_path(soundlib.get(name));
   return;
#--

def sound_thread_func(path):
   try:
      playsound(path);
   #--
   except:
      pass; # eh
   #--
   return;
#--

def play_sound_path(path):
   thread = threading.Thread(target = sound_thread_func, args = [path]).start();
   return;
#--

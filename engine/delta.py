from time   import sleep, time;
from .actor import *;

frames  : int = 0;
max_fps : int;
fps     : int;

frame_sleep : float;

time_last  : float;
time_now   : float;

def reg_maxfps(fps : int):
	global max_fps;
	global frame_sleep;

	max_fps = fps;
	frame_sleep = 0.1 / fps;

	return;
#--

def get_maxfps():
	global max_fps;
	return max_fps;
#--

def init_delta():
	global time_last;
	time_last = time();
	return;
#--

def get_fps():
	global fps;
	return fps;
#--

def get_framecount():
	global frames;
	return frames;
#--

def get_delta():
	global time_last;
	global time_now;
	global frames;

	time_now = time();
	delta = time_now - time_last;

	frames += 1;
	time_last = time_now;

	return delta;
#--

def delta():
   scene_delta(get_delta());
   return;
#--

def cpu_relief():
	sleep(frame_sleep)
	return;
#--

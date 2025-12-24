from .error import *;

workdir : str = "";

def reg_workdir(_workdir : str):
	global workdir;
	workdir = _workdir;
	return;
#--

def to_realpath(path : str):
   global workdir;

   if path.startswith(":"):
      return "engine/" + path[1:];
   #--

   return workdir + path;
#--

class file_t:
	def __init__(self, path : str, mode : str = 'r'):
		newpath = to_realpath(path);

		self.file = open(newpath, mode);

		if not self.file:
			fault("Failed to open file at : " + path + " with mode : " + mode);
			return;
		#--

		return;
	#--

	def __del__(self):
		self.file.close();
		return;
	#--

	def get_internal(self):
		return self.file;
	#--

	def get_content(self):
		return self.file.read();
	#--

	def get_lines(self):
		return self.file.readlines();
	#--

	def get_name(self):
		return self.file.name;
	#--

	def get_open(self):
		return not self.file.closed;
	#--
#--

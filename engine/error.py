import traceback;
import sys;

def fault(message, code = 0):
   print("\n>>>>>>>  ", message, '\n');
   traceback.print_stack();
   sys.exit(code);
#--

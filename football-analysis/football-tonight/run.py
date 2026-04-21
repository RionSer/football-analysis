import subprocess
import sys

subprocess.Popen([sys.executable, "main.py"], 
              cwd=r"C:\Users\florent\Desktop\rioni\football-tonight",
              creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0)
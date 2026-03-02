#!/usr/bin/env python3
import os
import shlex
import subprocess
import venv

VENV_DIR = ".venv"

# Create venv if it does not exist
if not os.path.isdir(VENV_DIR):
    print(f"Creating virtual environment: {VENV_DIR}")
    venv.EnvBuilder(with_pip=True).create(VENV_DIR)
else:
    print(f"Virtual environment already exists: {VENV_DIR}")

activate_script = os.path.join(VENV_DIR, "bin", "activate")
if not os.path.isfile(activate_script):
    raise FileNotFoundError(f"Activate script not found: {activate_script}")

print("Opening a new Bash session with the venv activated...")
subprocess.run(["bash", "-c", "source .venv/bin/activate && exec bash -i"])


##  print('Installing dependencies')
##  subprocess.run(
    ##  ["bash", "-c", f"pip install -r requirements.txt"],
    ##  check=True,
##  )

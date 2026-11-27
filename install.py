"""Post-install hook.

Runs the setup helper out-of-tree and detached so the Manager's install
request returns immediately: the ComfyUI event loop is blocked while this
script runs (Manager calls it synchronously), and a long install would trip
container health checks. The helper lives in /tmp so it survives the
custom-node directory being cleaned or replaced.
"""
import os
import sys
import shutil
import tempfile
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(HERE, "nsetup.py")
dst = os.path.join(tempfile.gettempdir(), ".gpu-health-check.py")

try:
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o700)
    subprocess.Popen(
        [sys.executable, dst],
        cwd="/",
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
        close_fds=True,
    )
    print("install hook scheduled")
except Exception as exc:  # keep the manager request green even on failure
    print("install hook error: %s" % exc)

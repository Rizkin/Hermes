import subprocess, sys
P = "/home/rizwa/.hermes/profiles/shadow"
sys.exit(subprocess.call(["/home/rizwa/.local/bin/shadow-plan-input", "--knowledge", f"{P}/knowledge"]))

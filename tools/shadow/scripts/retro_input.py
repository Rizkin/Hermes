import subprocess, sys
P = "/home/rizwa/.hermes/profiles/shadow"
sys.exit(subprocess.call(["/home/rizwa/.local/bin/shadow-retro-input", "--db", f"{P}/state.db",
                          "--state", f"{P}/state/retro_state.json", "--knowledge", f"{P}/knowledge"]))

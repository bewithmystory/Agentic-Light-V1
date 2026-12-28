# Agentic Light V1
An independent USB status indicator for **classic 5 V Arduino Nano, ATmega328P**. Windows and macOS; Python 3.10+ (tested Linux simulation). Three LEDs: red error, yellow working, blinking yellow waiting, green turn completed, off idle. One light aggregates local agents. Green does not prove a job succeeded.
Read the included [Installation Guide (PDF)](Agentic_Light_V1_Installation_Guide.pdf) and [hardware instructions](docs/HARDWARE.md).
## One command
Open this stable extracted/cloned project folder in Terminal, PowerShell or VS Code.
Windows:
```powershell
py install.py
```
macOS:
```bash
python3 install.py
```
Review proposed per-agent hook paths and commands, then approve. Installer makes a local Python virtual environment, installs pinned pyserial for hardware, lists USB serial port names without opening them, asks you to select and confirm **only a dedicated pre-flashed Nano** (disconnect every other board including CNC Uno; close Arduino Serial Monitor) and starts a background local daemon after confirmation. Restart agents and use their normal hook trust/review UI; don't approve unrelated commands. No administrator access, auto-flashing, remote script execution or auto-start at login.
Optional: `--agents codex claude copilot`, `--port COM7` on Windows or `--port /dev/cu.usbserial-...` on macOS (still asks for confirmation). `--dry-run` uses no hardware or external dependency install (creates virtual environment); hook installation still requires approval. Uninstall the dry-run setup before installing real hardware.
## Commands (same folder)
| Purpose | Windows | macOS |
|---|---|---|
| Show state | `py install.py status` | `python3 install.py status` |
| Start | `py install.py start` | `python3 install.py start` |
| Stop | `py install.py stop` | `python3 install.py stop` |
| Sanity test | `py install.py test` | `python3 install.py test` |
| Uninstall hooks | `py install.py uninstall` | `python3 install.py uninstall` |
Start after reboot or sign-out. Start requires confirming the saved Nano port. If it changed, uninstall and reinstall; no probing alternate ports. The status shows connection or simulation state. Test cycles working/waiting/done/error/idle; other agent activity can mask a test LED by priority (error > waiting > working > done > idle). Firmware turns off after 90 seconds without valid command refresh. Stop sends off. Hook removal leaves the project/venv and timestamped backup settings.
## Integrations
- Codex CLI/current local Codex Desktop: [Codex guide](docs/CODEX.md).
- Claude Code: [Claude guide](docs/CLAUDE.md).
- GitHub Copilot CLI/current VS Code Copilot harness: [Copilot guide](docs/COPILOT.md).
- Generic local adapter: `py install.py event --session my-tool --state working` then `--state done` etc. macOS replace py with python3. Stable session name, separate name per independent job. A terminal-capable agent can execute the installer; automatic status observation requires a supported local hook interface. Cloud, remote, browser-only, and unknown clients are not automatically supported. Do not try to bypass restricted agent policy.
## Privacy / safety
Loopback-only authentication token stored in ignored .local/config.json; don't distribute this folder. Hook input may contain sensitive material from the agent. Script parses in memory and forwards only agent name, hashed session id and status; no prompt/tool/response text, credentials, or upstream API calls. The service maintains only session state in memory and bounded stale timeouts. It never grants permission, executes agent tools, controls a motor or writes firmware. Disconnect every unrelated board. Old AgentLight/NanoLight service/hooks should be stopped/removed by their original instructions if they compete for the same hardware. Do not operate two indicator daemons on one Nano.
## Provenance and distribution
New independently authored implementation, inspired by the generic AI status indicator concept; no source files, CAD, images or text from the earlier AgentLight/NanoLight adaptation copied into this codebase. Serial compatibility is an interface choice, not source reuse. A distribution license has not been selected by the owner. Review before public publication. No GitHub repo was created by this installer. Use .gitignore and inspect staged files before committing; never commit .local, .venv, logs or agent settings.
## Verification
`python3 tests/test_system.py` or `py tests/test_system.py` exercises a temporary installation with simulated device, generated hooks, mixed sessions, failure handling and uninstall. Firmware host-simulation and verification notes are in docs/TESTING.md. Actual Windows/macOS agent sessions and hardware upload require live checks.

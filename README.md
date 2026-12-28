# Agentic Light V1

**One physical light. Many coding agents.** A USB-powered status indicator for the classic Arduino Nano (ATmega328P). See when an AI agent is working, waiting for attention, finished, or has reported an error, without watching its window.

Repository: [Agentic Light V1 on GitHub](https://github.com/bewithmystory/Agentic-Light-V1)

[Installation guide (PDF)](Agentic_Light_V1_Installation_Guide.pdf) · [Hardware guide](docs/HARDWARE.md) · [Testing notes](docs/TESTING.md)

## Download and install

**No terminal, Git, separate Python or coding assistant required for the native setup.**

| Platform | Installer preview |
| --- | --- |
| Windows 64-bit | **[Download for Windows](https://github.com/bewithmystory/Agentic-Light-V1/actions/runs/52257575392/artifacts/18033254276)** |
| Mac Apple Silicon (M1/M2/M3 and newer) | **[Download for Mac ARM64](https://github.com/bewithmystory/Agentic-Light-V1/actions/runs/52253699332/artifacts/18033815674)** |
| Mac Intel | **[Download for Mac Intel](https://github.com/bewithmystory/Agentic-Light-V1/actions/runs/52257575392/artifacts/18034352072)** |

The links above are temporary GitHub build artifacts and require GitHub sign-in. Permanent downloads will be available on the [Releases page](https://github.com/bewithmystory/Agentic-Light-V1/releases) after publication of the installer preview. Windows and Intel Mac builds succeeded on the corrected source; the Apple Silicon link is from the earlier successful Mac build. Live device testing remains pending. Windows signing and Mac Developer ID notarization are not complete; do not disable OS protections.

1. Download the correct installer ZIP and extract it.
2. On Windows, open the Setup EXE. On Mac, mount the DMG and move the app into your personal Applications folder.
3. Connect only your dedicated, pre-flashed Arduino Nano; select supported agents and the actual USB port, then review and approve the proposed changes.
4. Test LEDs in the app and restart each local coding client.

Read the [Native installer guide](docs/NATIVE_INSTALLERS.md) for setup details. The installer never flashes the board. Source installation below is for developers and users who prefer a terminal.

## 1. What works in V1

| Client | Integration |
| --- | --- |
| OpenAI Codex CLI / local Codex Desktop | Lifecycle hooks |
| Claude Code | Lifecycle hooks |
| GitHub Copilot CLI / supported VS Code Copilot harness | Local user hooks |
| Other local coding agents | Installer instructions + documented generic event adapter |
| Browser, cloud-only or remote agents | Not automatically monitored; require an additional compatible event connector |

Windows and macOS are intended targets. The implementation has passed Linux simulation tests; real installation and hardware verification are required on each computer and agent version.

```text
Codex / Claude Code / Copilot
           |
      lifecycle hooks
           |
    local Python bridge
           |
        USB serial
           |
     Arduino Nano + LEDs
```

| LED | Meaning |
| --- | --- |
| Yellow | Working |
| Blinking yellow | Attention or a reported permission request |
| Green | Turn completed (not proof that the task succeeded) |
| Red | Reported failure |
| Off | No active reported state |

## 2. Before source installation (developer option)

- Git and Python **3.10 or later**, including pip and venv.
- The local coding client you want to monitor.
- A dedicated, pre-flashed **classic 5 V Arduino Nano (ATmega328P)** and a USB data cable.
- Disconnect all other Arduino boards, especially any CNC/GRBL controller. Close Arduino IDE Serial Monitor and any previous NanoLight bridge using that port.
- Use a stable project folder in your own home directory, not a temporary AI workspace, Downloads, Desktop, or a Documents folder that your terminal cannot read. Installed hooks contain absolute paths.
- If the repository is private, authenticate with a GitHub account that has been granted access. If public, no GitHub login is normally required just to clone it.

**The installer never uploads or overwrites firmware.** It does not need administrator privileges, Full Disk Access, or blanket agent trust.

## 3. Install using any coding assistant

Open your local coding assistant on your Windows or Mac computer and paste one of the following prompts. A terminal-capable assistant can install the software, but monitoring requires a supported local event interface.

### Codex

```text
Install Agentic Light V1 from https://github.com/bewithmystory/Agentic-Light-V1.git on my computer. Clone it into a stable, user-owned folder that my normal terminal can read. Review README.md, AGENTS.md, install.py and the hook code. Run the OS-appropriate installer with --agents codex. Pause for my approval of changes and dedicated Nano port confirmation. Never flash the board or bypass security. After setup, help me review Codex hooks, restart Codex, and verify the real LED.
```

### Claude Code

```text
Install Agentic Light V1 from https://github.com/bewithmystory/Agentic-Light-V1.git. Clone into a stable, user-owned folder. Review README.md and AGENTS.md, then run the documented installer with --agents claude. Pause for my approval and Nano port selection. Preserve current settings. Never flash firmware or bypass security. Restart Claude Code, review hooks, and help test the real LED.
```

### GitHub Copilot

```text
Install Agentic Light V1 from https://github.com/bewithmystory/Agentic-Light-V1.git. Clone into a stable, user-owned folder. Review README.md and AGENTS.md, then run the OS-appropriate installer with --agents copilot. Preserve existing settings, pause for my approvals and dedicated Nano port confirmation. Never flash firmware or alter security policy. Verify local Copilot CLI or supported VS Code Copilot harness hooks and test the LED.
```

### Any local coding agent / all supported integrations

```text
Install the project at https://github.com/bewithmystory/Agentic-Light-V1.git on this computer. First clone it, then read README.md and AGENTS.md. Use the documented Windows or macOS installer in a stable user-owned directory. Install all three supported local integrations if I approve. Confirm the dedicated pre-flashed Nano before any USB access. Preserve existing hooks and settings; never flash firmware or weaken permissions. If a sandbox blocks access, tell me which command to run myself in my normal terminal. Test the bridge and each supported client separately.
```

Approve only the expected project, dependency, user-hook, and USB-port actions. If the AI assistant has no terminal or USB access, use the manual procedure below.

## 4. Install manually

Choose **one** operating system below. Run commands one by one in your own normal terminal. If you already installed this project, see section 8 before cloning another copy. Do not move an installed folder because hook paths would break.

### Windows: PowerShell

```powershell
cd $HOME
git clone https://github.com/bewithmystory/Agentic-Light-V1.git
cd Agentic-Light-V1
py install.py
```

### macOS: Terminal

```bash
cd ~
git clone https://github.com/bewithmystory/Agentic-Light-V1.git
cd Agentic-Light-V1
python3 install.py
```

On Mac this creates the project at `~/Agentic-Light-V1`, separate from a protected Documents workspace. If the destination exists, do not overwrite it; inspect the existing folder and installation first.

If you downloaded a ZIP instead, extract it into a stable directory, open the folder containing `install.py`, and run only the installer command (the last line above).

### Choose which agents to connect

The default installer configures all three supported local integrations. Alternatively, select explicitly:

| Goal | Windows | macOS |
| --- | --- | --- |
| Codex only | `py install.py --agents codex` | `python3 install.py --agents codex` |
| Claude Code only | `py install.py --agents claude` | `python3 install.py --agents claude` |
| Copilot only | `py install.py --agents copilot` | `python3 install.py --agents copilot` |
| All three | `py install.py --agents codex claude copilot` | `python3 install.py --agents codex claude copilot` |

Select one option for your first install. To change agents after installation, review the uninstall instructions first.

### What happens next

1. Review the proposed hook paths and commands and approve the expected changes only.
2. A local Python virtual environment is created and the required serial package is installed.
3. The installer lists available USB serial ports. Identify the **dedicated Nano**. Windows may show `COM7`; macOS may show `/dev/cu.usbserial-xxxx`. These are examples, not universal values.
4. Enter the actual port and explicitly confirm it is the correct pre-flashed Nano. A CH340 chip alone does not identify a particular board.
5. Supported hooks are merged or added with backups. The installer asks again before starting the USB bridge.
6. Restart your coding clients. Review/trust only the exact Agentic Light hook commands using their normal approval UI.

The installer starts a user-level background process, not a system service. It does not auto-start on login by default.

## 5. Hardware and firmware

Only the classic Arduino Nano is supported by this hardware release. Normal users should already have the firmware uploaded. The source is included for a new or replacement Nano: [AgenticLight.ino](firmware/AgenticLight/AgenticLight.ino).

| LED | Nano pin | Connection |
| --- | --- | --- |
| Red | D4 | D4 → individual 1 kΩ resistor → LED anode |
| Yellow | D5 | D5 → individual 1 kΩ resistor → LED anode |
| Green | D6 | D6 → individual 1 kΩ resistor → LED anode |
| Common ground | GND | Connect all LED cathodes here |

Disconnect USB before wiring; use one resistor per LED, insulate connections, and leave D0/D1 free. USB provides power and communication. Do not connect a motor controller.

To manually flash a new Nano, open the .ino in Arduino IDE, select Arduino AVR Boards → Arduino Nano → ATmega328P and the correct port, then upload after verifying the board. Close the Serial Monitor before starting the bridge. The PC installer **does not** flash boards.

## 6. Review and verify the individual agents

- **Codex:** see [Codex guide](docs/CODEX.md). Review the exact commands in the client's hook review UI (or `/hooks` where available). Restart the client.
- **Claude Code:** see [Claude Code guide](docs/CLAUDE.md). Review installed settings/hooks and restart.
- **Copilot:** see [Copilot guide](docs/COPILOT.md). Use the supported local CLI or VS Code harness, review hooks and restart. Browser/cloud and older harnesses are not automatically monitored. Windows may require PowerShell 7.
- **Other agents:** use the local generic adapter only when the agent can emit events and has permission to call it. See section 9.

Ask each client to do a harmless task such as summarize this README. Observe **yellow while running**, then **green on completion** with the session left open. Test each client individually. A permission event will blink yellow only if the current client emits it. Do not provoke an unsafe action just to test the light.

## 7. Commands after installation

Run these inside the **same installed project folder**, not from another clone.

| Action | Windows | macOS |
| --- | --- | --- |
| Show status | `py install.py status` | `python3 install.py status` |
| Start bridge | `py install.py start` | `python3 install.py start` |
| Run LED test | `py install.py test` | `python3 install.py test` |
| Stop bridge | `py install.py stop` | `python3 install.py stop` |
| Uninstall own hooks | `py install.py uninstall` | `python3 install.py uninstall` |

Start asks you to confirm the saved Nano port. The test sends working, waiting, done, error and idle states; unrelated running sessions may override its LED by priority. Verify the physical LED, not merely a successful command or simulated state. A status of disconnected/connecting is not a hardware pass.

The bridge aggregates states with priority **error > waiting > working > done > idle**, and firmware switches off after 90 seconds without valid command refresh. Stop sends off. Start again after reboot or sign-out.

## 8. Troubleshooting and reinstalling

### macOS: Operation not permitted when opening install.py

This is a file-access problem if the error is:

```text
can't open file 'install.py': [Errno 1] Operation not permitted
```

It does **not** establish a USB or firmware problem. First, in your normal Mac Terminal, go to the cloned repository folder and run:

```bash
ls -l install.py
head -n 1 install.py
```

If the first command shows your file but the second says Operation not permitted, macOS is blocking reading file contents or the folder has another access restriction. Check System Settings → Privacy & Security → Files and Folders. If Terminal's Documents access is available and appropriate, approve only that folder access and reopen Terminal. See [Apple's file and folder access guide](https://support.apple.com/en-us/guide/mac-help/mchld5a35146/mac). Do not grant Full Disk Access, disable security, change ownership recursively, or use sudo to force this.

For a **fresh first installation**, prefer the user-owned home-folder path in section 4, rather than a protected Codex Documents workspace. If you previously installed hooks from the inaccessible path, **do not install a second copy over them**. First have the original installer uninstall its hooks from its original folder, using normal permission prompts. If that file cannot be accessed, have the coding assistant review the existing settings and backups and remove only the exact old Agentic Light V1 entries with your approval. Do not delete or replace unrelated hook files. Then install in the new stable path.

### Sandbox blocks USB or user settings

Do not weaken the agent's sandbox. Approve specific expected operations through the client's normal UI. If an agent cannot access USB, do the setup/start/test steps yourself in a normal terminal in the same installed folder, with the Nano connected and confirmed. If you cannot read the folder, solve the file access issue first.

### Other common issues

| Problem | What to check |
| --- | --- |
| Assistant says repository empty | Ask it to clone the actual GitHub URL first, not inspect an empty local workspace. |
| Private repo clone fails | Confirm collaborator access and GitHub authentication; never put tokens in commands or the repository. |
| Python or git command not found | Install the official prerequisite for your OS; reopen terminal. |
| Nano port missing | Try a data-capable USB cable, check OS device list/USB driver for your actual Nano, disconnect other boards. |
| Port busy | Close Serial Monitor and stop old indicator bridge processes before starting V1. |
| Hook or configuration collision | Do not force overwrite. Uninstall the original Agentic Light installation first; preserve unrelated configuration. |
| No LED / stale state | Check status, Nano connection and exact hook paths; restart clients, inspect `.local/daemon.log` locally. |
| No permission blink | The agent/version may not emit the event. Review supported hooks rather than forcing a permission request. |

For a **hardware-free simulation**, run the appropriate installer with `--dry-run` instead of real installation. It may still install approved hooks. Uninstall simulation before the real setup. Do not describe it as a physical test.

### Clean uninstall

Use the corresponding `install.py uninstall` command from section 7 in the original installation directory. Review and approve. It removes exactly its own recorded hook entries and keeps unrelated settings, backups, the project, and Python environment. Restart the agents afterward. If you change USB ports, uninstall and reinstall rather than choosing arbitrary devices.

## 9. Add another local AI agent

Generic lifecycle state updates can be sent through the existing bridge by an authorized local adapter. Use a stable session name for each independent job:

```bash
python3 install.py event --session my-tool --state working
python3 install.py event --session my-tool --state done
```

On Windows replace `python3` with `py`. Supported state names: `idle`, `working`, `waiting`, `done`, `error`. An arbitrary browser agent needs its own compatible connector; simply installing V1 does not make browser or remote status visible.

## 10. Privacy, verification and source

- The bridge listens only on localhost; a private authentication token is generated locally.
- Hooks forward minimal lifecycle status and hashed session identity, not prompt text, tool contents, model responses or credentials.
- The installer never grants permissions on your behalf, changes sandbox rules, uploads firmware or controls motors.
- Do not commit `.local/`, `.venv/`, logs, tokens or personal agent settings. Inspect Git history before making a repository public.
- Agentic Light V1 is an independently authored implementation inspired by the generic AI-status indicator concept. No prior upstream source files, CAD, images or text were copied into this codebase. The owner has not selected a redistribution license; public access alone does not grant a license.
- Project tests: `python3 tests/test_system.py` (Windows: `py tests/test_system.py`); simulated and source-level verification passed. Physical hardware and real Windows/macOS integration still need testing.

Official references: [Codex hooks](https://developers.openai.com/codex/hooks/) · [Claude Code hooks](https://code.claude.com/docs/en/hooks) · [Copilot hooks](https://docs.github.com/en/copilot/reference/hooks-reference) · [VS Code hooks](https://code.visualstudio.com/docs/agent-customization/hooks) · [Arduino software](https://www.arduino.cc/en/software/).

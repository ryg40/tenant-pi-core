# bash-mode

bash-mode leaves the agent its shell tool and image reads, and takes the other file and web tools away for the rest of the session. `/bash-mode on` starts it, `/bash-mode off` brings all tools back, and `/bash-mode` shows the state. A new session starts with bash-mode off.

It is a working mode, not a security boundary: the shell can still write each file.

| Harness | Off while on | Read tool while on | Where the switch lives |
| --- | --- | --- | --- |
| Pi | `edit`, `write`, `grep`, `find`, `ls` leave the active tool set. `off` restores the set of before `on` | `read` of an image file only | A custom entry `bash-mode` in the session. A reload or a resume keeps the switch |

An image file is a `.png`, `.jpg`, `.jpeg`, `.gif` or `.webp` file. The rule checks the file name, not the content. The skills, the subagents and the MCP tools stay. The refusal text tells the agent to use the shell tool.

## The script rule

While bash-mode is on, the agent also gets this rule:

- One command or a short pipe runs directly, and a one-time file edit stays inline.
- Work with a loop, a condition or parsing that can occur again goes into a Python script in `<XDG_DATA_HOME>/tenant-pi/scripts`, by default `~/.local/share/tenant-pi/scripts`. A relative `XDG_DATA_HOME` does not count.
- The agent lists the folder first and extends a script that fits. A new script has the name `<verb>_<object>.py`, a first docstring line that says what it does, and `argparse` arguments. It holds no project path and no secret value.

In Pi, the rule is a section of the system prompt while the switch is on, and the reply of `/bash-mode` names the folder.

The rule is text for the model. Nothing checks that the agent follows it, and bash-mode does not create the folder of the scripts. The skill [`bash-to-skills`](../skills/coordinator-skills/README.md) counts the use of these scripts and recommends which ones to make a skill or a tool.

Not verified: the rule in a live Pi session. The Pi handler ran with a stand-in for the Pi API.

# Turn DUMMIES on or off

With DUMMIES on, a coordinator session ends its replies with a short report for a junior developer: what was done, what failed, and your next actions. Routine steps can share one report. It also keeps a log of its sessions. A coordinator is the agent session that talks to you and starts other agents. DUMMIES is installed with the kit and is off by default.

`<clone>` is the folder of the kit repository. `<profile>` is the folder of your Pi profile. [DUMMIES reports and their switch](../../packages/tenantext/docs/dummies-reference.md) explains the report and the files.

## Turn DUMMIES on

Choose one way:

- **For an installed profile**, run the script of the skill. The switch counts for every Pi profile of your account. The autostart block goes only into the profile that you name:

  ```sh
  PI_CODING_AGENT_DIR=<profile> python3 <clone>/packages/tenantext/skills/coordinator-skills/dummies/scripts/state.py on --harness pi --autostart
  ```

- **At an install or an upgrade**, use `install.sh --dummies`, or answer yes to its question. For a profile that exists, first check [the conditions of an upgrade](optional-modules.md#before-an-upgrade). The installer runs the same script after the profile step.
- **Without the autostart block**, type `/skill:dummies on` in Pi. It is then on for every Pi profile, but a later session uses the report only after you start the skill by name, until you agree to the block that the skill offers.

`on --autostart` changes two files: the state file `~/.config/dummies-skill/state.json`, and the instruction file of the profile, which gets a marked block that each new coordinator session reads. A repeat install changes neither file.

## See the state

- Type `/skill:dummies status` in Pi.
- The completion report of the installer shows the line of `state.py status` and the file that got the block.
- The inventory and the installer screen show DUMMIES on for a profile only when the profile has the block and the state file says on for Pi. A profile without the block shows off, also when the switch is on for Pi. After the screen, a profile with DUMMIES on gets no DUMMIES question.

## Choose the short or the long report

The compact report is the default. Type `/skill:dummies format detailed` in Pi for more text, and `/skill:dummies format compact` to go back. The row `Dummies report format` of `/tenantext settings` does the same.

The choice counts for all your agent programs, from the next report on.

## Turn DUMMIES or its log off

Warning: `off` works for Pi as a whole. It turns Pi off for every profile and removes the block from every profile that got one.

Type `/skill:dummies off` in Pi, or run the script above with `off --harness pi`. The reports and new log entries end. The installer never turns DUMMIES off.

To keep the reports and stop only new entries in the session log `.local/DUMMIES.md`, for all your agent programs, type `/skill:dummies log off` or run `state.py log off`. `log on`, the default, starts them again.

## Share the log between computers

This is a trial, and it is off by default. `share.py` of the skill sends each new log entry of one project to a private Forgejo repository, and `page.py recent` then shows the entries of all computers of the project. The installer never turns it on. [The log document](../../packages/tenantext/skills/coordinator-skills/dummies/LOG.md#share-the-log-between-computers) names what you need and gives the steps, and [the privacy guide](privacy-herdr.md#dummies-log) says what is sent and stored.

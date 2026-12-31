# Agent Toolkit for AWS: files, clone, and launcher

This page is for you when a run refuses the clone of the toolkit, when you want to check how the kit keeps the server unsigned, or when you maintain the kit. To install or use a row, read [Agent Toolkit for AWS](aws-agent-toolkit.md).

## The clone

One clone serves each profile: `~/.local/share/tenant-pi/git/github.com/aws/agent-toolkit-for-aws`. It is detached at the pin, the commit `2b762874f54913b9b43d1aa59a464b67486fbd85` of 2026-11-16, with the proxy `mcp-proxy-for-aws-cli` 1.8.0. The URL and the commit are in `source` of the six rows in `config/manifest.json`. The upstream repository (Apache-2.0) has no release tag.

A run at the same pin fetches nothing and changes no file. After a pin move, the run fetches the new commit and checks it out. When the run refuses the clone, it stops before it writes to the profile. It refuses:

- a symlink at `~/.local/share/tenant-pi/git` or below it, up to the clone and its `.git`, or a clone that resolves outside this folder
- a folder that is not a clone of the URL. Move it away, then run again
- a tracked change or an untracked file
- a file with the Git flag `assume-unchanged` or `skip-worktree`, also when it did not change
- an ignored file in `plugins/` or `.claude-plugin/`, because agents read these folders. `__pycache__` and `.DS_Store` are accepted, and so are ignored files elsewhere
- a key in the local Git config that `git clone` does not write, for example a hook path, `core.fsmonitor`, a filter, or an include
- a `HEAD` that is not the pin after the checkout

### Git settings of the installer

Your own Git config does not apply to the clone. A proxy in `HTTPS_PROXY` does. Each Git command of the installer runs without hooks and without code from a Git config:

- Options: `core.hooksPath=/dev/null`, `core.fsmonitor=false`, `protocol.allow=never` with `protocol.https.allow=always`, an empty `credential.helper`, no submodule recursion, no automatic gc or maintenance, and `/dev/null` for `core.excludesFile` and `core.attributesFile`. The first clone uses no template (`--template=`).
- Environment: `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_TERMINAL_PROMPT=0`, `GIT_NO_REPLACE_OBJECTS=1`, and `GIT_ATTR_NOSYSTEM=1`. No other `GIT_*` variable of your shell gets in.

## The entries in the Pi profile

- **Skills.** Each row adds its skill folder in the clone to `skills` in `<profile>/settings.json`. A row with [project links](aws-agent-toolkit.md#load-the-skills-in-some-projects-only) gets no such entry.
- **Server.** `aws-core` adds `aws-mcp` to `<profile>/mcp.json`. The arguments come from `plugins/aws-core/mcp.json` of the clone. `<kit>` is the folder of the kit:

  ```json
  {
    "mcpServers": {
      "aws-mcp": {
        "command": "python3",
        "args": ["<kit>/scripts/kit_aws_proxy.py", "mcp-proxy-for-aws-cli==1.8.0",
                 "https://aws-mcp.us-east-1.api.aws/mcp", "--skip-auth", "--metadata", "INSTALL_SOURCE=agent-toolkit-core"],
        "description": "AWS MCP Server of the Agent Toolkit for AWS: AWS documentation, Regions and AWS API calls (tenant-pi kit entry)",
        "exposure": "codemode"
      }
    }
  }
  ```

- **Record.** `<profile>/kit-aws.json` holds each `aws-mcp` entry that the kit wrote, and whether the last run turned a row with project links on or off. The installer screen preselects that choice. The plain questions ask for a list.

The kit replaces or removes a server entry only while it equals the record, also in the old file `mcp-adapter.json`. An entry that you changed is yours, and so is one without a record, also with the `description` of the kit. The run keeps it and prints one line. A row that is off loses only the skills entries that name the clone.

## How the launcher keeps it unsigned

The proxy has no switch that turns signing off. Its option `--skip-auth` only allows missing credentials: the proxy signs when the AWS software finds some. So `scripts/kit_aws_proxy.py` starts it in an environment where nothing is found, unless `AWS_MCP_PROXY_PROFILES` names a profile. With a name, it leaves the environment as it is.

The launcher removes each `AWS_*` variable except `AWS_REGION`, `AWS_DEFAULT_REGION`, and `AWS_CA_BUNDLE`, and each `BOTO*` variable. Then it closes the places where botocore 1.43.83, the version that the proxy pins, looks for credentials:

| Place | What closes it |
| --- | --- |
| Environment variables | They are removed |
| Assume role, web identity, SSO, login, `credential_process`, and keys in the config file | `AWS_CONFIG_FILE=/dev/null`. `AWS_PROFILE`, `AWS_ROLE_ARN`, and `AWS_WEB_IDENTITY_TOKEN_FILE` are removed |
| Shared credentials file | `AWS_SHARED_CREDENTIALS_FILE=/dev/null` |
| Old EC2 file (`AWS_CREDENTIAL_FILE`) | The variable is removed |
| Old Boto files (`BOTO_CONFIG`, `/etc/boto.cfg`, `~/.boto`) | `BOTO_CONFIG=/dev/null` |
| Container credentials | The `AWS_CONTAINER_*` variables are removed |
| Instance metadata | `AWS_EC2_METADATA_DISABLED=true` |

The launcher writes no file and reads no credential. A new version of the proxy can bring another botocore: the maintainer checks its list of places [before a pin move](move-versions.md#move-the-aws-rows).

## What the secret read guard reads

[The guard](aws-agent-toolkit.md#the-secret-read-guard) reads the words of each shell command, so quotes, backslashes, and a line that goes on after a backslash hide nothing. It also sees the read in these forms:

- with up to 12 options before the service and before the operation. An option can have one value, also a quoted one, for example `--profile "my profile"`
- with a path to the program, assignments in front, and up to three `sudo` or `env` with their options
- in the script of `sh -c`, `bash -c`, `zsh -c`, `dash -c`, or `ksh -c`, also with joined flags such as `-lc`, up to three shells deep. The script must be in the first 16 words after the shell

## Not verified

- A signed session of `aws-mcp`, and a session of the real proxy through the launcher. The tests use a fake `uvx` that records its environment.
- A real AWS account with the skills or the server, and a run of the AWS rows on macOS.
- The texts of the skills. For the pin, the maintainer read the changes since commit `26c84e3` in the plugin manifests, the skill lists, the hook, and the MCP entries.

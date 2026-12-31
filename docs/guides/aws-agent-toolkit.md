# Agent Toolkit for AWS

The [Agent Toolkit for AWS](https://github.com/aws/agent-toolkit-for-aws) gives your agent AWS skills and the AWS MCP server `aws-mcp`. The kit has six modules for it, the AWS rows. They are off until you name them. This page says how to install, use, and turn off a row, and when AWS gets a request that is signed with your login.

**Your AWS login.** The kit writes no AWS profile, login, or account value. The server `aws-mcp` of the kit sends the questions and calls of the agent to AWS. They are unsigned, which means without your login, until you [name a profile for it](#signing). [An `aws-mcp` server of your own](#use-the-server-aws-mcp-in-pi) can sign without that. AWS commands are another way: when the agent runs one, the AWS CLI uses your login as always.

## Choose the rows

| Row | What your agent gets |
| --- | --- |
| `aws-core` | Skills for infrastructure as code, core services, databases, observability, messaging, the AWS SDKs, cost, and Well-Architected reviews. The server `aws-mcp` |
| `aws-agents` | Skills for AI agents with Amazon Bedrock AgentCore |
| `aws-data-analytics` | Skills for data lakes, AWS Glue, Athena, Amazon Redshift, OpenSearch, Amazon MSK, Flink, and Amazon MWAA |
| `aws-agents-for-devsecops` | Skills for AWS DevOps Agent and AWS Security Agent |
| `aws-startup-advisor` | Skills for a small architecture, a move from another cloud, Amazon Bedrock, and AWS Activate |
| `aws-emulator` | One skill: install, start, and connect AWS Emulator, and check whether a project works on it |

The first five are the plugins of the toolkit, and the other four of them need `aws-core`: `install.sh` refuses them without it. `aws-emulator` is a single skill that needs no other row. Pi gets only the skills of the plugins, not their MCP servers, hooks, or commands. With `aws-core`, it also gets the server `aws-mcp` of the kit.

## Install

You need:

- `git` on `PATH`, and access to GitHub for the first download. Without `git`, `install.sh` stops before it writes.
- [`uv`](https://docs.astral.sh/uv/) for `aws-core`. The server starts with its command `uvx`, which downloads the proxy from PyPI at the first start. Without `uvx`, the installer prints one line and goes on.
- For real AWS work, an AWS account, and an AWS profile or other credentials that you set up. The skill `signing-in-to-aws` describes it.

Warning: the skills guide the agent to run AWS commands with your AWS access. These commands can change resources and cost money.

Name each row that you want in `--with`, because `all` leaves the AWS rows out. This example makes the new profile `cloud`, which also becomes the default for `pi`. Do not name a profile `aws`: its start command would hide the AWS CLI. Replace `bash` with your shell.

```sh
./install.sh --new cloud --shell bash --with aws-core,aws-agents --yes
```

For a profile that you have, first do [the check before an upgrade](optional-modules.md#before-an-upgrade). Then use `--upgrade <name>` in place of `--new cloud`.

Warning: an upgrade turns off each AWS row of the kit that you leave out. Name every AWS row that you want to keep.

When the run keeps an entry of your own, it prints a `kept:` line. [Take over your own AWS entries](optional-modules.md#take-over-your-own-aws-entries) says what `--adopt-aws` replaces.

## Use the server aws-mcp in Pi

First look for the line `kept: <file> has your own aws-mcp entry` in the output. Your own server then stays. It can sign with any login that it finds, unless its `args` name `scripts/kit_aws_proxy.py` and its `env` sets no `AWS_MCP_PROXY_PROFILES`. So can one in the `.pi/mcp.json` of a project, which the run does not check.

Then start Pi and ask your question. The server has eight tools, for example `aws___search_documentation`, `aws___read_documentation`, `aws___list_regions`, and `aws___run_script`. The documentation search and the Region tools need no login.

### Signing

The kit starts its server through a launcher that hides your AWS login. [One of your own](#use-the-server-aws-mcp-in-pi) may not use it. [The reference](aws-agent-toolkit-reference.md#how-the-launcher-keeps-it-unsigned) says how. To let the server work in your account, name an AWS profile when you start the agent. Use a profile with read-only rights.

Warning: `AWS_MCP_PROXY_PROFILES` allows the server to sign its calls to AWS with your AWS access.

Replace `my-readonly-profile`, and `pi` when your profile has another start command:

```sh
AWS_MCP_PROXY_PROFILES=my-readonly-profile pi
```

In front of the command, the variable counts for this one start. After an `export`, it counts for each agent that you start from that shell. The first name is the default profile. Separate more names with spaces: a call can then choose one of them.

### Load the skills in some projects only

A row loads its skills in every project of the Pi profile. To limit a row to some repositories:

1. Turn on the module [`hermes`](memory-hermes.md), which loads skills for each project. It also keeps a record of your sessions on this computer, so read its page first.
2. Make a symbolic link for each skill folder that you want, in `<profile>/projects-memory/<repo>/skills/`. `<profile>` is the folder of your Pi profile, and `<repo>` is the name of the repository. The link points to a skill folder [in the clone of the toolkit](aws-agent-toolkit-reference.md#the-clone), for example `plugins/aws-core/skills/aws-cdk`. A link to a file, to a missing path, or to a folder outside this clone does not count.
3. Run the upgrade above again, with every AWS row that you want to keep. The run removes the general entry of the row, and prints a `kept:` line with the projects. It also names the skills for which a project has no link.

In Pi, the kit then loads the skills only in these repositories and their worktrees. Your own `skills` entry for another copy still loads them everywhere. The kit never makes, changes, or removes such a link.

## The secret read guard

The part [`command-rules`](core-components.md#command-rules) stops an agent command that reads a secret value from Secrets Manager with the AWS CLI: `aws secretsmanager` with `get-secret-value` or `batch-get-secret-value`. It works in each Pi profile, with or without an AWS row. Use the skill `aws-secrets-manager` for a reference that gets its value at run time.

Warning: the guard is no security border. It does not see an SDK call, a script file, `eval`, a command substitution (`$(...)`), or a variable that holds the command. It also misses a command after a leading redirection (`2>file aws ...`), in a group (`(...)` or `{ ...; }`), or after `command`. To keep a secret from the agent, use an AWS login without the right to read it.

[The reference](aws-agent-toolkit-reference.md#what-the-secret-read-guard-reads) lists the forms that it does see.

## Turn a row off or move the pin

1. Do [the check before an upgrade](optional-modules.md#before-an-upgrade).
2. Check the [project links](#load-the-skills-in-some-projects-only) of the rows that you keep. When step 3 leaves a row none, all its skills load in every project. `aws-core` contains `aws-emulator`, even without that row, and a link to this skill counts for both. To keep `aws-core` in some projects only, first link another of its skills.
3. Delete the links of the row that goes off. With `hermes`, its skills still load through them.
4. Run an upgrade with only the AWS rows that you want to keep. This example keeps only `aws-core` in the profile `cloud`. To turn all rows off, use `--with none`: your other modules stay.

   ```sh
   ./install.sh --upgrade cloud --shell bash --with aws-core --yes
   ```

On the screen, the plan shows `-remove` for the row. Without the screen, it has a line such as `aws-agents: off: removes the skills entry`. The run removes only what the kit wrote: the skills entries of the row, and with `aws-core` the server entry, when you did not change it. Your own entries, your project links, and the clone of the toolkit stay.

The pin is the version of the toolkit that the kit installs. An update of the kit moves it, and the next upgrade gets that version. Only the maintainer [moves the pin in the kit](move-versions.md#move-the-aws-rows).

## Test against AWS Emulator

AWS Emulator answers AWS calls on one host, for the test account `000000000000`. These steps point the AWS CLI and the SDKs of one shell at it, and away from your real account.

Warning: leave `AWS_MCP_PROXY_PROFILES` unset for this test. With it, the server `aws-mcp` of the kit can sign its calls to the real AWS endpoint with the emulator keys. Without it, the launcher removes the emulator variables, and this server stays unsigned. First switch off [a server of your own](#use-the-server-aws-mcp-in-pi) with `/mcp` in Pi. The server never calls the emulator, so use it only for the documentation search.

Warning: use a project without [approved AWS variables](project-secrets.md). The start command adds them after step 4, and the agent can then use your real login.

1. Copy the credentials file of the emulator to your computer, for example to `~/.aws/emulator.credentials`, with mode `600`. The emulator makes new keys at each start, so copy it again after a restart.
2. Write a config file, for example `~/.aws/emulator.config`. S3 needs path-style addresses:

   ```ini
   [default]
   region = us-east-1
   s3 =
       addressing_style = path
       signature_version = s3v4
   ```

3. In the shell of the test, in that project, unset your real login, then set the emulator variables. Replace `https://emulator.example.internal` with the address of your emulator, and the two file names when yours differ:

   ```sh
   unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN AWS_PROFILE AWS_MCP_PROXY_PROFILES
   export AWS_ENDPOINT_URL=https://emulator.example.internal
   export AWS_SHARED_CREDENTIALS_FILE="$HOME/.aws/emulator.credentials"
   export AWS_CONFIG_FILE="$HOME/.aws/emulator.config"
   export AWS_EC2_METADATA_DISABLED=true
   export AWS_DISABLE_HOST_PREFIX_INJECTION=true
   export AWS_REGION=us-east-1 AWS_DEFAULT_REGION=us-east-1
   ```

4. Check the account in the same shell. Go on only when the answer is `000000000000`:

   ```sh
   aws sts get-caller-identity --query Account --output text
   ```

5. Start the agent from that shell. First let it run only step 4. Go on only when the answer is the same. Then ask for one skill, and for one write and one read with the AWS CLI, for example a bucket, an object, and a list.

## More AWS guidance

[AWS Builder Center](https://builder.aws.com/) has articles and examples. [The reference](aws-agent-toolkit-reference.md) has the files, the launcher, and what was not verified.

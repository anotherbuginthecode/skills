# `init [slug|demo]`

Prepares the workspace so that client material can't be committed by accident, then optionally adds a project.

1. **Workspace.** Use the current folder unless the user named another. If it is not inside a git repository, ask whether to run `git init` there (recommended: the protections below rely on git). Run it only on a yes.
2. **Scripts and ignore rules.** Run `<skill>/scripts/init-workspace.sh <workspace>`. It copies the scripts into `.fde-journal/bin/`, adds the managed block to `.gitignore`, and creates `fde-journal.yaml` when missing. Show the user its output.
3. **Settings.** If `fde-journal.yaml` was just created, ask the user, in one message, for:
   - their name (optional, used only to address them in questions)
   - the market a reader might recognise a customer from (e.g. "the Italian enterprise market")
   - the role the case studies target (default: Forward Deployed Engineer)
   - the language of the case studies (default: English)
   Write the answers into `fde-journal.yaml`. Leave defaults for anything skipped. If the file already existed, leave it alone.
4. **Commit guard (optional).** If the workspace is a git repository and `status.sh` shows no hook yet, explain in two sentences: the hook blocks any commit that stages client material, or a case study that fails the redaction check. Ask whether to install it. Only on an explicit yes, run `.fde-journal/bin/install-hook.sh <workspace>`. If it reports an existing hook, show the user the line to add to it, and don't touch that hook.
5. **Project.**
   - `init demo`: run `<skill>/scripts/init-demo.sh <workspace>`. Then tell the user the demo is a fictional project with answers already filled in, and that they can run `analyze demo` then `write demo`.
   - `init <slug>`: run `.fde-journal/bin/init-project.sh <workspace> <slug>`. Then explain the two files to fill in:
     - `projects/<slug>/project.local.yaml`: local paths to the repos, proposal and annex (or copy them into `inputs/`), role phases and git identities.
     - `projects/<slug>/redact.txt`: every client name, person, codename, internal system and domain they can think of.

     If they led the team for part of the project, suggest exporting the PRs they reviewed or merged into `inputs/extras/` (titles only). For GitHub: `gh pr list --state merged --search "reviewed-by:<their-login>" --limit 500 --json number,title,mergedAt,author > inputs/extras/reviewed-prs.json`.
6. **Reply** with what was created and the next command (`analyze <slug>` once the files are filled in).

Running `init` again is safe: user files are never overwritten, and the tool copies in `.fde-journal/` are refreshed to this skill version.

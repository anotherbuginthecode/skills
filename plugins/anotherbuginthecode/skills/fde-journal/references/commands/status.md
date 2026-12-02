# `status`

1. If `<workspace>/.fde-journal/bin/status.sh` doesn't exist, say the workspace isn't initialised and propose `init` (or `init demo` to try the sample project). Stop.
2. Run `.fde-journal/bin/status.sh .` from the workspace. Show the project table as it is.
3. Summarize in two or three lines:
   - which project to work on next, and the exact command;
   - any `FAIL` line (missing `.gitignore` block: propose `init`);
   - any missing tool, and which documents it means will be skipped. Say what to install, but don't install it yourself.

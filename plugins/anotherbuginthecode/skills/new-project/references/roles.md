# Workflow configuration

Omit `workflow_skills` for the bundled plugin defaults in [default-skills.json](default-skills.json). A supplied object replaces both roles. Always include review. Omitting task_to_pr or setting enabled to false disables board delivery.

For a global installation add this property to the config.

```json
{
  "workflow_skills": {
    "review": {"name":"review","source":{"type":"global"}},
    "task_to_pr": {"enabled":true,"name":"task-to-pr","source":{"type":"global"}}
  }
}
```

Use local for already installed project skills. An npx source requires package. A marketplace source needs marketplace (owner/repo), marketplace_name and plugin. Confirm unfamiliar sources with the user. Skill names are unqualified. The generator adds the plugin prefix. Only choose workflow-compatible replacements supporting independent verdicts, revision checks and the board’s merge limits.

Optional top-level settings include visibility (private or public) and project_description for a longer AGENTS.md introduction.

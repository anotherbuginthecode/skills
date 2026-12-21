# Workflow configuration

Omit `workflow_skills` for the bundled plugin defaults in [default-skills.json](default-skills.json). A supplied object replaces both roles. Always include review. Omitting next_issue or setting enabled to false disables board delivery.

For a global installation add this property to the config.

```json
{
  "workflow_skills": {
    "review": {"name":"review","source":{"type":"global"}},
    "next_issue": {"enabled":true,"name":"next-issue","source":{"type":"global"}}
  }
}
```

Use local for already installed project skills. An npx source requires package. A marketplace source needs marketplace (owner/repo), marketplace_name and plugin. Confirm unfamiliar sources with the user. Skill names are unqualified. The generator adds the plugin prefix. Keep next-issue as the delivery command. Its provider must also supply investigate and verify under the same prefix. Custom reviewers must provide independent verdicts tied to the reviewed revisions.

Optional top-level settings include visibility (private or public) and project_description for a longer AGENTS.md introduction.

# dev-journal config

The config is a JSON file outside the skill, so the skill itself holds no
personal paths or preferences.

**Location:** `$DEV_JOURNAL_CONFIG` if set, otherwise
`dev-journal/config.json` inside the Claude config folder (`$CLAUDE_CONFIG_DIR`,
or `~/.claude`). Run `/dev-journal setup` to create it, or copy
`assets/config.example.json` there and edit it. Run `/dev-journal config` to
see what is active and what is wrong.

Every key is optional. Missing keys take the defaults below.

| Key | Default | Meaning |
| --- | --- | --- |
| `version` | `1` | Schema version |
| `destination` | `"chat"` | `notion`, `file`, or `chat`. `--to` overrides it for one run |
| `language` | `"auto"` | Language of the entry, such as `en` or `it`. `auto` uses the language of your prompts |
| `file.path` | `"~/dev-journal/"` | Used when `destination` is `file`. A folder (ending in `/`) gets one `<date>-<project>.md` per day. A `.md` file gets entries appended. Any other extension gets plain text |
| `notion.database_id` | `null` | Filled in by the skill after it finds or creates the database |
| `notion.data_source_id` | `null` | Filled in by the skill |
| `notion.url` | `null` | Link to an existing journal database. Used to find it when the ids are empty |
| `notion.parent_page` | `null` | Page to create the database under. Without it, the database is a private page |
| `content.enabled` | `true` | `false` skips the content ideas section |
| `content.profile_files` | `[]` | Markdown files that define your audiences, formats, themes, and privacy rules. See `assets/content-profile.example.md` |
| `content.instructions` | `""` | Free text on how to read the profile files, such as "formats are in section 10 of voice.md" |
| `retro_questions` | five defaults | Questions answered in one line each at the end of the entry |

Paths accept `~` and environment variables.

## Content profile

Without profile files, content ideas are still written, but without the
audience, format, and theme fields, and without the "Other ideas" filter.

The profile can be one file made from the template, or files you already keep
elsewhere, such as an editorial guide in a content repo. Use
`content.instructions` to say where in those files each piece lives.

## Example: existing content repo

```json
{
  "destination": "notion",
  "language": "en",
  "content": {
    "profile_files": [
      "~/content/AUDIENCE.md",
      "~/content/style-guide.md",
      "~/content/tags.md"
    ],
    "instructions": "Audiences are in AUDIENCE.md. Formats are the numbered list in the 'Formats' section of style-guide.md. Themes are the tags in tags.md."
  }
}
```

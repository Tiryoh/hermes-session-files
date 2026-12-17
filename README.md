# hermes-session-files

A [Hermes Agent](https://github.com/NousResearch/hermes-agent) plugin that saves generated files referenced in final replies under `$HERMES_HOME/session-files/<session-id>/`.

## Install from a local checkout

On Linux, run these commands in the repository root with Hermes Agent installed. Set `HERMES_HOME` to the target profile directory if not using the default profile.

```sh
dest="${HERMES_HOME:-$HOME/.hermes}/plugins/session-files"
mkdir -p "$(dirname "$dest")" && mkdir -m 700 "$dest" &&
  cp plugin.yaml __init__.py "$dest/" &&
  hermes plugins enable session-files --no-allow-tool-override
```

Follow any reload instructions printed by Hermes. To disable the plugin, run `hermes plugins disable session-files`. Saved files are not removed.

## How it works

1. `pre_llm_call` asks the agent to create standalone deliverables in `$HERMES_HOME/cache/scratch/outgoing-<session-id>/`.
2. `transform_llm_output` looks for standalone `MEDIA:/absolute/path` and `::preview{file="/absolute/path"}` lines in the final response.
3. The plugin copies matching files into the session directory and replaces their paths in the response. A second `chart.png` becomes `chart-2.png`.

## Storage and failure handling

The plugin runs locally in the Hermes process without making network requests. The configured model provider can see the staging directory path, including the session ID, in the prompt that Hermes builds. The plugin does not encrypt saved files.

Use a real directory for `HERMES_HOME`. If a component of the staging path is a symlink or the staging directory is unavailable, the plugin leaves the reply unchanged without archiving files.

If a copy fails, the reply keeps the original reference for that file and includes a warning. Other files can still be saved. A temporary reference can stop working after cleanup. Only regular files with one hard link are eligible. The destination filesystem must support hard links for atomic publication without overwriting existing files.

## Limits

- Tested on Linux with Hermes Agent 1.0.4 and Python 3.14. A minimum supported Hermes version has not been established. Windows is not supported.

- Only direct, non-hidden files in the staging directory qualify. The plugin does not scan attachments or follow symlinks. It relies on the agent to stage only new outputs; it cannot independently verify their origin.
- Use self-contained HTML. Relative assets are not copied. A reference in the reply is not a delivery receipt.
- Files are local, not embedded in chat history. Deleting a chat does not clean up its directory. Remove sensitive files manually when no longer needed.

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for checks and [LICENSE](LICENSE) for the MIT license.

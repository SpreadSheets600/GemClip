# gemclip

Terminal clipboard -> Gemini code generator.

## Features

* Watches your clipboard and accumulates unique snippets.
* Press a global hotkey (default `ctrl+alt+g`) to send everything to Gemini and print ONLY code.
* Extracts fenced code blocks from the model response; falls back to whole text.
* Clears clipboard and internal state after each generation so you can start fresh.

## Install

Download the latest .whl from the [releases](https://github.com/SpreadSheets600/gemclip/releases/).

On Windows:

```bash
set GEMINI_API_KEY=your_key_here
pip install --force-reinstall dist\gemclip-0.1.0-py3-none-any.whl
```

On Linux/Mac :

```bash
export GEMINI_API_KEY=your_key_here
sudo pip install --force-reinstall dist/gemclip-0.1.0-py3-none-any.whl
```

Note: `keyboard` might need root privileges / uinput access on Linux. If hotkey capture fails, run with sudo or that's why grant permissions.

## Usage

```bash
gemclip --hotkey ctrl+alt+g --language python
```

This starts the clipboard watcher and sets the hotkey to trigger code generation. You can change the hotkey and target language as needed.

Or you can run it without arguments to use defaults:

```bash
gemclip
```

Steps:

1. Copy text/code/requirements in any order; each unique clipboard snapshot is stored.
2. Hit the hotkey to trigger generation.
3. Generated code prints to terminal with no extra commentary.
4. Clipboard is cleared; continue copying for another round.

## Environment Variables

* `GEMINI_API_KEY` (required) – Your API key.
* `GEMCLIP_MODEL` (optional) – Override default model (`gemini-1.5-flash`).

## Security Notes

Anything you copy while gemclip runs could be sent to Gemini. Avoid copying secrets. The tool does not persist data to disk.

## Troubleshooting

* Hotkey not triggering: try different combo (`--hotkey ctrl+shift+g`) or run with sudo.
* Clipboard empty: ensure a GUI clipboard service is running.
* Model errors: verify API key and network connectivity.

## License

MIT (add a LICENSE file if distributing).

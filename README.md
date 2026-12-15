# LM Studio Chat for VS Code

[![Build](https://github.com/exclipsee/lmstudio-vscode-chat/actions/workflows/build.yml/badge.svg)](https://github.com/exclipsee/lmstudio-vscode-chat/actions/workflows/build.yml)
[![Latest release](https://img.shields.io/github/v/release/exclipsee/lmstudio-vscode-chat)](https://github.com/exclipsee/lmstudio-vscode-chat/releases/latest)
[![VS Code](https://img.shields.io/badge/VS%20Code-1.104%2B-007ACC?logo=visualstudiocode)](https://code.visualstudio.com/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Run local models from [LM Studio](https://lmstudio.ai/) inside VS Code's
built-in Chat and **Agent Mode**. No cloud model, no API bill: your prompts
and code stay on your machine.

<!-- Screenshot: add docs/model-picker.png showing LM Studio models in the
     chat model picker, then uncomment the line below.
![LM Studio models in the VS Code chat model picker](docs/model-picker.png)
-->

## Features

- **Models appear in VS Code's model picker.** Every model loaded in LM
  Studio shows up under **LM Studio**, discovered automatically from the
  server.
- **Agent Mode tool calling.** VS Code's workspace tools (read files, edit,
  run terminal commands) are passed to the model as OpenAI-style function
  calls, with VS Code's normal approval flow.
- **Zero dependencies.** A single JavaScript file, packaged by a small Python
  script. No `node_modules`, no build step.
- **Secure API keys.** If LM Studio's server authentication is on, the key is
  stored in VS Code Secret Storage, never in settings or the repository.
- **Connection check.** One command tells you whether LM Studio is reachable
  and which models are loaded.

## How it works

```mermaid
flowchart LR
    A["VS Code Chat<br/>and Agent Mode"] -- "messages + tools" --> B["LM Studio Chat<br/>extension"]
    B -- "POST /v1/chat/completions" --> C["LM Studio server<br/>localhost:1234"]
    C -- "text or tool calls" --> B
    B -- "response parts" --> A
    A -. "runs approved tools<br/>in your workspace" .-> A
```

The extension is a thin bridge. It registers a language model chat provider
with VS Code, translates VS Code chat messages and tool definitions into
LM Studio's OpenAI-compatible API, and translates the replies back. VS Code
itself runs the tools: the extension never reads workspace files or runs
commands on its own.

## Requirements

- Visual Studio Code 1.104 or newer, with Copilot Chat available.
- The Copilot **Bring Your Own Language Model Key** policy must be enabled.
- [LM Studio](https://lmstudio.ai/) with a model downloaded and loaded.
- A model that supports tool/function calling for Agent Mode (for example
  Qwen 2.5/3 Coder, Llama 3.1+, or Mistral instruct models).

## Install

### From a release

1. Download `lm-studio-chat.vsix` from the
   [latest release](https://github.com/exclipsee/lmstudio-vscode-chat/releases/latest).
2. Install it from VS Code's Extensions view using **Install from VSIX...**,
   or run:

   ```bash
   code --install-extension lm-studio-chat.vsix
   ```

### From source

```bash
git clone https://github.com/exclipsee/lmstudio-vscode-chat.git
cd lmstudio-vscode-chat
python3 scripts/package_extension.py
code --install-extension dist/lm-studio-chat.vsix
```

## Usage

1. In LM Studio, load a model and start the local server (**Developer** tab).
   The default OpenAI-compatible URL is `http://localhost:1234/v1`.
2. Reload VS Code.
3. Run **LM Studio: Check Server Connection** from the Command Palette to
   confirm the model is visible.
4. Open a new Chat conversation, pick a model under **LM Studio**, and switch
   to **Agent** mode to give it VS Code's workspace tools.

## Configuration

Open Settings and search for `LM Studio Chat`.

| Setting | Default | Description |
| --- | --- | --- |
| `lmStudioChat.baseUrl` | `http://localhost:1234/v1` | Base URL of the LM Studio OpenAI-compatible API. |
| `lmStudioChat.requestTimeout` | `120` | Seconds to wait for a response (1–600). |
| `lmStudioChat.temperature` | `0.7` | Sampling temperature (0–2). |
| `lmStudioChat.maxInputTokens` | `32768` | Context size reported to VS Code. Match it to the context length you load the model with. |
| `lmStudioChat.maxOutputTokens` | `8192` | Maximum tokens requested per reply. |

### Commands

| Command | What it does |
| --- | --- |
| **LM Studio: Check Server Connection** | Tests the server and lists loaded models. |
| **LM Studio: Set API Key** | Stores (or, if left blank, removes) the LM Studio API key in Secret Storage. |

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| No **LM Studio** group in the model picker | Check that the BYOK policy is enabled, reload VS Code, and run **Check Server Connection**. |
| `Could not connect to LM Studio` | Start the server in LM Studio and confirm `lmStudioChat.baseUrl` matches its address and port. |
| `HTTP 401` | Server authentication is enabled in LM Studio: run **LM Studio: Set API Key**. |
| Agent never calls tools, or returns invalid tool-call JSON | Use a model trained for function calling; small or base models often can't produce tool calls reliably. |
| Replies are cut off or the model forgets earlier messages | Raise the context length in LM Studio and set `maxInputTokens` to match. |
| `did not respond within 120 seconds` | Large models on modest hardware are slow: raise `requestTimeout`. |

The model you pick in VS Code Chat is only used in that chat. It doesn't
replace the model of an assistant session that is already running.

## Also in this repo

[`playground/`](playground/) holds standalone Python experiments, including an
animated terminal maze that's generated by depth-first search and solved by
breadth-first search.

## License

[MIT](LICENSE)

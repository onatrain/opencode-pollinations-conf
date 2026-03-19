# opencode-pollinations-conf

![Version](https://img.shields.io/badge/version-v1.0.0-green)
![Served by](https://img.shields.io/badge/Served%20by-POLLINATIONS-%238a2be2)
![For your](https://img.shields.io/badge/For%20your-OpenCode%20AI%20Agent-%23131010)
![License](https://img.shields.io/badge/license-MIT-%2397CA00)
![Python](https://img.shields.io/badge/python-3.9%2B-blue?logo=python)

## Overview

**opencode-pollinations-conf** is a project that provides a Python program capable of generating an `opencode.json` configuration file loaded with the text models from [Pollinations.ai](https://enter.pollinations.ai), to be used directly in **OpenCode**, the most widely used open source AI programming assistant by professionals.

The `generate_opencode_json.py` program provided by **opencode-pollinations-conf**  generates and keeps updated the configuration file `opencode.json` for [OpenCode](https://github.com/anomalyco/opencode),
by querying the Pollinations.ai API and applying rules defined in `skeleton.toml`.

**Project type:** Utility script (not a Python library)  
**Destination:** Public GitHub repository  

## Prerequisites

- Pollinations server API key obtained from [Enter Pollinations](https://enter.pollinations.ai)
- Python 3.9+ installed
- OpenCode Agent 1.2+ installed (TUI, Desktop, or web version)

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/onatrain/opencode-pollinations-conf.git
cd opencode-pollinations-conf

# 2. Create a Python virtual environment and install dependencies
python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Copy the example environment file and add your real API key
cp .env.example .env
# Edit .env and set POLLINATIONS_API_KEY to your actual key from Enter Pollinations
```

## Usage

```bash
# Ensure the virtual environment is activated
source .venv/bin/activate   # On Windows: .venv\Scripts\activate

# Run the generator
python generate_opencode_json.py
```

This will create (or recreate and **overwrite**) the file `.opencode/opencode.json` in the cloned repository directory.

## Project Composition

```
opencode-pollinations-conf/
├── .opencode/               # Generated directory (contains opencode.json)
│   └── opencode.json        # OpenCode configuration with Pollinations models
├── generate_opencode_json.py # Main script that builds opencode.json
├── skeleton.toml            # Template defining provider config and mapping rules
├── requirements.txt         # Python dependencies (requests, python-dotenv, tomli)
├── .env.example             # Template for environment variables (copy to .env)
├── VERSION                  # Current version number (e.g., 1.0.0)
├── CHANGELOG.md             # History of changes per release
├── LICENSE.md               # MIT license text
└── README.md                # This file
```

## Objective

The goal of this project is to **automatically create the Pollinations.ai provider configuration and register all its available models** so that OpenCode can seamlessly use them without manual setup. Whenever Pollinations.ai updates its model offerings, re-running the script will keep `opencode.json` up‑to‑date.

## Using the Generated Configuration

After running the script, the `.opencode/opencode.json` file contains the complete provider definition. To make OpenCode aware of it:

- **Local/project‑scope:** Keep the `.opencode` folder inside your development project directory. OpenCode will automatically pick it up when launched from that folder.
- **Global/user‑scope:** Copy the contents of `.opencode/opencode.json` into your global OpenCode configuration file (usually located at `~/.opencode/config.json` or similar, depending on your installation). Alternatively, you can symlink or merge the `provider.pollinations` section into your existing config.

## How the Program Works

1. **Loads the template** – Reads `skeleton.toml` to obtain:
   - Static provider details (name, npm package, base URL, headers).
   - Mapping rules that tell how to convert API fields into OpenCode model fields.
   - Variant definitions (e.g., for reasoning models).
   - Modality handling rules (when to omit the `modalities` section and how to build the model name).
2. **Fetches models** – Calls the Pollinations.ai REST endpoint `https://gen.pollinations.ai/text/models` with an Authorization header containing your API key.
3. **Transforms each model** – Applies the mapping rules:
   - Uses the `description` field (split on " - ") as the base name.
   - Appends non‑text modalities (e.g., `[image]`, `[audio, image]`) to the name when appropriate.
   - Omits the `modalities` block if both input and output are exactly `["text"]`.
   - Determines the `limit` section based on `context_length` using three predefined ranges.
   - Adds `variants.high` and `variants.low` for models where `reasoning: true`.
4. **Writes the result** – Serializes the assembled provider object to `.opencode/opencode.json` with proper indentation.

## skeleton.toml

The `skeleton.toml` file helps to configure the Opencode AI assistant to integrate with the Pollinations.ai service. It defines how the assistant communicates with Pollinations' API, including authentication via a secure token, and specifies how model information should be processed and displayed.

Key configuration aspects include:

- Provider Setup: Establishes connection to Pollinations.ai using an OpenAI-compatible interface at https://gen.pollinations.ai/v1, with authentication handled through a bearer token stored locally (1).  
- API Response Mapping: Defines how to interpret fields from Pollinations' API responses, mapping description, input/output modalities, and context length to internal Opencode fields for consistent handling.  
- Modality Handling: Configures how input/output modalities (like text, image, etc.) affect model representation, including default settings, naming conventions for non-text capabilities, and name formatting rules.  
- Context Limits: Sets output token limits based on the model's context length capacity, with three tiers: up to 128K context (16K output), 128K-400K context (32K output), and over 400K context (64K output), with rules to skip models lacking context information.  
- Reasoning Variants: Defines two reasoning modes (high and low) that adjust the model's reasoning effort, text verbosity, and summary generation when the reasoning capability is detected in a model.  

This configuration enables Opencode to dynamically adapt to various models available through Pollinations.ai while maintaining consistent behavior and user experience.  

(1) By default, the `skeleton.toml` file uses OpenCode configuration notation `{file:~/.secrets/pollinations-key}` to specify a file containing only the API key characters (only `sk-...` characters, without anymore) you need to create at the .secrets subdirectory under your home directory. You can override this at toml file level or generating the `.opencode/opencode.conf` file and overwriting the `provider.pollinations.options.headers` key value to your local file or key value directly.

## Alternative Project

There exists a Node.js package that provides Pollinations.ai connectivity as a plugin for OpenCode:

- **opencode-pollinations-plugin** – https://www.npmjs.com/package/opencode-pollinations-plugin

This npm‑based plugin can be installed directly into OpenCode’s plugin system. As project maintainers say: "Beyond text discussion, connecting your key 
gives OpenCode Agents access to our AI Media Tools powered by Pollinations models:"  
- Integrated Generative Tools
- Free Creator Bonus Tools
- Complete List of Terminal Commands
- The "Cost Guard" & the "Safety Net"
- Native Multilingual Support (i18n)

This plugin uses client-side public Pollinations API key.

## Licensing

This project is licensed under MIT License terms.
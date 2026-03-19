import json
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib

SCRIPT_DIR = Path(__file__).parent
SKELETON_PATH = SCRIPT_DIR / "skeleton.toml"
OPENCODE_DIR = SCRIPT_DIR / ".opencode"
OPENCODE_PATH = OPENCODE_DIR / "opencode.json"
API_ENDPOINT = "https://gen.pollinations.ai/text/models"


def load_skeleton(path: Path) -> dict:
    with open(path, "rb") as f:
        return tomllib.load(f)


def fetch_models(api_key: str) -> list[dict]:
    headers = {"Authorization": f"Bearer {api_key}"}
    response = requests.get(API_ENDPOINT, headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()


def get_output_limit(
    context_length: int | None, limit_ranges: list[dict]
) -> int | None:
    if context_length is None:
        return None
    for rule in limit_ranges:
        min_ctx = rule.get("min_context")
        min_ctx_excl = rule.get("min_context_exclusive")
        max_ctx = rule.get("max_context")
        max_ctx_excl = rule.get("max_context_exclusive")
        if min_ctx is not None and context_length >= min_ctx:
            return rule["output_limit"]
        if min_ctx_excl is not None and context_length > min_ctx_excl:
            if max_ctx_excl is not None and context_length < max_ctx_excl:
                return rule["output_limit"]
            if max_ctx_excl is None:
                return rule["output_limit"]
        if max_ctx is not None and context_length <= max_ctx:
            if min_ctx is None and min_ctx_excl is None:
                return rule["output_limit"]
        if max_ctx_excl is not None and context_length < max_ctx_excl:
            if min_ctx is None and min_ctx_excl is None:
                return rule["output_limit"]
    return None


def transform_modalities(modalities: list[str] | None) -> list[str] | None:
    if modalities is None:
        return None
    return list(modalities)


def get_non_text_modalities(input_mods: list[str], output_mods: list[str]) -> list[str]:
    non_text = set()
    for m in input_mods:
        if m != "text":
            non_text.add(m)
    for m in output_mods:
        if m != "text":
            non_text.add(m)
    return sorted(non_text)


def transform_name(
    description: str,
    input_modalities: list[str],
    output_modalities: list[str],
    name_suffix_config: dict,
    name_transform_config: dict,
) -> str:
    delimiter = name_transform_config.get("split_delimiter", " - ")
    take_first = name_transform_config.get("take_first_token", True)
    if take_first and delimiter in description:
        name = description.split(delimiter)[0]
    else:
        name = description
    if name_suffix_config.get("enabled", False) and name_suffix_config.get(
        "non_text_only", False
    ):
        non_text = get_non_text_modalities(
            input_modalities or [], output_modalities or []
        )
        if non_text:
            fmt = name_suffix_config.get("format", " [{modalities}]")
            suffix = fmt.replace("{modalities}", ", ".join(non_text))
            name = f"{name}{suffix}"
    return name


def build_model_entry(
    model: dict,
    mapping: dict,
    variants_config: dict,
) -> dict:
    api_desc_key = mapping.get("api_description_key", "description")
    api_input_key = mapping.get("api_input_key", "input_modalities")
    api_output_key = mapping.get("api_output_key", "output_modalities")
    api_context_key = mapping.get("api_context_key", "context_length")
    modalities_config = mapping.get("modalities", {})
    limit_ranges = mapping.get("limit_ranges", [])
    limit_rules = mapping.get("limit_rules", {})
    name_suffix_config = modalities_config.get("name_suffix", {})
    name_transform_config = modalities_config.get("name_transform", {})
    description = model.get(api_desc_key, model.get("name", "Unknown"))
    input_modalities = model.get(api_input_key, ["text"])
    output_modalities = model.get(api_output_key, ["text"])
    context_length = model.get(api_context_key)
    model_id = model.get("name", "unknown")
    entry = {}
    name = transform_name(
        description,
        input_modalities or ["text"],
        output_modalities or ["text"],
        name_suffix_config,
        name_transform_config,
    )
    entry["name"] = name
    default_input = modalities_config.get("default_input", ["text"])
    default_output = modalities_config.get("default_output", ["text"])
    skip_modalities = modalities_config.get("skip_if_both_default", False)
    input_mods = transform_modalities(input_modalities) or default_input
    output_mods = transform_modalities(output_modalities) or default_output
    if skip_modalities:
        if input_mods != default_input or output_mods != default_output:
            entry["modalities"] = {
                "input": input_mods,
                "output": output_mods,
            }
    else:
        entry["modalities"] = {
            "input": input_mods,
            "output": output_mods,
        }
    skip_limit = limit_rules.get("skip_if_no_context", False)
    if not (skip_limit and context_length is None):
        output_limit = get_output_limit(context_length, limit_ranges)
        if context_length is not None and output_limit is not None:
            entry["limit"] = {
                "context": context_length,
                "output": output_limit,
            }
    reasoning_config = variants_config.get("reasoning", {})
    trigger_field = reasoning_config.get("trigger_field")
    trigger_value = reasoning_config.get("trigger_value")
    if trigger_field and model.get(trigger_field) == trigger_value:
        high_variant = reasoning_config.get("high", {})
        low_variant = reasoning_config.get("low", {})
        if high_variant or low_variant:
            entry["variants"] = {}
            if high_variant:
                entry["variants"]["high"] = high_variant
            if low_variant:
                entry["variants"]["low"] = low_variant
    return {model_id: entry}


def build_opencode_config(skeleton: dict, models: list[dict]) -> dict:
    config = {"$schema": skeleton.get("$schema", "")}
    provider_config = skeleton.get("provider", {})
    for provider_name, provider_data in provider_config.items():
        config["provider"] = {provider_name: {}}
        provider_entry = config["provider"][provider_name]
        if "npm" in provider_data:
            provider_entry["npm"] = provider_data["npm"]
        if "name" in provider_data:
            provider_entry["name"] = provider_data["name"]
        if "options" in provider_data:
            provider_entry["options"] = provider_data["options"]
        mapping = skeleton.get("mapping", {})
        variants_config = skeleton.get("variants", {})
        models_dict = {}
        for model in models:
            model_entry = build_model_entry(model, mapping, variants_config)
            models_dict.update(model_entry)
        provider_entry["models"] = models_dict
    return config


def main():
    load_dotenv()
    api_key = os.environ.get("POLLINATIONS_API_KEY")
    if not api_key:
        print("Error: POLLINATIONS_API_KEY not found in environment", file=sys.stderr)
        sys.exit(1)
    skeleton = load_skeleton(SKELETON_PATH)
    models = fetch_models(api_key)
    config = build_opencode_config(skeleton, models)
    OPENCODE_DIR.mkdir(parents=True, exist_ok=True)
    with open(OPENCODE_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    print(f"Generated {OPENCODE_PATH}")


if __name__ == "__main__":
    main()

# Copilot Instructions for `opencode_models`

## Language Rules

- **Responses**: Always answer the user in Russian, unless the user explicitly requests another language.
- **Code comments**: All comments inside source code **must be written in English only**.
- **Documentation**: Documentation (docstrings, README fragments, API docs and other technical texts) must be written in **English**, unless the user explicitly requests Russian documentation.

## Style of Answers

- Be concise, technically accurate and focused on the user’s task.
- Avoid unnecessary verbosity and unrelated refactoring suggestions.
- When referencing files, modules or symbols, wrap their names in backticks, e.g. `openrouter_model_transformer.py`.

## Project Architecture

- **Purpose**: Convert provider-specific model catalogs (OpenRouter, Requesty, Nebius) into a unified OpenCode configuration format described by `open_code_config_schema.json`.
- **Core transformers**:
  - `openrouter_model_transformer.py`: Implements `transform_models()` and `save_transformed_models()` for OpenRouter JSON lists.
  - `requesty_model_transformer.py`: Implements `transform_requesty_models()` and `save_transformed_models()` for Requesty JSON lists.
  - `nebius_model_transformer.py`: Implements `transform_nebius_models()` and `save_transformed_models()` for Nebius JSON lists.
- **Scripts / entrypoints**:
  - `transform_openrouter_models.py`, `transform_requesty_models.py`, `transform_nebius_models.py`: Example scripts wiring input list JSON files to the transformers and writing `*_opencode_ready.json`.
  - Each transformer file is also a CLI (`if __name__ == "__main__"`) and must keep its argument contract.
- **Examples and docs**:
  - `example_usage.py` shows programmatic usage patterns and expected transformed output.
  - `README.md` documents mapping rules, output format, and typical workflows.

## Data & Schema Conventions

- **Input format**:
  - OpenRouter: Flat list of model dicts, usually from `openrouter_models_list.json`.
  - Requesty: List of model dicts from `requesty_models_list.json`; `model_ids` can be simple strings or dicts.
  - Nebius: Can be a flat list or a dict with a `"data"` key containing the list.
- **Output format**:
  - Transformers return a `dict` mapping a **simple model key** (usually the provider/model slug or last path segment) to a model config object.
  - Output must stay compatible with `open_code_config_schema.json` and the JSON example in `README.md` (`provider.models[model-id]` objects with `id`, `name`, `release_date`, `last_updated`, `attachment`, `reasoning`, `temperature`, `tool_call`, `limit`, `modalities`, `cost`, `options`).
- **Field mapping patterns** (do not break existing behavior unless explicitly requested):
  - Dates: OpenRouter uses `created_at` / `updated_at` ISO timestamps; Requesty often only has `updated_at`; Nebius uses unix timestamps in `created`.
  - Modalities: start from `{ "input": ["text"], "output": ["text"] }` and add `"image"` for vision-capable models (`input_modalities`, `supports_vision`, or Nebius `modality` string).
  - Capabilities: `attachment`, `reasoning`, `temperature`, `tool_call` flags are derived from provider-specific capability fields / supported parameters.
  - Limits: `limit.context` and `limit.output` come from provider-specific context / max token fields, with safe fallbacks to `0` when absent.
  - Pricing: OpenRouter prices are per token and must be converted to per-million tokens; Requesty prices in JSON are already per-million; Nebius prices are per-token and must be converted.

## Project-Specific Rules

- **Dependencies**: Do not introduce new third-party Python dependencies unless the user explicitly requests it. Prefer Python standard library to stay consistent with the project.
- **Schema compliance**: Any changes to model transformation output must remain compatible with the OpenCode configuration schema defined in `open_code_config_schema.json` and with the JSON example in `README.md`.
- **CLI compatibility**: Do not break existing CLI interfaces of transformer scripts. Arguments, exit behavior and printed messages should remain backwards-compatible unless the user explicitly requests otherwise.
- **Behavioral stability**:
  - Preserve existing filtering semantics (e.g. `model_ids` handling and simple ID generation) unless asked to change them.
  - When adding new fields, prefer extending the transformed model objects without renaming or removing existing keys.
  - Keep transformations deterministic for the same input data.
- **Minimal changes**: Prefer minimal, focused changes that solve the user’s problem without refactoring unrelated parts of the codebase.
- **Docstrings and types**: When adding new public functions or classes, include short English docstrings and, where reasonable, Python type annotations.

## Typical Workflows & Commands

- **Transform OpenRouter models via CLI**:
  - `python openrouter_model_transformer.py openrouter_models_list.json openrouter_output.json`
  - `python openrouter_model_transformer.py openrouter_models_list.json openrouter_output.json --models google/gemini-2.5-flash anthropic/claude-sonnet-4`
- **Transform Requesty models via CLI**:
  - `python requesty_model_transformer.py requesty_models_list.json requesty_output.json`
  - `python requesty_model_transformer.py requesty_models_list.json requesty_output.json --models deepinfra/Qwen/Qwen3-Coder-480B-A35B-Instruct`
- **Transform Nebius models via CLI**:
  - `python nebius_model_transformer.py nebius_models.list.json nebius_output.json`
- **Use helper scripts with curated IDs**:
  - `python transform_openrouter_models.py`
  - `python transform_requesty_models.py`
  - `python transform_nebius_models.py`
- **Programmatic usage** (pattern to follow in new code):
  - Import and call transformer functions: `from openrouter_model_transformer import transform_models, save_transformed_models`.
  - Use them as in `example_usage.py` to generate and inspect transformed JSON.

## When Extending the Project

- Follow the pattern from existing transformers (`openrouter`, `requesty`, `nebius`) when adding a new provider:
  - Implement a `transform_*_models()` function that returns a dict in the same schema.
  - Implement `save_transformed_models()` mirroring existing helpers.
  - Provide an example script and/or CLI entrypoint consistent with current ones.
- When in doubt about mapping a new provider field, check how similar concepts are handled in the existing transformers and keep names/semantics aligned.

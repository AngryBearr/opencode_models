import json
from datetime import datetime
import re


def transform_nebius_models(input_json_path, model_ids=None):
    """Transform models from Nebius format to custom output format.

    Args:
        input_json_path (str): Path to the input JSON file containing Nebius models.
        model_ids (list, optional): List of model IDs to include. If None, all models are included.

    Returns:
        dict: Transformed models in the desired output format.
    """
    with open(input_json_path, "r", encoding="utf-8") as f:
        input_data = json.load(f)

    # Support both plain list and {"data": [...]} wrapper, like OpenRouter
    if isinstance(input_data, dict):
        models = input_data.get("data", [])
    else:
        models = input_data

    # Filter models if model_ids is provided (match by id)
    if model_ids:
        models = [model for model in models if model.get("id") in model_ids]

    output = {}

    for model in models:
        if not isinstance(model, dict):
            continue

        original_id = model.get("id")
        if not original_id:
            continue

        simple_id = original_id

        full_name = model.get("name", "")
        base_name = re.sub(r"^.*?:\s*", "", full_name)
        name = f"NB_{base_name}" if base_name else ""

        # created is unix timestamp in examples; fall back to empty string on errors
        created_date = ""
        created_value = model.get("created")
        if created_value is not None:
            try:
                created_date = datetime.utcfromtimestamp(int(created_value)).strftime("%Y-%m-%d")
            except (TypeError, ValueError, OSError):
                created_date = ""

        # Nebius list does not expose updated_at; use created_date for both
        updated_date = created_date

        architecture = model.get("architecture", {})
        modality = architecture.get("modality", "")

        # Base modalities
        modalities = {
            "input": ["text"],
            "output": ["text"],
        }

        # Vision and image-generation capabilities
        if "text+image->text" in modality or "image->text" in modality:
            if "image" not in modalities["input"]:
                modalities["input"].append("image")

        # For pure image generation models, treat text prompt input and image output
        if "text->image" in modality:
            if "image" not in modalities["output"]:
                modalities["output"].append("image")

        # Guard/embedding models still mapped into same schema; keep text I/O

        context_length = model.get("context_length") or 0

        pricing = model.get("pricing") or {}
        cost: dict = {}
        if pricing:
            # Nebius pricing is already per-token; convert to per-million like OpenRouter
            prompt_price = float(pricing.get("prompt", "0") or 0)
            completion_price = float(pricing.get("completion", "0") or 0)
            cost["input"] = round(prompt_price * 1_000_000, 6)
            cost["output"] = round(completion_price * 1_000_000, 6)

            image_price = pricing.get("image")
            if image_price is not None:
                try:
                    cost["image"] = round(float(image_price) * 1_000_000, 6)
                except (TypeError, ValueError):
                    pass

        supported_features = model.get("supported_features") or []
        supported_sampling = model.get("supported_sampling_parameters") or []

        transformed_model = {
            "id": original_id,
            "name": name,
            "release_date": created_date,
            "last_updated": updated_date,
            "attachment": "text+image->text" in modality or "image->text" in modality,
            "reasoning": "reasoning" in supported_features,
            "temperature": "temperature" in supported_sampling,
            "tool_call": "tools" in supported_features,
            "limit": {
                "context": context_length,
                "output": 0,
            },
            "modalities": modalities,
            "options": {},
        }

        if cost:
            transformed_model["cost"] = cost

        output[simple_id] = transformed_model

    return output


def save_transformed_models(output_data, output_path):
    """Save transformed models to a JSON file."""
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)
    print(f"Transformed models saved to {output_path}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Transform Nebius models to custom format")
    parser.add_argument("input_file", help="Path to input JSON file with Nebius models")
    parser.add_argument("output_file", help="Path to save output JSON file")
    parser.add_argument("--models", nargs="+", help="List of model IDs to include (optional)")

    args = parser.parse_args()

    transformed_models = transform_nebius_models(args.input_file, args.models)
    save_transformed_models(transformed_models, args.output_file)

import json
from nebius_model_transformer import transform_nebius_models, save_transformed_models


# Path to your Nebius models list JSON file
input_file = "./nebius_models.list.json"

# Path for the output file
output_file = "./nebius_models_opencode_ready.json"

# Example model IDs to include (you can modify this list).
# Leave as None to include all models.
model_ids = []


def main() -> None:
    """Transform selected Nebius models into OpenCode-ready config."""
    transformed_models = transform_nebius_models(input_file, model_ids)
    save_transformed_models(transformed_models, output_file)

    print(f"Successfully transformed {len(transformed_models)} models")
    print(f"Output saved to {output_file}")

    if transformed_models:
        print("\nTransformed models:")
        print(json.dumps(transformed_models, indent=2))


if __name__ == "__main__":
    main()

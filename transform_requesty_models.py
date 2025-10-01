import json
from requesty_model_transformer import transform_requesty_models, save_transformed_models

# Path to your Requesty models list JSON file
input_file = "./requesty_models_list.json"

# Path for the output file
output_file = "./requesty_models_opencode_ready.json"

# Example model IDs to include (you can modify this list)
# Leave as None to include all models
model_ids = [
    {'provider': 'deepinfra', 'model': 'Qwen/Qwen3-Coder-480B-A35B-Instruct'},
    {'provider': 'coding', 'model': 'gemini-2.5-pro'},
    {'provider': 'coding', 'model': 'gemini-2.5-flash'},
    {'provider': 'x-ai', 'model': 'grok-code-fast-1'},
    {'provider': 'mistral', 'model': 'devstral-medium-2507'},
    {'provider': 'mistral', 'model': 'mistral-medium-latest'},
    {'provider': 'openai', 'model': 'gpt-5-mini'},
    {'provider': 'novita', 'model':'moonshotai/kimi-k2-instruct'},
    {'provider': 'moonshot', 'model':'kimi-k2-0711-preview'},
    {'provider': 'deepinfra', 'model':'zai-org/GLM-4.5'},
    {'provider': 'deepinfra', 'model':'zai-org/GLM-4.5-Air'}
]

# Transform models
transformed_models = transform_requesty_models(input_file, model_ids)

# Save transformed models
save_transformed_models(transformed_models, output_file)

print(f"Successfully transformed {len(transformed_models)} models")
print(f"Output saved to {output_file}")

# Print transformed models (if any)
if transformed_models:
    print("\nTransformed models:")
    print(json.dumps(transformed_models, indent=2))

import json
from openrouter_model_transformer import transform_models, save_transformed_models

# Path to your OpenRouter models list JSON file
input_file = "./openrouter_models_list.json"

# Path for the output file
output_file = "./openrouter_models_opencode_ready.json"

# Example model IDs to include (you can modify this list)
# Leave as None to include all models
model_ids = [
    'z-ai/glm-4.5',
    'x-ai/grok-code-fast-1',
    'openai/gpt-5',
    'openai/gpt-5-mini',
    'qwen/qwen3-coder',
    'qwen/qwen3-coder:free',
    'moonshotai/kimi-k2',
    'moonshotai/kimi-k2:free',
    'google/gemini-2.5-pro',
    'google/gemini-2.5-flash',
    'mistralai/mistral-medium-3.1'
]

# Transform models
transformed_models = transform_models(input_file, model_ids)

# Save transformed models
save_transformed_models(transformed_models, output_file)

print(f"Successfully transformed {len(transformed_models)} models")
print(f"Output saved to {output_file}")

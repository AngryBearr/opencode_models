import json
from datetime import datetime
import re

def transform_models(input_json_path, model_ids=None):
    """
    Transform models from OpenRouter API format to custom output format.
    
    Args:
        input_json_path (str): Path to the input JSON file containing OpenRouter API models
        model_ids (list, optional): List of model IDs to include. If None, all models are included.
        
    Returns:
        dict: Transformed models in the desired output format
    """
    # Load input JSON
    with open(input_json_path, 'r', encoding='utf-8') as f:
        input_data = json.load(f)

    # Extract models from input data (support both list and {"data": [...]})
    # New OpenRouter dump format always wraps models in a top-level "data" key,
    # but we keep backward compatibility with the old plain list format.
    if isinstance(input_data, dict):
        models = input_data.get('data', []) or input_data.get('models', [])
    else:
        models = input_data
    
    # Filter models if model_ids is provided
    if model_ids:
        models = [
            model
            for model in models
            if (model.get('id') or model.get('slug')) in model_ids
        ]
    
    # Transform models
    output = {}
    for model in models:
        # Skip invalid or empty entries
        if not isinstance(model, dict):
            continue

        # Extract model ID (prefer new "id", fallback to legacy "slug")
        original_id = model.get('id') or model.get('slug', '')
        if not original_id:
            continue

        # Use full provider/model id as dictionary key
        simple_id = original_id

        # Extract base name (remove provider prefix like "OpenAI: ")
        full_name = model.get('name', '')
        base_name = re.sub(r'^.*?:\s*', '', full_name)
        # Append OpenRouter marker
        name = f"OR_{base_name}" if base_name else ''

        # Determine feature support based on supported parameters
        # New OpenRouter list uses top-level supported_parameters and pricing,
        # but we keep the endpoint fallback for compatibility with older dumps.
        endpoint = model.get('endpoint', {})
        supported_params = (
            model.get('supported_parameters')
            or endpoint.get('supported_parameters')
            or []
        )

        # Extract creation date (support both ISO string and unix timestamp)
        created_date = ''
        created_timestamp = model.get('created_at')
        if created_timestamp:
            try:
                created_date = datetime.fromisoformat(created_timestamp).strftime('%Y-%m-%d')
            except ValueError:
                created_date = ''
        if not created_date:
            created_unix = model.get('created')
            if created_unix:
                try:
                    created_date = datetime.utcfromtimestamp(created_unix).strftime('%Y-%m-%d')
                except (TypeError, ValueError, OSError):
                    created_date = ''

        # Extract last update date (fallback to creation date if missing)
        updated_date = created_date
        updated_timestamp = model.get('updated_at')
        if updated_timestamp:
            try:
                updated_date = datetime.fromisoformat(updated_timestamp).strftime('%Y-%m-%d')
            except ValueError:
                updated_date = updated_date

        # Determine modalities based on input_modalities (if provided)
        # In the new format, modalities live under architecture.input_modalities.
        # We still support the old top-level/input_endpoint form as a fallback.
        architecture = model.get('architecture') or {}
        input_modalities = (
            architecture.get('input_modalities')
            or model.get('input_modalities')
            or endpoint.get('input_modalities')
            or []
        )

        modalities = {
            "input": ["text"],
            "output": ["text"],
        }

        if "image" in input_modalities or "file" in input_modalities:
            modalities["input"].append("image")
        
        # Build the transformed model according to the new schema
        transformed_model = {
            "id": original_id,
            "name": name,
            "release_date": created_date,
            "last_updated": updated_date,
            "attachment": "file" in input_modalities,
            "reasoning": "reasoning" in supported_params,
            "temperature": "temperature" in supported_params,
            "tool_call": "tools" in supported_params,
            "limit": {
                "context": (
                    endpoint.get('model', {}).get('context_length')
                    or model.get('context_length')
                    or model.get('top_provider', {}).get('context_length')
                    or 0
                ),
                "output": (
                    model.get('max_completion_tokens')
                    or model.get('top_provider', {}).get('max_completion_tokens')
                    or endpoint.get('max_completion_tokens')
                    or 0
                )
            },
            "modalities": modalities
        }
        
        # Add cost information if available (convert to per million tokens)
        # New list keeps pricing at the top level; we keep the endpoint
        # fallback for older dumps.
        pricing = model.get('pricing') or endpoint.get('pricing') or {}
        if pricing:
            # Convert per-token pricing to per-million tokens
            transformed_model["cost"] = {
                "input": round(float(pricing.get("prompt", "0")) * 1000000, 6),
                "output": round(float(pricing.get("completion", "0")) * 1000000, 6)
            }
            
            # Add cache costs if available
            if "input_cache_read" in pricing:
                transformed_model["cost"]["cache_read"] = round(float(pricing.get("input_cache_read", "0")) * 1000000, 6)
            
            if "input_cache_write" in pricing:
                transformed_model["cost"]["cache_write"] = round(float(pricing.get("input_cache_write", "0")) * 1000000, 6)
        
        # Add options field as an empty object (can be populated with additional parameters if needed)
        transformed_model["options"] = {}
        
        # Add to output dictionary
        output[simple_id] = transformed_model
    
    return output

def save_transformed_models(output_data, output_path):
    """
    Save transformed models to a JSON file.
    
    Args:
        output_data (dict): Transformed models
        output_path (str): Path to save the output JSON file
    """
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2)
    print(f"Transformed models saved to {output_path}")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Transform OpenRouter API models to custom format')
    parser.add_argument('input_file', help='Path to input JSON file with OpenRouter API models')
    parser.add_argument('output_file', help='Path to save output JSON file')
    parser.add_argument('--models', nargs='+', help='List of model IDs to include (optional)')
    
    args = parser.parse_args()
    
    # Transform models
    transformed_models = transform_models(args.input_file, args.models)
    
    # Save to output file
    save_transformed_models(transformed_models, args.output_file)

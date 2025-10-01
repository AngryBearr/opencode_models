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
    
    # Extract models from input data
    models = input_data
    
    # Filter models if model_ids is provided
    if model_ids:
        models = [model for model in models if model.get('slug') in model_ids]
        print(models)
    
    # Transform models
    output = {}
    for model in models:
        # Extract model ID
        original_id = model.get('slug', '')
        # Get simple ID for the output dictionary key (remove provider prefix)
        simple_id = original_id.split('/')[-1] if '/' in original_id else original_id
        
        # Extract name (remove provider prefix)
        full_name = model.get('name', '')
        name = re.sub(r'^.*?: ', '', full_name)
        
        # Determine feature support based on supported parameters
        supported_params = model.get('endpoint', {}).get('supported_parameters', [])
        
        # Extract creation date 
        created_timestamp = model.get('created_at', '')
        created_date = datetime.fromisoformat(created_timestamp).strftime('%Y-%m-%d')
        
        # Extract last update date 
        updated_timestamp = model.get('updated_at', '')
        updated_date = datetime.fromisoformat(updated_timestamp).strftime('%Y-%m-%d')
        
        # Determine modalities based on architecture
        modalities = {
            "input": ["text"],
            "output": ["text"]
        }
        
        # Add image input if model supports it
        if "file" in model.get('input_modalities', []):
            modalities["input"].append("image")
        
        # Build the transformed model according to the new schema
        transformed_model = {
            "id": original_id,
            "name": name,
            "release_date": created_date,
            "last_updated": updated_date,
            "attachment": "file" in model.get('input_modalities', []),
            "reasoning": "reasoning" in supported_params,
            "temperature": "temperature" in supported_params,
            "tool_call": "tools" in supported_params,
            "limit": {
                "context": model.get('endpoint', {}).get('model', {}).get('context_length', 0) or model.get('context_length', 0),
                "output": model.get('endpoint', {}).get('max_completion_tokens', 0) or 0
            },
            "modalities": modalities
        }
        
        # Add cost information if available (convert to per million tokens)
        pricing = model.get('endpoint', {}).get('pricing', {})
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

import json
from datetime import datetime
import re

def transform_requesty_models(input_json_path, model_ids=None):
    """
    Transform models from Requesty format to custom output format.
    
    Args:
        input_json_path (str): Path to the input JSON file containing Requesty models
        model_ids (list, optional): List of model IDs to include. If None, all models are included.
        
    Returns:
        dict: Transformed models in the desired output format
    """
    # Load input JSON
    with open(input_json_path, 'r', encoding='utf-8') as f:
        models = json.load(f)
    
    # Filter models if model_ids is provided
    if model_ids:
        # Handle both old format (list of strings) and new format (list of dicts with provider and model)
        if isinstance(model_ids[0], dict):
            # New format: list of dicts with 'provider' and 'model' keys
            models = [model for model in models if any(
                model.get('provider') == model_id.get('provider') and 
                model.get('model') == model_id.get('model')
                for model_id in model_ids
            )]
        else:
            # Old format: list of model names only
            models = [model for model in models if model.get('model') in model_ids]
    
    # Transform models
    output = {}
    
    # First pass: identify duplicate model names
    model_names = [model.get('model', '') for model in models]
    duplicate_names = set([name for name in model_names if model_names.count(name) > 1])
    
    for model in models:
        # Extract provider and model
        provider = model.get('provider', '')
        model_name = model.get('model', '')
        
        # Create combined ID (provider/model)
        model_id = f"{provider}/{model_name}"
        
        simple_id = model_id  # Use provider/model for duplicates
        
        # Extract creation/update date
        updated_at = model.get('updated_at', '')
        updated_date = updated_at.split('T')[0] if updated_at else datetime.now().strftime('%Y-%m-%d')
        
        # For release date, we'll use the same as updated date since Requesty doesn't have a separate field
        release_date = updated_date
        
        # Determine modalities based on capabilities
        modalities = {
            "input": ["text"],
            "output": ["text"]
        }
        
        # Add image input if model supports vision
        if model.get('supports_vision', False):
            modalities["input"].append("image")
        
        # Build the transformed model according to the schema
        transformed_model = {
            "id": model_id,
            "name": f"RQ_{model_name}",
            "release_date": release_date,
            "last_updated": updated_date,
            "attachment": model.get('supports_vision', False),
            "reasoning": model.get('supports_reasoning', False),
            "temperature": True,  # Assuming all models support temperature
            "tool_call": model.get('supports_computer_use', False),
            "limit": {
                "context": model.get('context_window', 0),
                "output": model.get('max_output_tokens', 0) or 0
            },
            "modalities": modalities
        }
        
        # Add cost information (prices are already per million tokens)
        transformed_model["cost"] = {
            "input": float(model.get('input_tokens_price_per_million', '0')),
            "output": float(model.get('output_tokens_price_per_million', '0'))
        }
        
        # Add cache costs if available
        if model.get('supports_caching', False):
            if 'cached_tokens_price_per_million' in model:
                transformed_model["cost"]["cache_read"] = float(model.get('cached_tokens_price_per_million', '0'))
            
            if 'caching_tokens_price_per_million' in model:
                transformed_model["cost"]["cache_write"] = float(model.get('caching_tokens_price_per_million', '0'))
        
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
    
    parser = argparse.ArgumentParser(description='Transform Requesty models to custom format')
    parser.add_argument('input_file', help='Path to input JSON file with Requesty models')
    parser.add_argument('output_file', help='Path to save output JSON file')
    parser.add_argument('--models', nargs='+', help='List of model IDs to include (optional)')
    
    args = parser.parse_args()
    
    # Transform models
    transformed_models = transform_requesty_models(args.input_file, args.models)
    
    # Save to output file
    save_transformed_models(transformed_models, args.output_file)

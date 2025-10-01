import json
from model_transformer import transform_models, save_transformed_models

# Example usage
if __name__ == "__main__":
    # Create a sample input file with the provided examples
    sample_input = {
        "data": [
            {
                "id": "google/gemini-2.5-flash",
                "canonical_slug": "google/gemini-2.5-flash",
                "hugging_face_id": "",
                "name": "Google: Gemini 2.5 Flash",
                "created": 1750172488,
                "description": "Gemini 2.5 Flash is Google's state-of-the-art workhorse model...",
                "context_length": 1048576,
                "architecture": {
                    "modality": "text+image->text",
                    "input_modalities": [
                        "file",
                        "image",
                        "text"
                    ],
                    "output_modalities": [
                        "text"
                    ],
                    "tokenizer": "Gemini",
                    "instruct_type": None
                },
                "pricing": {
                    "prompt": "0.0000003",
                    "completion": "0.0000025",
                    "request": "0",
                    "image": "0.001238",
                    "web_search": "0",
                    "internal_reasoning": "0",
                    "input_cache_read": "0.000000075",
                    "input_cache_write": "0.0000003833"
                },
                "top_provider": {
                    "context_length": 1048576,
                    "max_completion_tokens": 65535,
                    "is_moderated": False
                },
                "per_request_limits": None,
                "supported_parameters": [
                    "max_tokens",
                    "temperature",
                    "top_p",
                    "tools",
                    "tool_choice",
                    "reasoning",
                    "include_reasoning",
                    "structured_outputs",
                    "response_format",
                    "stop"
                ]
            },
            {
                "id": "anthropic/claude-sonnet-4",
                "canonical_slug": "anthropic/claude-4-sonnet-20250522",
                "hugging_face_id": "",
                "name": "Anthropic: Claude Sonnet 4",
                "created": 1747930371,
                "description": "Claude Sonnet 4 significantly enhances the capabilities...",
                "context_length": 200000,
                "architecture": {
                    "modality": "text+image->text",
                    "input_modalities": [
                        "image",
                        "text"
                    ],
                    "output_modalities": [
                        "text"
                    ],
                    "tokenizer": "Claude",
                    "instruct_type": None
                },
                "pricing": {
                    "prompt": "0.000003",
                    "completion": "0.000015",
                    "request": "0",
                    "image": "0.0048",
                    "web_search": "0",
                    "internal_reasoning": "0",
                    "input_cache_read": "0.0000003",
                    "input_cache_write": "0.00000375"
                },
                "top_provider": {
                    "context_length": 200000,
                    "max_completion_tokens": 64000,
                    "is_moderated": False
                },
                "per_request_limits": None,
                "supported_parameters": [
                    "max_tokens",
                    "temperature",
                    "stop",
                    "reasoning",
                    "include_reasoning",
                    "tools",
                    "tool_choice",
                    "top_p",
                    "top_k"
                ]
            }
        ]
    }

    # Save sample input to a file
    with open('sample_input.json', 'w', encoding='utf-8') as f:
        json.dump(sample_input, f, indent=2)

    # Transform models
    transformed_models = transform_models('sample_input.json')
    
    # Save transformed models
    save_transformed_models(transformed_models, 'transformed_models.json')
    
    # Print the transformed models
    print(json.dumps(transformed_models, indent=2))
    
    # Example with specific model IDs
    specific_models = transform_models('sample_input.json', 
                                      ['google/gemini-2.5-flash'])
    print("\nOnly specific model:")
    print(json.dumps(specific_models, indent=2))

#!/usr/bin/env python3
"""
Hugging Face Model Inference Script
Uses the Hugging Face Router API to perform inference with Llama models.
"""

import os
import sys
import requests
from typing import Optional, List, Dict, Any


API_URL = "https://router.huggingface.co/v1/chat/completions"
DEFAULT_MODEL = "meta-llama/Llama-3.2-1B-Instruct:novita"


def get_headers() -> Dict[str, str]:
    """Get API headers with authentication token."""
    token = os.environ.get('HF_TOKEN')
    if not token:
        raise ValueError(
            "HF_TOKEN environment variable is not set. "
            "Please set it with: export HF_TOKEN='your_token_here'"
        )
    return {"Authorization": f"Bearer {token}"}


def query(
    messages: List[Dict[str, str]],
    model: str = DEFAULT_MODEL,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Query the Hugging Face API with a list of messages.
    
    Args:
        messages: List of message dictionaries with 'role' and 'content' keys
        model: Model identifier (default: meta-llama/Llama-3.2-1B-Instruct:novita)
        temperature: Sampling temperature (optional)
        max_tokens: Maximum tokens to generate (optional)
        **kwargs: Additional parameters to pass to the API
    
    Returns:
        API response as a dictionary
    """
    headers = get_headers()
    
    payload = {
        "messages": messages,
        "model": model,
    }
    
    if temperature is not None:
        payload["temperature"] = temperature
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens
    
    # Add any additional parameters
    payload.update(kwargs)
    
    try:
        response = requests.post(API_URL, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error making API request: {e}", file=sys.stderr)
        if hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}", file=sys.stderr)
        raise


def inference(
    prompt: str,
    model: str = DEFAULT_MODEL,
    system_prompt: Optional[str] = None,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
    **kwargs
) -> str:
    """
    Perform inference with a single prompt.
    
    Args:
        prompt: User prompt/question
        model: Model identifier
        system_prompt: Optional system prompt
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate
        **kwargs: Additional API parameters
    
    Returns:
        Generated response text
    """
    messages = []
    
    if system_prompt:
        messages.append({
            "role": "system",
            "content": system_prompt
        })
    
    messages.append({
        "role": "user",
        "content": prompt
    })
    
    response = query(messages, model, temperature, max_tokens, **kwargs)
    
    try:
        return response["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as e:
        print(f"Error parsing response: {e}", file=sys.stderr)
        print(f"Full response: {response}", file=sys.stderr)
        raise


def main():
    """Main function for command-line usage."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Perform inference with Hugging Face Llama models"
    )
    parser.add_argument(
        "prompt",
        nargs="?",
        help="User prompt/question (if not provided, will read from stdin)"
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Model identifier (default: {DEFAULT_MODEL})"
    )
    parser.add_argument(
        "--system-prompt",
        help="Optional system prompt"
    )
    parser.add_argument(
        "--temperature",
        type=float,
        help="Sampling temperature"
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        help="Maximum tokens to generate"
    )
    parser.add_argument(
        "--raw",
        action="store_true",
        help="Print raw JSON response instead of just the content"
    )
    
    args = parser.parse_args()
    
    # Get prompt from argument or stdin
    if args.prompt:
        prompt = args.prompt
    else:
        prompt = sys.stdin.read().strip()
        if not prompt:
            print("Error: No prompt provided", file=sys.stderr)
            sys.exit(1)
    
    try:
        if args.raw:
            # Return full response
            messages = []
            if args.system_prompt:
                messages.append({"role": "system", "content": args.system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = query(
                messages,
                model=args.model,
                temperature=args.temperature,
                max_tokens=args.max_tokens
            )
            import json
            print(json.dumps(response, indent=2))
        else:
            # Return just the content
            response = inference(
                prompt,
                model=args.model,
                system_prompt=args.system_prompt,
                temperature=args.temperature,
                max_tokens=args.max_tokens
            )
            print(response)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()


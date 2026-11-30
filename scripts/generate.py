#!/usr/bin/env python3
"""Generate one PNG through a configurable OpenAI-compatible image endpoint."""
import argparse
import base64
import binascii
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prompt-file', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--record-file', type=Path)
    parser.add_argument('--model', default=os.environ.get('IMAGE_MODEL', 'gpt-image-2.6'))
    parser.add_argument('--base-url', default=os.environ.get('OPENAI_BASE_URL', 'https://api.openai.com/v1'))
    parser.add_argument('--quality', default='high')
    parser.add_argument('--size', default='1536x1024')
    args = parser.parse_args()

    key = os.environ.get('OPENAI_API_KEY')
    if not key:
        parser.error('Set OPENAI_API_KEY in the environment before generating.')
    if args.out.suffix.lower() != '.png':
        parser.error('--out must end in .png')
    if args.out.exists() or (args.record_file and args.record_file.exists()):
        parser.error('Output or record already exists. Choose a new path.')
    if args.record_file and args.out.resolve() == args.record_file.resolve():
        parser.error('Output and record must have different paths.')
    try:
        prompt = args.prompt_file.read_text(encoding='utf-8').strip()
    except (OSError, UnicodeError) as exc:
        parser.error(f'Cannot read prompt file: {exc}')
    if not prompt:
        parser.error('Prompt file is empty.')

    payload = {'model': args.model, 'prompt': prompt, 'n': 1,
               'quality': args.quality, 'size': args.size, 'output_format': 'png'}
    request = urllib.request.Request(
        args.base_url.rstrip('/') + '/images/generations',
        data=json.dumps(payload, ensure_ascii=False).encode('utf-8'),
        headers={'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'},
        method='POST',
    )
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            result = json.load(response)
        encoded = result['data'][0]['b64_json']
        image = base64.b64decode(encoded, validate=True)
        if not image.startswith(b'\x89PNG\r\n\x1a\n'):
            raise ValueError('The service did not return a PNG image.')
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open('xb') as output:
            output.write(image)
        if args.record_file:
            args.record_file.parent.mkdir(parents=True, exist_ok=True)
            record = {'created_at_utc': datetime.now(timezone.utc).isoformat(),
                      'base_url': args.base_url, 'model': args.model, 'prompt': prompt,
                      'size': args.size, 'quality': args.quality,
                      'image_path': str(args.out), 'context': {}}
            with args.record_file.open('x', encoding='utf-8') as output:
                json.dump(record, output, ensure_ascii=False, indent=2)
        print(f'Image saved: {args.out}')
        if args.record_file:
            print(f'Record saved: {args.record_file}')
    except urllib.error.HTTPError as exc:
        print(f'Image service returned HTTP {exc.code}. Check the model and service configuration.', file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, KeyError, IndexError,
            TypeError, binascii.Error) as exc:
        print(f'Generation failed: {exc}', file=sys.stderr)
        if args.out.exists():
            print(f'An image may already have been saved at {args.out}; inspect it before retrying.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())

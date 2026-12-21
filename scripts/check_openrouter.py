"""Check the connected JARVIS account. Only --chat submits a free model request."""
import argparse
import os
from decimal import Decimal

import httpx
from dotenv import load_dotenv
from openai import OpenAI, APIConnectionError, APIStatusError

from bridge.runtime import ROOT
from extensions.engines.adaptive_ram import configured_model, openrouter_base_url, OPENROUTER_PRICES
from extensions.engines.model_router import credential


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chat', action='store_true', help='Send one capped free model test request')
    options = parser.parse_args()
    load_dotenv(ROOT / '.env.local')
    load_dotenv(ROOT / '.env')
    key = credential('openrouter')
    if not key:
        raise SystemExit('No credential. Run python -m scripts.configure_openrouter')
    os.environ['OPENROUTER_API_KEY'] = key
    url = openrouter_base_url()
    if not url:
        raise SystemExit('OpenRouter free-only configuration required')
    model = configured_model('openrouter')
    with httpx.Client(base_url=url, timeout=20, headers={'Authorization': 'Bearer ' + key}) as client:
        if not options.chat:
            reply = client.get('credits')
            if reply.status_code == 200:
                data = reply.json()['data']
                print('Account balance USD', Decimal(str(data['total_credits'])) - Decimal(str(data['total_usage'])))
            else:
                reply = client.get('key')
                reply.raise_for_status()
                limit = reply.json()['data']['limit_remaining']
                print('Key remaining limit USD', limit if limit is not None else 'no key cap', '(account balance unavailable)')
        catalog = client.get('models')
        catalog.raise_for_status()
        models = {entry['id']: entry for entry in catalog.json()['data']}
        if model not in models:
            raise SystemExit('Configured free model unavailable in the live catalog')
        if not options.chat:
            print('Free-only model available:', model)
            return
    with OpenAI(api_key=os.environ['OPENROUTER_API_KEY'], base_url=url, max_retries=0, timeout=45) as ai:
        answer = ai.chat.completions.create(model=model, max_tokens=300,
            extra_body={'provider':{'max_price':OPENROUTER_PRICES}},
            messages=[{'role':'user','content':'Reply in one line with exactly: JARVIS is online.'}])
        print('Model', answer.model, 'USD', getattr(answer.usage, 'cost', None))
        print('One-line reply received:', bool((answer.choices[0].message.content or '').strip()))


if __name__ == '__main__':
    try:
        main()
    except (APIStatusError, httpx.HTTPStatusError) as exc:
        response = exc.response
        try:
            error = response.json()['error']
            meta = error.get('metadata') or {}
            message = meta.get('remedy_hint') or error.get('remedy_hint') or error.get('message')
            print(response.status_code, meta.get('limit_source'), str(message).replace(os.environ['OPENROUTER_API_KEY'], '[hidden]'))
        except (ValueError, KeyError, AttributeError, TypeError):
            print('HTTP', response.status_code)
        raise SystemExit(1) from None
    except (APIConnectionError, httpx.RequestError):
        raise SystemExit('OpenRouter connection failed') from None

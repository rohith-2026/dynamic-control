"""Curated 100-entry Ollama catalogue; presence/eligibility always comes from live host data.

Catalogue rows are suggestions, not claims that weights are installed. No model is
downloaded automatically. The Ollama library is the source for current families;
verify a tag with `ollama show <tag>` before choosing to download it.
"""
import re

CATALOG = (
    ('qwen3.5',('0.8b','2b','4b','9b','27b','35b','122b')),
    ('qwen3',('0.6b','1.7b','4b','8b','14b','30b','32b','235b')),
    ('qwen2.5-coder',('0.5b','1.5b','3b','7b')),
    ('deepseek-coder-v2',('lite','16b','236b')),
    ('codellama',('7b','13b','34b','70b')),
    ('llama3.2-vision',('11b','90b')),
    ('qwen2.5',('0.5b','1.5b','3b','7b','14b','32b','72b')),
    ('qwen2.5-coder-instruct',('0.5b',)),
    ('qwen2.5-math',('1.5b','7b','72b')),
    ('qwen2.5vl',('3b','7b','32b','72b')),
    ('llama3.2',('1b','3b')),
    ('llama3.1',('8b','70b','405b')),
    ('llama3',('8b','70b')),
    ('gemma3',('270m','1b','4b','12b','27b')),
    ('gemma3n',('e2b','e4b')),
    ('gemma2',('2b','9b','27b')),
    ('gemma4',('e2b','e4b','12b','26b')),
    ('phi4',('14b','mini','reasoning')),
    ('phi3',('3.8b','14b')),
    ('mistral',('7b','nemo','small')),
    ('ministral',('3b','8b','14b')),
    ('deepseek-r1',('1.5b','7b','8b','14b','32b','70b')),
    ('gpt-oss',('20b','120b')),
    ('smollm2',('135m','360m','1.7b')),
    ('granite3.3',('2b','8b')),
    ('starcoder2',('3b','7b','15b')),
    ('command-r',('35b','plus')),
    ('exaone3.5',('2.4b','7.8b','32b')),
    ('olmo-3',('7b','32b')),
    ('nemotron-mini',('4b','8b')),
)

assert sum(len(sizes) for _,sizes in CATALOG)==100


def estimate_ram_gib(tag):
    """Conservative approximate admission floor; exact KV/cache needs vary by tag/context."""
    match=re.search(r'(\d+(?:\.\d+)?)\s*(b|m)\b',tag.lower())
    if not match: return 4.0
    params=float(match.group(1))/(1000 if match.group(2)=='m' else 1)
    return round(max(1.0,params*0.8+0.9),1)


def models():
    return [dict(id=f'ollama/{family}:{size}',engine='ollama',model=f'{family}:{size}',device='CPU',
                 catalog_only=True,minimum_available_gib=estimate_ram_gib(size),
                 memory_requirement_kind='approximate 4-bit admission floor; actual quantization/context vary',
                 installed=False,enabled=False,parameter_count=size,quantization=None,
                 context_capacity=None,output_cap=256,download_automatic=False,
                 source='https://ollama.com/library/'+family)
            for family,sizes in CATALOG for size in sizes]

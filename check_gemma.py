# Check that the local Ollama API can answer with the Gemma
from gemma_client import chat, parse_json_object, DEFAULT_MODEL

if __name__ == '__main__':
    print(f'Checking local model: {DEFAULT_MODEL}')
    raw = chat([
        {"role": "system", "content": "Return only a JSON object."},
        {"role": "user", "content": 'Return JSON with key status and value "ok".'},
    ])
    print('Raw response:', raw)
    parsed = parse_json_object(raw)
    print('Ollama + Gemma connection OK:', parsed)

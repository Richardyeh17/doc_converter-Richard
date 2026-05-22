import json
import logging
from core import convert
import converters

def run_demo():
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    
    print("=== Starting Full Round-Trip Demo ===")
    
    original_json = '{"name": "Alice", "hobbies": ["reading", "climbing"], "address": {"city": "Taipei"}}'
    
    formats = ["json", "toml", "yaml", "html", "yaml", "toml", "json"]
    
    def step_generator():
        for i in range(len(formats) - 1):
            yield (formats[i], formats[i+1])
            
    current_data = original_json
    

    for src, tgt in step_generator():
        print(f"[Step] Converting {src.upper()} -> {tgt.upper()}")
        current_data = convert(current_data, src, tgt)
        
    print("\n=== Round-Trip Finished ===")
    
    compare = lambda j1, j2: json.loads(j1) == json.loads(j2)
    
    is_matching = compare(original_json, current_data)
    print(f"Original Data: {original_json}")
    print(f"Final Data:    {current_data}")
    print(f"Assertion Status: {'SUCCESS' if is_matching else 'FAILED'}")
    
    assert is_matching, "Round-trip data mismatch!"

if __name__ == "__main__":
    run_demo()
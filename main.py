import os
import sys
import importlib.util

def main():
    bot_dir = os.environ.get('MAKEFUN_BOT_DIR', '.')
    gen_path = os.path.join(bot_dir, 'gen_image.py')
    
    if not os.path.exists(gen_path):
        print(f"Error: gen_image.py not found at {gen_path}", file=sys.stderr)
        sys.exit(1)
        
    spec = importlib.util.spec_from_file_location("gen_image", gen_path)
    gen_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen_module)
    
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '.')
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, 'entry.png')
    
    gen_module.generate_image(out_path)
    print(f"Successfully generated {out_path}")

if __name__ == '__main__':
    main()

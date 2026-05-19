import sys
import os
import logging
from exceptions import ConverterError, UnsupportedFormatError
import converters  
from core import convert

def setup_logging():
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    root_logger.handlers = []

    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter('%(levelname)s: %(message)s')
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)

    file_handler = logging.FileHandler("converter.log", mode="w", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(name)s: %(message)s')
    file_handler.setFormatter(file_formatter)
    root_logger.addHandler(file_handler)

def main():
    setup_logging()
    
    if len(sys.argv) < 3:
        print("Usage: python main.py <input_file_path> <target_format>", file=sys.stderr)
        print("Example: python main.py data.json html", file=sys.stderr)
        sys.exit(1)
        
    file_path = sys.argv[1]
    target_fmt = sys.argv[2].lower()
    
    ext = os.path.splitext(file_path)[1].lower().replace(".", "")
    if ext == "html5": ext = "html"
    if target_fmt == "html5": target_fmt = "html"

    supported_exts = {"json", "toml", "yaml", "yml", "html"}
    if ext == "yml": ext = "yaml"
    if target_fmt == "yml": target_fmt = "yaml"

    try:
        if ext not in supported_exts:
            raise UnsupportedFormatError(f"Unsupported input file extension: .{ext}")
        if target_fmt not in supported_exts:
            raise UnsupportedFormatError(f"Unsupported target format: {target_fmt}")
            
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Input file not found: {file_path}")
            
        with open(file_path, "r", encoding="utf-8") as f:
            input_data = f.read()
            
        output_data = convert(input_data, ext, target_fmt)
        print(output_data)
        
    except ConverterError as ce:
        logging.getLogger("CLI").error(f"Converter error occurred: {str(ce)}")
        sys.exit(1)
    except Exception as e:
        logging.getLogger("CLI").error(f"Unexpected error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
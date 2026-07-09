import os
import subprocess
import sys

def main():
    # 1. Locate and patch the pywrangler library in the active environment
    try:
        import pywrangler.utils
        file_path = pywrangler.utils.__file__
        print(f"Locating pywrangler utils at: {file_path}")
        
        with open(file_path, "r") as f:
            content = f.read()
            
        target = "from rich.logging import Console, RichHandler"
        replacement = "from rich.console import Console\nfrom rich.logging import RichHandler"
        
        if target in content:
            content = content.replace(target, replacement)
            with open(file_path, "w") as f:
                f.write(content)
            print("Successfully patched pywrangler import bug!")
        else:
            print("pywrangler import already patched or not found.")
            
    except ImportError:
        print("pywrangler is not installed in the environment yet.")
        sys.exit(1)
        
    # 2. Run the pywrangler sync command
    print("Running: uv run pywrangler sync")
    result = subprocess.run(["uv", "run", "pywrangler", "sync"])
    sys.exit(result.returncode)

if __name__ == "__main__":
    main()

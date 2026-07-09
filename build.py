import os
import subprocess
import sys

def main():
    # 1. Self-bootstrap: install workers-py and tomli if missing
    try:
        import pywrangler.utils
    except ImportError:
        print("pywrangler not found in the environment. Bootstrapping installation...")
        try:
            subprocess.run(["uv", "pip", "install", "workers-py", "tomli"], check=True)
            print("Successfully installed pywrangler and tomli!")
        except Exception as e:
            print(f"Failed to bootstrap dependencies: {e}")
            sys.exit(1)

    # Now import should succeed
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
        
    # 2. Run the pywrangler sync command
    print("Running: uv run pywrangler sync")
    result = subprocess.run(["uv", "run", "pywrangler", "sync"])
    sys.exit(result.returncode)

if __name__ == "__main__":
    main()

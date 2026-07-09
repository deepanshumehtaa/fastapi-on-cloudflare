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
        
    # 2. Run the pywrangler sync command and capture output for debugging
    print("Running: uv run pywrangler sync")
    try:
        # Run and merge stdout/stderr to console
        result = subprocess.run(
            ["uv", "run", "pywrangler", "sync"],
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            print("--- pywrangler sync failed! ---")
            print(f"Exit code: {result.returncode}")
            print("--- STDOUT ---")
            print(result.stdout)
            print("--- STDERR ---")
            print(result.stderr)
            sys.exit(result.returncode)
        else:
            print(result.stdout)
            print("pywrangler sync completed successfully!")
    except Exception as e:
        print(f"Failed to run pywrangler sync: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

build: uvx --from workers-py --with tomli pywrangler sync
uv run python build.py

deploy: uvx --from workers-py --with tomli pywrangler deploy
uv run pywrangler deploy

import ctypes

try:
    ctypes.CDLL(
        "/opt/miniconda3/envs/aider_cedarscript_env/lib/python3.12/site-packages/cedarscript_grammar/libtree-sitter-cedarscript.so"
    )
    print("Library loaded successfully.")
except OSError as e:
    print(f"Failed to load library: {e}")

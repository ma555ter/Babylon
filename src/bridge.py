import ctypes
from pathlib import Path

OS_DIR = Path.home() / "Euler-Kernel-OS" / "Euler-Kernel-OS"

def load_native_lib(rel_path: str):
    lib_path = OS_DIR / rel_path
    if not lib_path.exists():
        return None
    return ctypes.CDLL(str(lib_path))

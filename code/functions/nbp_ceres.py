import ctypes
from pathlib import Path


def load_ceres():
    """Load Ceres 2 from the local build or the dynamic linker's search path."""
    soname = "libceres.so.2"
    build = Path(__file__).resolve().parents[2] / "local" / "build" / "build_ceres"
    for libdir in ("lib", "lib64"):
        library = build / libdir / soname
        if library.is_file():
            return ctypes.cdll.LoadLibrary(str(library))
    return ctypes.cdll.LoadLibrary(soname)

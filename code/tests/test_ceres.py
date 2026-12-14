import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from functions import nbp_ceres


class CeresLibraryTest(unittest.TestCase):
    def test_uses_checkout_library_from_any_working_directory(self):
        for libdir in ("lib", "lib64"):
            with self.subTest(libdir=libdir), tempfile.TemporaryDirectory() as directory:
                checkout = Path(directory).resolve() / "local checkout"
                module = checkout / "code" / "functions" / "nbp_ceres.py"
                library = checkout / "local" / "build" / "build_ceres" / libdir / "libceres.so.2"
                library.parent.mkdir(parents=True)
                library.touch()

                original_directory = os.getcwd()
                try:
                    os.chdir(directory)
                    with patch.object(nbp_ceres, "__file__", str(module)), patch.object(
                        nbp_ceres.ctypes.cdll, "LoadLibrary"
                    ) as loader:
                        self.assertIs(nbp_ceres.load_ceres(), loader.return_value)
                        loader.assert_called_once_with(str(library))
                finally:
                    os.chdir(original_directory)

    def test_uses_dynamic_linker_when_checkout_has_no_library(self):
        with tempfile.TemporaryDirectory() as directory:
            module = Path(directory) / "code" / "functions" / "nbp_ceres.py"
            with patch.object(nbp_ceres, "__file__", str(module)), patch.object(
                nbp_ceres.ctypes.cdll, "LoadLibrary"
            ) as loader:
                self.assertIs(nbp_ceres.load_ceres(), loader.return_value)
                loader.assert_called_once_with("libceres.so.2")

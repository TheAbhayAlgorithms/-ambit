"""Language detectors for environment variable usage."""

from __future__ import annotations

from ambit.detectors.csharp import CSharpDetector
from ambit.detectors.fallback import scan_literal_fallback
from ambit.detectors.go import GoDetector
from ambit.detectors.java import JavaDetector
from ambit.detectors.javascript import JavaScriptDetector
from ambit.detectors.kotlin import KotlinDetector
from ambit.detectors.php import PhpDetector
from ambit.detectors.python import PythonDetector
from ambit.detectors.register import register_default_detectors
from ambit.detectors.ruby import RubyDetector
from ambit.detectors.rust import RustDetector
from ambit.detectors.shell import ShellDetector
from ambit.detectors.ts_loader import available_grammars, create_parser, load_language
from ambit.detectors.typescript import TypeScriptDetector

__all__ = [
    "CSharpDetector",
    "GoDetector",
    "JavaDetector",
    "JavaScriptDetector",
    "KotlinDetector",
    "PhpDetector",
    "PythonDetector",
    "RubyDetector",
    "RustDetector",
    "ShellDetector",
    "TypeScriptDetector",
    "available_grammars",
    "create_parser",
    "load_language",
    "register_default_detectors",
    "scan_literal_fallback",
]

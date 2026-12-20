"""Default registration of all built-in language detectors."""

from __future__ import annotations

from ambit.core.registry import PluginRegistry
from ambit.detectors.csharp import CSharpDetector
from ambit.detectors.go import GoDetector
from ambit.detectors.java import JavaDetector
from ambit.detectors.javascript import JavaScriptDetector
from ambit.detectors.kotlin import KotlinDetector
from ambit.detectors.php import PhpDetector
from ambit.detectors.python import PythonDetector
from ambit.detectors.ruby import RubyDetector
from ambit.detectors.rust import RustDetector
from ambit.detectors.shell import ShellDetector
from ambit.detectors.typescript import TypeScriptDetector


def register_default_detectors(registry: PluginRegistry) -> PluginRegistry:
    """Register all 11 built-in language detectors on ``registry``."""
    registry.register_detector("python", PythonDetector())
    registry.register_detector("javascript", JavaScriptDetector())
    registry.register_detector("typescript", TypeScriptDetector())
    registry.register_detector("go", GoDetector())
    registry.register_detector("ruby", RubyDetector())
    registry.register_detector("java", JavaDetector())
    registry.register_detector("kotlin", KotlinDetector())
    registry.register_detector("php", PhpDetector())
    registry.register_detector("rust", RustDetector())
    registry.register_detector("csharp", CSharpDetector())
    registry.register_detector("shell", ShellDetector())
    return registry

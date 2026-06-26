"""Build and query a C++ include dependency graph from compile_commands.json."""

from .graph import DependencyGraph, build_graph
from .scanner import ScanError, scan_file

__version__ = '0.1.0'

__all__ = ['DependencyGraph', 'ScanError', 'build_graph', 'scan_file']

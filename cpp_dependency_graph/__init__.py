"""Build and query a C++ include dependency graph from compile_commands.json."""

from .graph import DependencyGraph, build_graph
from .modules import check_modules, collect_stats, find_cycle
from .scanner import ScanError, scan_file
from .storage import load_graph, save_graph

__version__ = '0.1.0'

__all__ = [
    'DependencyGraph', 'ScanError', 'build_graph', 'check_modules',
    'collect_stats', 'find_cycle', 'load_graph', 'save_graph', 'scan_file',
]

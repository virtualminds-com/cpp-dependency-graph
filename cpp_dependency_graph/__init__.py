"""Build and query a C++ include dependency graph from compile_commands.json."""

from .scanner import ScanError, scan_file

__version__ = '0.1.0'

__all__ = ['ScanError', 'scan_file']

import argparse
import os
import sys

from .graph import build_graph
from .modules import check_modules
from .scanner import normalize_path
from .storage import load_graph, save_graph


def _compile_commands_path(args):
    if args.compile_commands:
        return args.compile_commands
    return os.path.join(args.build_dir, 'compile_commands.json')


def _cmd_build(args):
    path = _compile_commands_path(args)
    graph = build_graph(path, args.filter_dir, args.jobs)
    save_graph(graph, args.output)
    print(f'Wrote {len(graph.to_dict())} files to {args.output}')
    return 0


def _cmd_changeset(args):
    graph = load_graph(args.graph)
    for file in sorted(graph.changeset_of(args.files)):
        print(file)
    return 0


def _cmd_includes(args):
    graph = load_graph(args.graph)
    for file in sorted(graph.transitive_includes(args.file)):
        print(file)
    return 0


def _cmd_check_modules(args):
    graph = load_graph(args.graph)
    modules = [normalize_path(m) for m in args.module]
    root = normalize_path(args.root) if args.root else None
    error = check_modules(graph, modules, root)
    if error is not None:
        print(error, file=sys.stderr)
        return 1
    print('Module dependency graph is valid.')
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog='cpp_dependency_graph',
        description='Build and query a C++ include dependency graph.')
    sub = parser.add_subparsers(dest='command', required=True)

    build = sub.add_parser('build', help='Build the graph and save it to YAML')
    source = build.add_mutually_exclusive_group(required=True)
    source.add_argument('-c', '--compile-commands',
                        help='Path to compile_commands.json')
    source.add_argument('-b', '--build-dir',
                        help='Directory containing compile_commands.json')
    build.add_argument('-f', '--filter-dir', action='append', required=True,
                       help='Keep only files under this directory; repeatable')
    build.add_argument('-j', '--jobs', type=int, required=True,
                       help='Number of parallel workers')
    build.add_argument('-o', '--output', required=True,
                       help='Output YAML path')
    build.set_defaults(func=_cmd_build)

    changeset = sub.add_parser(
        'changeset', help='List files affected when the given files change')
    changeset.add_argument('-g', '--graph', required=True,
                           help='Saved graph YAML')
    changeset.add_argument('files', nargs='+')
    changeset.set_defaults(func=_cmd_changeset)

    includes = sub.add_parser(
        'includes', help='List files transitively included by a file')
    includes.add_argument('-g', '--graph', required=True,
                          help='Saved graph YAML')
    includes.add_argument('file')
    includes.set_defaults(func=_cmd_includes)

    check = sub.add_parser(
        'check-modules', help='Validate module dependencies and cycles')
    check.add_argument('-g', '--graph', required=True, help='Saved graph YAML')
    check.add_argument('-m', '--module', action='append', required=True,
                       help='Module root directory; repeatable')
    check.add_argument('--root',
                       help='Project root for relative paths in messages')
    check.set_defaults(func=_cmd_check_modules)

    args = parser.parse_args(argv)
    return args.func(args)

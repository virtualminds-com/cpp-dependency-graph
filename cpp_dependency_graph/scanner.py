import math
import os
import shlex
import subprocess


class ScanError(Exception):
    pass


def normalize_path(path):
    return os.path.normpath(os.path.abspath(path))


def build_preprocessor_command(command):
    params = []
    skip_next = False
    for part in shlex.split(command):
        if skip_next:
            skip_next = False
            continue
        if part == '-o':
            skip_next = True
            continue
        if part.startswith('-o') and len(part) > 2:
            continue
        params.append(part)
    if not params:
        raise ScanError('No parameters in the compile command')
    # Preprocess only, which is fast, and print the include tree to stderr.
    params.append('-E')
    params.append('-H')
    # Force printing repeated inclusions too, otherwise unique branches of the
    # tree included through an already-seen header would be missing.
    params.append('-fshow-skipped-includes')
    # The preprocessor run reports warnings that a normal build ignores; they
    # are irrelevant here.
    params.append('-Wno-everything')
    return params


def _run_preprocessor(command, workdir):
    args = build_preprocessor_command(command)
    try:
        result = subprocess.run(
            args, cwd=workdir,
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    except Exception as e:
        raise ScanError(f'Failed to run the compiler: {e}')
    if result.returncode != 0:
        raise ScanError(
            f'Compiler exited with code {result.returncode}\n'
            f'{result.stderr}\n{workdir}\n{shlex.join(args)}')
    # -H writes the include tree to stderr; that output is expected, not an error.
    return result.stderr


# The -H output is an include tree. Each line is some dots followed by a path:
#   . a.hpp
#   .. b.hpp
#   . c.hpp
# The dot count is the inclusion depth. A header at depth N is included by the
# nearest header above it at depth N-1. The compiled file is the implicit root
# at depth 0 and is not listed.
def parse_include_tree(raw, root_file, filter_dirs):
    prefixes = [normalize_path(d) + os.sep for d in filter_dirs]
    root_file = normalize_path(root_file)
    deps = {root_file: set()}
    stack = [(0, root_file)]
    skip_depth = math.inf
    for line in raw.split('\n'):
        line = line.strip()
        if not line:
            continue
        depth = 0
        while len(line) > depth and line[depth] == '.':
            depth += 1
        if depth == 0:
            raise ScanError(f"Invalid -H line, no depth: '{line}'")
        if line[depth] != ' ':
            raise ScanError(f"Invalid -H line, no separator after dots: '{line}'")
        # Everything nested under an already-skipped header is skipped too.
        if depth > skip_depth:
            continue
        skip_depth = math.inf
        path = line[depth + 1:].strip()
        if not path:
            raise ScanError(f"Invalid -H line, no path: '{line}'")
        path = normalize_path(path)
        if not any(path.startswith(p) for p in prefixes):
            skip_depth = depth
            continue
        top_depth = stack[-1][0]
        if depth == top_depth + 1:
            dst = stack[-1][1]
        else:
            while stack[-1][0] >= depth:
                stack.pop()
            dst = stack[-1][1]
        stack.append((depth, path))
        deps.setdefault(dst, set()).add(path)
    for empty in [path for path, included in deps.items() if not included]:
        deps.pop(empty)
    return deps


def scan_file(command, file, workdir, filter_dirs):
    raw = _run_preprocessor(command, workdir)
    return parse_include_tree(raw, os.path.join(workdir, file), filter_dirs)

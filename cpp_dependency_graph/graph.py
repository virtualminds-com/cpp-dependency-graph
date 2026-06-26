import json
from concurrent.futures import ProcessPoolExecutor

from .scanner import normalize_path, scan_file


def _scan_entry(args):
    command, file, directory, filter_dirs = args
    return scan_file(command, file, directory, filter_dirs)


def build_graph(compile_commands_path, filter_dirs, jobs):
    return DependencyGraph.from_compile_commands(
        compile_commands_path, filter_dirs, jobs)


def _reachable(start, graph):
    result = set()
    stack = list(graph.get(start, ()))
    while stack:
        node = stack.pop()
        if node in result:
            continue
        result.add(node)
        stack.extend(graph.get(node, ()))
    return result


class DependencyGraph:
    def __init__(self, direct):
        self._direct = direct
        self._reverse = None

    @classmethod
    def from_compile_commands(cls, path, filter_dirs, jobs):
        with open(path) as f:
            commands = json.load(f)
        tasks = [(c['command'], c['file'], c['directory'], filter_dirs)
                 for c in commands]
        direct = {}
        with ProcessPoolExecutor(max_workers=jobs) as executor:
            for one in executor.map(_scan_entry, tasks):
                for src, dsts in one.items():
                    direct.setdefault(src, set()).update(dsts)
        return cls(direct)

    @property
    def files(self):
        result = set(self._direct)
        for deps in self._direct.values():
            result.update(deps)
        return result

    def _reverse_graph(self):
        if self._reverse is None:
            rev = {}
            for src, dsts in self._direct.items():
                for dst in dsts:
                    rev.setdefault(dst, set()).add(src)
            self._reverse = rev
        return self._reverse

    def transitive_includes(self, file):
        return _reachable(normalize_path(file), self._direct)

    def changeset_of(self, files):
        if isinstance(files, str):
            files = [files]
        reverse = self._reverse_graph()
        result = set()
        for f in files:
            seed = normalize_path(f)
            result.add(seed)
            result.update(_reachable(seed, reverse))
        return result

    def to_dict(self):
        return self._direct

    def to_reverse_dict(self):
        return self._reverse_graph()

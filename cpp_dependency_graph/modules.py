import os

CPP_EXTENSIONS = {'.cpp', '.cc', '.cxx', '.c'}


# Iterative DFS with white/gray/black coloring. A gray neighbor closes a cycle.
# graph is any adjacency dict (node -> iterable of neighbors). Returns the
# cycle as a list of nodes with the closing node repeated at the end, or None.
def find_cycle(graph):
    nodes = set(graph)
    for neighbors in graph.values():
        nodes.update(neighbors)

    WHITE, GRAY, BLACK = 0, 1, 2
    color = {n: WHITE for n in nodes}

    for start in sorted(nodes):
        if color[start] != WHITE:
            continue
        path = [start]
        color[start] = GRAY
        stack = [(start, iter(sorted(graph.get(start, ()))))]
        while stack:
            node, neighbors = stack[-1]
            advanced = False
            for neighbor in neighbors:
                if color[neighbor] == GRAY:
                    return path[path.index(neighbor):] + [neighbor]
                if color[neighbor] == WHITE:
                    color[neighbor] = GRAY
                    path.append(neighbor)
                    nbrs = iter(sorted(graph.get(neighbor, ())))
                    stack.append((neighbor, nbrs))
                    advanced = True
                    break
            if not advanced:
                stack.pop()
                color[node] = BLACK
                path.pop()
    return None


# A file belongs to its nearest enclosing module: among the modules that
# contain it, the one with the longest (deepest) path. This supports modules
# nested inside other modules.
def _module_of(path, modules):
    best = None
    for mod in modules:
        if not path.startswith(mod + os.sep):
            continue
        if best is None or len(mod) > len(best):
            best = mod
    return best


def _rel(path, project_root):
    if project_root is None:
        return path
    return os.path.relpath(path, project_root)


def check_modules(graph, modules, project_root=None):
    edges = {}
    for file, deps in graph.to_dict().items():
        file_mod = _module_of(file, modules)
        if file_mod is None:
            continue
        for dep in deps:
            dep_mod = _module_of(dep, modules)
            if dep_mod is None:
                return (
                    f"'{_rel(file, project_root)}' "
                    f"(module '{_rel(file_mod, project_root)}') includes "
                    f"'{_rel(dep, project_root)}' which is outside of any "
                    f"defined module")
            if dep_mod != file_mod:
                edges.setdefault(file_mod, set()).add(dep_mod)

    cycle = find_cycle(edges)
    if cycle is not None:
        names = [_rel(m, project_root) for m in cycle]
        return f"Module dependency cycle: {' -> '.join(names)}"
    return None


def collect_stats(graph):
    total = 0
    for file in graph.to_dict():
        if os.path.splitext(file)[1] in CPP_EXTENSIONS:
            total += len(graph.transitive_includes(file))
    return {'total_included_headers': total}

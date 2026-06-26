import yaml

from .graph import DependencyGraph


def save_graph(graph, path):
    data = {file: sorted(deps) for file, deps in graph.to_dict().items()}
    with open(path, 'w') as f:
        yaml.safe_dump(data, f)


def load_graph(path):
    with open(path) as f:
        data = yaml.safe_load(f) or {}
    return DependencyGraph({file: set(deps) for file, deps in data.items()})

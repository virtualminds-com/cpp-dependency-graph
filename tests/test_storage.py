import os

from cpp_dependency_graph.graph import DependencyGraph
from cpp_dependency_graph.storage import load_graph, save_graph


def n(name):
    return os.path.normpath(os.path.join('/proj', name))


def test_save_load_roundtrip(tmp_path):
    direct = {
        n('a.cpp'): {n('h1.hpp'), n('h2.hpp')},
        n('h1.hpp'): {n('h2.hpp')},
    }
    path = str(tmp_path / 'deps.yaml')
    save_graph(DependencyGraph(direct), path)

    loaded = load_graph(path)
    assert loaded.to_dict() == direct
    assert loaded.changeset_of(n('h2.hpp')) == {
        n('h2.hpp'), n('h1.hpp'), n('a.cpp')}

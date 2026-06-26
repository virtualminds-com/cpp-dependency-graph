import json
import os
import sys

from cpp_dependency_graph.graph import DependencyGraph, build_graph

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures')
FAKE = os.path.join(FIXTURES, 'fake_compiler.py')

# A small forward graph (file -> files it directly includes):
#   a.cpp -> h1, h2 ; b.cpp -> h2 ; h1 -> h3 ; h2 -> h3
GRAPH = {
    'a.cpp': {'h1.hpp', 'h2.hpp'},
    'b.cpp': {'h2.hpp'},
    'h1.hpp': {'h3.hpp'},
    'h2.hpp': {'h3.hpp'},
}


def n(name):
    return os.path.normpath(os.path.abspath(name))


def named(graph):
    return {n(k): {n(v) for v in vs} for k, vs in graph.items()}


def test_files_lists_every_node():
    g = DependencyGraph(named(GRAPH))
    assert g.files == {n(x) for x in
                       ('a.cpp', 'b.cpp', 'h1.hpp', 'h2.hpp', 'h3.hpp')}


def test_transitive_includes():
    g = DependencyGraph(named(GRAPH))
    assert g.transitive_includes('a.cpp') == {n('h1.hpp'), n('h2.hpp'),
                                              n('h3.hpp')}
    assert g.transitive_includes('h2.hpp') == {n('h3.hpp')}


def test_changeset_of_single_file():
    g = DependencyGraph(named(GRAPH))
    # Changing h3 affects everything that pulls it in, plus h3 itself.
    assert g.changeset_of('h3.hpp') == {n(x) for x in
                                        ('h3.hpp', 'h1.hpp', 'h2.hpp',
                                         'a.cpp', 'b.cpp')}


def test_changeset_of_multiple_files():
    g = DependencyGraph(named(GRAPH))
    expected = {n(x) for x in ('h1.hpp', 'a.cpp', 'b.cpp')}
    assert g.changeset_of(['h1.hpp', 'b.cpp']) == expected


def test_reverse_dict():
    g = DependencyGraph(named(GRAPH))
    assert g.to_reverse_dict() == {
        n('h1.hpp'): {n('a.cpp')},
        n('h2.hpp'): {n('a.cpp'), n('b.cpp')},
        n('h3.hpp'): {n('h1.hpp'), n('h2.hpp')},
    }


def test_traversal_is_cycle_safe():
    g = DependencyGraph(named({'x.hpp': {'y.hpp'}, 'y.hpp': {'x.hpp'}}))
    assert g.transitive_includes('x.hpp') == {n('x.hpp'), n('y.hpp')}
    assert g.changeset_of('x.hpp') == {n('x.hpp'), n('y.hpp')}


def _entry(tmp_path, name, tree_lines):
    tree_file = tmp_path / f'{name}.tree'
    tree_file.write_text('\n'.join(tree_lines) + '\n')
    inc = tmp_path / 'inc'
    return {
        'directory': str(tmp_path),
        'command': (f'{sys.executable} {FAKE} --fake-tree {tree_file} '
                    f'-c {name} -I{inc}'),
        'file': name,
    }


def test_build_graph_from_compile_commands(tmp_path):
    inc = tmp_path / 'inc'
    inc.mkdir()
    h1, h2, h3 = (inc / f'h{i}.hpp' for i in (1, 2, 3))
    commands = [
        _entry(tmp_path, 'a.cpp', [f'. {h1}', f'.. {h2}']),
        _entry(tmp_path, 'b.cpp', [f'. {h1}', f'.. {h2}', f'. {h3}']),
    ]
    cc_path = tmp_path / 'compile_commands.json'
    cc_path.write_text(json.dumps(commands))

    g = build_graph(str(cc_path), [str(inc)], jobs=2)

    a, b = str(tmp_path / 'a.cpp'), str(tmp_path / 'b.cpp')
    assert g.to_dict() == {
        a: {str(h1)},
        b: {str(h1), str(h3)},
        str(h1): {str(h2)},
    }
    assert g.changeset_of(str(h2)) == {str(h2), str(h1), a, b}

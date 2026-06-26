import json
import os
import sys

from cpp_dependency_graph.cli import main
from cpp_dependency_graph.graph import DependencyGraph
from cpp_dependency_graph.storage import load_graph, save_graph

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures')
FAKE = os.path.join(FIXTURES, 'fake_compiler.py')


def _build_graph_file(tmp_path):
    inc = tmp_path / 'inc'
    inc.mkdir()
    h1, h2 = inc / 'h1.hpp', inc / 'h2.hpp'
    tree = tmp_path / 'a.tree'
    tree.write_text(f'. {h1}\n.. {h2}\n')
    entry = {
        'directory': str(tmp_path),
        'command': (f'{sys.executable} {FAKE} --fake-tree {tree} '
                    f'-c a.cpp -I{inc}'),
        'file': 'a.cpp',
    }
    cc = tmp_path / 'compile_commands.json'
    cc.write_text(json.dumps([entry]))
    out = tmp_path / 'deps.yaml'
    assert main(['build', '-c', str(cc), '-f', str(inc),
                 '-j', '1', '-o', str(out)]) == 0
    return out, str(tmp_path / 'a.cpp'), str(h1), str(h2)


def test_build_writes_graph(tmp_path):
    out, a, h1, h2 = _build_graph_file(tmp_path)
    assert load_graph(str(out)).to_dict() == {a: {h1}, h1: {h2}}


def test_changeset_command(tmp_path, capsys):
    out, a, h1, h2 = _build_graph_file(tmp_path)
    capsys.readouterr()
    assert main(['changeset', '-g', str(out), h2]) == 0
    assert set(capsys.readouterr().out.split()) == {h2, h1, a}


def test_includes_command(tmp_path, capsys):
    out, a, h1, h2 = _build_graph_file(tmp_path)
    capsys.readouterr()
    assert main(['includes', '-g', str(out), a]) == 0
    assert set(capsys.readouterr().out.split()) == {h1, h2}


def test_check_modules_command_reports_cycle(tmp_path, capsys):
    m1, m2 = tmp_path / 'm1', tmp_path / 'm2'
    direct = {
        str(m1 / 'a.cpp'): {str(m2 / 'b.hpp')},
        str(m2 / 'b.hpp'): {str(m1 / 'c.hpp')},
    }
    gpath = tmp_path / 'deps.yaml'
    save_graph(DependencyGraph(direct), str(gpath))

    rc = main(['check-modules', '-g', str(gpath),
               '-m', str(m1), '-m', str(m2), '--root', str(tmp_path)])
    assert rc == 1
    assert 'Module dependency cycle' in capsys.readouterr().err


def test_check_modules_command_valid(tmp_path, capsys):
    m1 = tmp_path / 'm1'
    direct = {str(m1 / 'a.cpp'): {str(m1 / 'a.hpp')}}
    gpath = tmp_path / 'deps.yaml'
    save_graph(DependencyGraph(direct), str(gpath))

    assert main(['check-modules', '-g', str(gpath), '-m', str(m1)]) == 0
    assert 'valid' in capsys.readouterr().out

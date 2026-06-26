import os
import sys

from cpp_dependency_graph.scanner import scan_file

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures')
FAKE = os.path.join(FIXTURES, 'fake_compiler.py')

EXTRA_FLAGS = ['-E', '-H', '-fshow-skipped-includes', '-Wno-everything']


def test_scan_drives_compiler_and_parses_output(tmp_path):
    inc = tmp_path / 'inc'
    inc.mkdir()
    argv_file = tmp_path / 'argv.txt'
    tree_file = tmp_path / 'tree.txt'
    tree_file.write_text('\n'.join([
        f'. {inc / "h1.hpp"}',
        f'.. {inc / "h2.hpp"}',
        f'. {inc / "h3.hpp"}',
    ]) + '\n')

    command = (f'{sys.executable} {FAKE} '
               f'--fake-argv {argv_file} --fake-tree {tree_file} '
               f'-c a.cpp -o a.o -I{inc}')
    deps = scan_file(command, 'a.cpp', str(tmp_path), [str(inc)])

    a = str(tmp_path / 'a.cpp')
    h1, h2, h3 = (str(inc / f'h{i}.hpp') for i in (1, 2, 3))
    assert deps == {a: {h1, h3}, h1: {h2}}

    recorded = argv_file.read_text().split('\n')
    assert recorded == ['-c', 'a.cpp', f'-I{inc}'] + EXTRA_FLAGS

import os
import shutil
import subprocess

import pytest

from cpp_dependency_graph.graph import DependencyGraph

CPP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures', 'cpp')
CLANGXX = shutil.which('clang++')
CMAKE = shutil.which('cmake')

pytestmark = pytest.mark.skipif(
    not (CLANGXX and CMAKE), reason='clang++ and cmake are required')


def _basenames(graph_dict):
    return {os.path.basename(k): {os.path.basename(v) for v in vs}
            for k, vs in graph_dict.items()}


def test_build_graph_from_real_project(tmp_path):
    subprocess.run(
        [CMAKE, CPP, f'-DCMAKE_CXX_COMPILER={CLANGXX}'],
        cwd=tmp_path, check=True, stdout=subprocess.DEVNULL)

    src = os.path.join(CPP, 'src')
    cc = str(tmp_path / 'compile_commands.json')
    graph = DependencyGraph.from_compile_commands(cc, [src], jobs=2)

    assert _basenames(graph.to_dict()) == {
        'a.cpp': {'base.hpp', 'mid.hpp'},
        'b.cpp': {'base.hpp', 'mid.hpp'},
        'mid.hpp': {'base.hpp'},
        'base.hpp': {'macro.hpp'},
    }

    macro = os.path.join(src, 'include', 'macro.hpp')
    affected = {os.path.basename(f) for f in graph.changeset_of(macro)}
    assert affected == {'macro.hpp', 'base.hpp', 'mid.hpp', 'a.cpp', 'b.cpp'}

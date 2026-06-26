import os
import shutil
import subprocess

import pytest

from cpp_dependency_graph.scanner import parse_include_tree, scan_file

FIX = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), 'fixtures', 'skipped')
UNIT = os.path.join(FIX, 'unit.cpp')
CLANGXX = shutil.which('clang++')

pytestmark = pytest.mark.skipif(not CLANGXX, reason='clang++ is required')


def _basenames(graph):
    return {os.path.basename(k): {os.path.basename(v) for v in vs}
            for k, vs in graph.items()}


def _run_clang(extra_flags):
    result = subprocess.run(
        [CLANGXX, f'-I{FIX}', '-E', '-H', *extra_flags, UNIT],
        cwd=FIX, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        text=True, check=True)
    return parse_include_tree(result.stderr, UNIT, [FIX])


# unit.cpp includes guarded.hpp and then top.hpp, which includes guarded.hpp
# again. The second inclusion is skipped (#pragma once), so the edge
# top.hpp -> guarded.hpp only appears with -fshow-skipped-includes.
def test_scan_file_captures_skipped_include():
    command = f'{CLANGXX} -I{FIX} -c {UNIT}'
    graph = _basenames(scan_file(command, UNIT, FIX, [FIX]))
    assert graph == {
        'unit.cpp': {'guarded.hpp', 'top.hpp'},
        'top.hpp': {'guarded.hpp'},
    }


def test_flag_is_required_to_see_the_skipped_edge():
    with_flag = _basenames(_run_clang(['-fshow-skipped-includes']))
    without_flag = _basenames(_run_clang([]))

    assert with_flag['top.hpp'] == {'guarded.hpp'}
    # Without the flag the edge is gone and cannot be recovered from the rest
    # of the output: top.hpp appears to include nothing at all.
    assert 'top.hpp' not in without_flag

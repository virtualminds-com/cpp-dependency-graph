import os

from cpp_dependency_graph.graph import DependencyGraph
from cpp_dependency_graph.modules import (
    check_modules, collect_stats, find_cycle)

ROOT = os.path.normpath('/proj')
M1 = os.path.join(ROOT, 'm1')
M2 = os.path.join(ROOT, 'm2')


def f(module, name):
    return os.path.join(module, name)


def test_find_cycle_detects_cycle():
    assert find_cycle({'a': {'b'}, 'b': {'c'}, 'c': {'a'}}) == [
        'a', 'b', 'c', 'a']


def test_find_cycle_returns_none_when_acyclic():
    assert find_cycle({'a': {'b'}, 'b': {'c'}, 'c': set()}) is None


def test_check_modules_valid():
    g = DependencyGraph({
        f(M1, 'a.cpp'): {f(M1, 'a.hpp'), f(M2, 'b.hpp')},
        f(M2, 'b.hpp'): {f(M2, 'b_impl.hpp')},
    })
    assert check_modules(g, [M1, M2], ROOT) is None


def test_check_modules_reports_outside_dependency():
    g = DependencyGraph({f(M1, 'a.cpp'): {os.path.join(ROOT, 'loose.hpp')}})
    msg = check_modules(g, [M1, M2], ROOT)
    assert msg == ("'m1/a.cpp' (module 'm1') includes 'loose.hpp' which is "
                   "outside of any defined module")


def test_check_modules_reports_cycle():
    g = DependencyGraph({
        f(M1, 'a.cpp'): {f(M2, 'b.hpp')},
        f(M2, 'b.hpp'): {f(M1, 'a.hpp')},
    })
    assert check_modules(g, [M1, M2], ROOT) == (
        'Module dependency cycle: m1 -> m2 -> m1')


def test_nested_module_owns_files_below_it():
    inner = os.path.join(M1, 'inner')
    # outer.cpp is in m1 but above the nested module; inner.cpp is in the
    # nested module. The include outer -> inner crosses module boundaries.
    g = DependencyGraph({
        f(M1, 'outer.cpp'): {f(inner, 'inner.hpp')},
        f(inner, 'inner.hpp'): {f(inner, 'detail.hpp')},
    })
    assert check_modules(g, [M1, inner], ROOT) is None
    # Make it a cycle: inner depends back on the outer module.
    g = DependencyGraph({
        f(M1, 'outer.cpp'): {f(inner, 'inner.hpp')},
        f(inner, 'inner.hpp'): {f(M1, 'outer.hpp')},
    })
    assert check_modules(g, [M1, inner], ROOT) == (
        'Module dependency cycle: m1 -> m1/inner -> m1')


def test_collect_stats_counts_transitive_headers():
    g = DependencyGraph({
        f(M1, 'a.cpp'): {f(M1, 'a.hpp')},
        f(M1, 'a.hpp'): {f(M1, 'base.hpp')},
        f(M1, 'b.cpp'): {f(M1, 'base.hpp')},
    })
    # a.cpp reaches a.hpp + base.hpp (2); b.cpp reaches base.hpp (1).
    assert collect_stats(g) == {'total_included_headers': 3}

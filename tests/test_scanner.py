import os

import pytest

from cpp_dependency_graph.scanner import (
    ScanError, build_preprocessor_command, parse_include_tree)

INC = os.path.normpath('/proj/src')
ROOT = os.path.join(INC, 'main.cpp')

EXTRA_FLAGS = ['-E', '-H', '-fshow-skipped-includes', '-Wno-everything']


def p(name):
    return os.path.join(INC, name)


def test_build_preprocessor_command_drops_separate_output():
    assert build_preprocessor_command('clang++ -c a.cpp -o a.o') == [
        'clang++', '-c', 'a.cpp'] + EXTRA_FLAGS


def test_build_preprocessor_command_drops_attached_output():
    assert build_preprocessor_command('clang++ -c a.cpp -oa.o') == [
        'clang++', '-c', 'a.cpp'] + EXTRA_FLAGS


def test_build_preprocessor_command_empty():
    with pytest.raises(ScanError):
        build_preprocessor_command('')


def test_parse_nesting_and_outside_skip():
    raw = '\n'.join([
        f'. {p("a.hpp")}',
        f'.. {p("b.hpp")}',
        '... /usr/include/stdio.h',
        f'.. {p("c.hpp")}',
        f'. {p("d.hpp")}',
    ])
    assert parse_include_tree(raw, ROOT, [INC]) == {
        ROOT: {p('a.hpp'), p('d.hpp')},
        p('a.hpp'): {p('b.hpp'), p('c.hpp')},
    }


def test_parse_subtree_under_outside_header_is_skipped():
    raw = '\n'.join([
        '. /usr/include/foo.hpp',
        f'.. {p("hidden.hpp")}',
        f'. {p("kept.hpp")}',
    ])
    assert parse_include_tree(raw, ROOT, [INC]) == {ROOT: {p('kept.hpp')}}


def test_parse_invalid_line_raises():
    with pytest.raises(ScanError):
        parse_include_tree('no dots here', ROOT, [INC])

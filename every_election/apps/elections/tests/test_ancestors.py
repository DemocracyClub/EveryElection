"""Deleting or approving a child must mark each parent as modified."""

import importlib.util
from pathlib import Path


def _ancestor_pks():
    path = Path(__file__).resolve().parents[1] / "ancestors.py"
    spec = importlib.util.spec_from_file_location("ancestors", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.ancestor_pks


class _Election:
    def __init__(self, pk, group=None):
        self.pk = pk
        self.group = group


def test_includes_each_parent_and_not_the_child():
    grandparent = _Election(1)
    parent = _Election(2, grandparent)
    child = _Election(3, parent)
    assert _ancestor_pks()(child) == [2, 1]


def test_no_parent_is_empty():
    assert _ancestor_pks()(_Election(3)) == []


def test_stops_when_the_chain_loops():
    parent = _Election(2)
    child = _Election(3, parent)
    parent.group = child
    assert _ancestor_pks()(child) == [2]


def test_stops_on_an_unsaved_parent():
    parent = _Election(None)
    child = _Election(3, parent)
    assert _ancestor_pks()(child) == []


if __name__ == "__main__":
    test_includes_each_parent_and_not_the_child()
    test_no_parent_is_empty()
    test_stops_when_the_chain_loops()
    test_stops_on_an_unsaved_parent()
    print("ancestor_pks checks passed")

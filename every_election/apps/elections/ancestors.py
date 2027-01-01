"""Parent elections that importers should notice when a child changes."""


def ancestor_pks(election):
    """Primary keys of this election's parents, nearest first.

    Stops if a parent has no primary key or the chain loops.
    Does not include the election itself.
    """
    seen = set()
    start = getattr(election, "pk", None)
    if start is not None:
        seen.add(start)
    pks = []
    parent = getattr(election, "group", None)
    while parent is not None:
        pk = getattr(parent, "pk", None)
        if pk is None or pk in seen:
            break
        seen.add(pk)
        pks.append(pk)
        parent = getattr(parent, "group", None)
    return pks

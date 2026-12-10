
#LINEAR SEARCH
def linear_search(items, predicate):
    """
    Scan items in order, returning the first item for which
    predicate(item) is True.

    Returns (match, comparisons) — match is None if nothing matched.
    Used for "Name contains..." substring search in the Directory.
    """
    comparisons = 0
    for item in items:
        comparisons += 1
        if predicate(item):
            return item, comparisons
    return None, comparisons

#BINARY SEARCH
def binary_search(items, key_fn, target):
    """
    Classic binary search over a list already sorted by key_fn.

    Returns (match, comparisons) — match is None if nothing matched.
    Used for "jump to employee ID" lookup in the Directory.
    """
    comparisons = 0
    low, high = 0, len(items) - 1

    while low <= high:
        mid = (low + high) // 2
        comparisons += 1
        mid_key = key_fn(items[mid])

        if mid_key == target:
            return items[mid], comparisons
        elif mid_key < target:
            low = mid + 1
        else:
            high = mid - 1

    return None, comparisons

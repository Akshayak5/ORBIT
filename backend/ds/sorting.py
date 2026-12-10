
#MERGE SORT
def merge_sort(items, key_fn):
    stats = {"comparisons": 0, "operations": 0}

    def _merge_sort(lst):
        if len(lst) <= 1:
            return lst

        mid = len(lst) // 2
        left = _merge_sort(lst[:mid])
        right = _merge_sort(lst[mid:])

        merged = []
        i = j = 0
        while i < len(left) and j < len(right):
            stats["comparisons"] += 1
            if key_fn(left[i]) <= key_fn(right[j]):
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
            stats["operations"] += 1

        while i < len(left):
            merged.append(left[i])
            i += 1
            stats["operations"] += 1

        while j < len(right):
            merged.append(right[j])
            j += 1
            stats["operations"] += 1

        return merged

    sorted_list = _merge_sort(list(items))
    return sorted_list, stats

#QUICK SORT
def quick_sort(items, key_fn):
    stats = {"comparisons": 0, "operations": 0}
    lst = list(items)

    def _partition(lo, hi):
        pivot = key_fn(lst[hi])
        i = lo - 1

        for j in range(lo, hi):
            stats["comparisons"] += 1
            if key_fn(lst[j]) <= pivot:
                i += 1
                lst[i], lst[j] = lst[j], lst[i]
                stats["operations"] += 1

        lst[i + 1], lst[hi] = lst[hi], lst[i + 1]
        stats["operations"] += 1
        return i + 1

    def _quick_sort(lo, hi):
        if lo < hi:
            pivot_index = _partition(lo, hi)
            _quick_sort(lo, pivot_index - 1)
            _quick_sort(pivot_index + 1, hi)

    _quick_sort(0, len(lst) - 1)
    return lst, stats

import math


def iterative_filter(data, threshold):

    selected = []
    for hotspot in data:
        if hotspot["confidence"] >= threshold:
            selected.append(hotspot)
    return selected


def recursive_filter(data, threshold, start, end, selected):

    if start >= end:
        return

    if end - start == 1:
        if data[start]["confidence"] >= threshold:
            selected.append(data[start])
        return

    middle = (start + end) // 2
    recursive_filter(data, threshold, start, middle, selected)
    recursive_filter(data, threshold, middle, end, selected)


def run_recursive(data, threshold):
    selected = []
    recursive_filter(data, threshold, 0, len(data), selected)
    return selected


def recursive_linear_filter(data, threshold, index, selected):
    if index >= len(data):
        return
    if data[index]["confidence"] >= threshold:
        selected.append(data[index])
    recursive_linear_filter(data, threshold, index + 1, selected)


def run_recursive_linear(data, threshold):
    selected = []
    recursive_linear_filter(data, threshold, 0, selected)
    return selected


def count_recursive_calls(n):
    return 2 * n - 1 if n > 0 else 1


def recursion_depth_dc(n):
    return math.ceil(math.log2(n)) + 1 if n > 1 else 1


def recursion_depth_linear(n):
    return n + 1

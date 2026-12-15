#!/usr/bin/env python3
import argparse
import copy
import hashlib
from collections import defaultdict

import onnx


def walk_graphs(graph, path="root"):
    yield path, graph
    for node in graph.node:
        for attribute in node.attribute:
            if attribute.type == onnx.AttributeProto.GRAPH:
                yield from walk_graphs(attribute.g, f"{path}/{node.name}")


def initializer_key(initializer):
    return hashlib.sha256(initializer.SerializeToString()).digest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    model = onnx.load(args.input)
    groups = defaultdict(list)
    graphs = list(walk_graphs(model.graph))
    for path, graph in graphs:
        for initializer in graph.initializer:
            groups[initializer.name].append((graph, initializer))

    root_names = {x.name for x in model.graph.initializer}
    duplicate_names = set()
    hoisted = 0
    for name, entries in groups.items():
        if len(entries) < 2 or len({initializer_key(x[1]) for x in entries}) != 1:
            continue
        duplicate_names.add(name)
        if name not in root_names:
            model.graph.initializer.add().CopyFrom(copy.deepcopy(entries[0][1]))
            root_names.add(name)
            hoisted += 1

    removed_bytes = 0
    for path, graph in graphs:
        if graph is model.graph:
            continue
        kept = []
        for initializer in graph.initializer:
            if initializer.name in duplicate_names:
                removed_bytes += initializer.ByteSize()
            else:
                kept.append(initializer)
        graph.ClearField("initializer")
        graph.initializer.extend(kept)

    onnx.checker.check_model(model)
    onnx.save(model, args.output)
    print({"hoisted": hoisted, "removed_mb": removed_bytes / 1e6, "output": args.output})


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import argparse

import onnx

FLOAT = onnx.TensorProto.FLOAT
FLOAT16 = onnx.TensorProto.FLOAT16


def walk_graphs(graph):
    yield graph
    for node in graph.node:
        for attribute in node.attribute:
            if attribute.type == onnx.AttributeProto.GRAPH:
                yield from walk_graphs(attribute.g)


def clear_value_info(graph):
    graph.ClearField("value_info")
    for node in graph.node:
        for attribute in node.attribute:
            if attribute.type == onnx.AttributeProto.GRAPH:
                clear_value_info(attribute.g)


def replace_inputs_in_subgraphs(graph, replacements):
    count = 0
    for node in graph.node:
        for index, name in enumerate(node.input):
            if name in replacements:
                node.input[index] = replacements[name]
                count += 1
        for attribute in node.attribute:
            if attribute.type == onnx.AttributeProto.GRAPH:
                count += replace_inputs_in_subgraphs(attribute.g, replacements)
    return count


def repair_mask_casts(graph):
    count = 0
    for node in graph.node:
        if node.op_type == "Cast" and node.input and "Expand" in node.input[0]:
            for attribute in node.attribute:
                if attribute.name == "to" and attribute.i == FLOAT:
                    attribute.i = FLOAT16
                    count += 1
        for attribute in node.attribute:
            if attribute.type == onnx.AttributeProto.GRAPH:
                count += repair_mask_casts(attribute.g)
    return count


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    model = onnx.load(args.input)
    graph = model.graph
    if_nodes = [node for node in graph.node if node.op_type == "If"]
    clear_value_info(graph)
    mask_casts = repair_mask_casts(graph)
    output_type_fixes = 0
    for graph_output in graph.output:
        if graph_output.type.tensor_type.elem_type == FLOAT16:
            graph_output.type.tensor_type.elem_type = FLOAT
            output_type_fixes += 1
    if not if_nodes:
        onnx.save(model, args.output)
        print({"mask_casts": mask_casts, "input_casts": 0, "replaced_input_uses": 0, "output_casts": 0, "output": args.output})
        return
    if len(if_nodes) != 1:
        raise ValueError(f"expected one root If node, found {len(if_nodes)}")
    if_node = if_nodes[0]

    cast_inputs = []
    for graph_input in graph.input:
        if graph_input.type.tensor_type.elem_type != FLOAT:
            continue
        if graph_input.name == "encoder_hidden_states" or graph_input.name.startswith("past_key_values."):
            cast_inputs.append(graph_input.name)

    replacements = {name: f"{name}_fp16" for name in cast_inputs}
    replaced = replace_inputs_in_subgraphs(graph, replacements)

    input_casts = [
        onnx.helper.make_node("Cast", [name], [replacements[name]], name=replacements[name], to=FLOAT16)
        for name in cast_inputs
    ]
    if_index = list(graph.node).index(if_node)
    for offset, node in enumerate(input_casts):
        graph.node.insert(if_index + offset, node)

    original_outputs = list(if_node.output)
    fp16_outputs = [f"{name}_fp16" for name in original_outputs]
    for index, name in enumerate(fp16_outputs):
        if_node.output[index] = name

    output_casts = [
        onnx.helper.make_node("Cast", [fp16], [original], name=f"{original}_fp32_cast", to=FLOAT)
        for fp16, original in zip(fp16_outputs, original_outputs)
    ]
    insert_at = list(graph.node).index(if_node) + 1
    for offset, node in enumerate(output_casts):
        graph.node.insert(insert_at + offset, node)

    onnx.save(model, args.output)
    print({
        "mask_casts": mask_casts,
        "input_casts": len(input_casts),
        "replaced_input_uses": replaced,
        "output_casts": len(output_casts),
        "output": args.output,
    })


if __name__ == "__main__":
    main()

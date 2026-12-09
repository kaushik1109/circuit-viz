"""Create a standalone circuit schematic SVG with solved measurements."""

import math
from collections import defaultdict
from html import escape


def render(components, results, voltages, title, out_base):
    """Write an SVG schematic with circular nodes and solved component values."""
    # =============================================================================
    # LAY OUT CIRCUIT NODES AND PARALLEL BRANCHES
    # =============================================================================
    nodes = ["0"] + sorted(
        {node for component in components for node in component["nodes"]} - {"0"}
    )
    width, height = max(820, 240 * max(1, len(nodes) - 1)), 650
    center_x = width / 2
    positions = {"0": (center_x, 490)}
    upper_nodes = nodes[1:]
    if len(upper_nodes) == 1:
        positions[upper_nodes[0]] = (center_x, 160)
    else:
        left, right = 155, width - 155
        for i, node in enumerate(upper_nodes):
            positions[node] = (left + i * (right - left) / (len(upper_nodes) - 1), 160)

    # ---------------------------------------------------------------------------
    # Separate components that share both endpoints so parallel paths remain visible
    # ---------------------------------------------------------------------------
    parallel_groups = defaultdict(list)
    for index, component in enumerate(components):
        parallel_groups[tuple(sorted(component["nodes"]))].append(index)
    component_offsets = {}
    for indices in parallel_groups.values():
        for order, index in enumerate(indices):
            component_offsets[index] = (order - (len(indices) - 1) / 2) * 62

    result_by_name = {row[0]: row for row in results}
    pieces = []

    def add(markup):
        pieces.append(markup)

    # =============================================================================
    # DRAW COMPONENTS ON THEIR CONNECTING WIRES
    # =============================================================================
    add(f'<rect width="{width}" height="{height}" rx="26" fill="#0b1220"/>')
    add(f'<text x="42" y="54" class="title">{escape(str(title))}</text>')
    add('<text x="44" y="83" class="subtitle">CIRCUIT SCHEMATIC · SOLVED DC VALUES</text>')

    for index, component in enumerate(components):
        name, kind, value = component["name"], component["type"], component["value"]
        n1, n2 = component["nodes"]
        x1, y1 = positions[n1]
        x2, y2 = positions[n2]
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy) or 1
        ux, uy = dx / length, dy / length
        nx, ny = -uy, ux
        offset = component_offsets[index]
        start = (x1 + nx * offset, y1 + ny * offset)
        end = (x2 + nx * offset, y2 + ny * offset)
        symbol_half = 37 if kind == "voltage_source" else 43
        a = (start[0] + ux * symbol_half, start[1] + uy * symbol_half)
        b = (end[0] - ux * symbol_half, end[1] - uy * symbol_half)

        add(f'<line x1="{x1}" y1="{y1}" x2="{start[0]}" y2="{start[1]}" class="wire"/>')
        add(f'<line x1="{end[0]}" y1="{end[1]}" x2="{x2}" y2="{y2}" class="wire"/>')
        add(f'<line x1="{start[0]}" y1="{start[1]}" x2="{a[0]}" y2="{a[1]}" class="wire"/>')
        add(f'<line x1="{b[0]}" y1="{b[1]}" x2="{end[0]}" y2="{end[1]}" class="wire"/>')

        mid_x, mid_y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if kind == "resistor":
            points = [a]
            for step in range(1, 8):
                along = step / 8
                side = 13 if step % 2 else -13
                points.append((a[0] + (b[0] - a[0]) * along + nx * side,
                               a[1] + (b[1] - a[1]) * along + ny * side))
            points.append(b)
            coords = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
            add(f'<polyline points="{coords}" class="resistor"/>')
            value_label = f"{value:g} Ω"
        elif kind == "voltage_source":
            add(f'<circle cx="{mid_x}" cy="{mid_y}" r="25" class="source"/>')
            add(f'<text x="{mid_x}" y="{mid_y + 6}" class="source_mark" text-anchor="middle">±</text>')
            value_label = f"{value:g} V source"
        else:
            add(f'<rect x="{mid_x - 29}" y="{mid_y - 21}" width="58" height="42" rx="8" class="other"/>')
            value_label = f"{value:g}"

        result = result_by_name.get(name)
        if result:
            _, _, component_v, current, power = result
            measured = f"{component_v:.2f} V · {current * 1000:.2f} mA · {power * 1000:.2f} mW"
        else:
            measured = "No solved values"
        label_x = mid_x + nx * (30 + abs(offset) * 0.18)
        label_y = mid_y + ny * (30 + abs(offset) * 0.18)
        add(f'<text x="{label_x}" y="{label_y}" class="component" text-anchor="middle">{escape(str(name))} · {escape(value_label)}</text>')
        add(f'<text x="{label_x}" y="{label_y + 18}" class="measure" text-anchor="middle">{escape(measured)}</text>')

    # =============================================================================
    # MARK NODES AND VOLTAGES
    # =============================================================================
    # Draw markers last so they stay visible where wires meet.
    for node, (x, y) in positions.items():
        label = "GROUND" if node == "0" else f"NODE {node}"
        add(f'<circle cx="{x}" cy="{y}" r="12" class="node_dot"/>')
        add(f'<text x="{x}" y="{y - 24}" class="node_label" text-anchor="middle">{escape(label)}</text>')
        add(f'<text x="{x}" y="{y + 34}" class="node_voltage" text-anchor="middle">{voltages[node]:.3f} V</text>')

    add('<text x="44" y="602" class="legend">Yellow zigzag: resistor · Pink circle: voltage source · Blue circles: circuit nodes</text>')

    # =============================================================================
    # WRITE STANDALONE SVG
    # =============================================================================
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(str(title))} circuit schematic">'
           '<style>text{font-family:Inter,Arial,sans-serif}.title{font-size:26px;font-weight:700;fill:#f8fafc}'
           '.subtitle{font-size:11px;letter-spacing:2px;fill:#94a3b8}.wire{stroke:#38bdf8;stroke-width:4;stroke-linecap:round}'
           '.resistor{fill:none;stroke:#fbbf24;stroke-width:6;stroke-linejoin:round;stroke-linecap:round}'
           '.source{fill:#172033;stroke:#fb7185;stroke-width:4}.source_mark{font-size:22px;font-weight:700;fill:#fb7185}'
           '.other{fill:#172033;stroke:#a78bfa;stroke-width:3}.node_dot{fill:#0b1220;stroke:#38bdf8;stroke-width:4}'
           '.node_label{font-size:12px;font-weight:700;fill:#cbd5e1}.node_voltage{font-size:13px;font-weight:700;fill:#38bdf8}'
           '.component{font-size:14px;font-weight:700;fill:#f8fafc}.measure{font-size:12px;fill:#cbd5e1}'
           '.legend{font-size:12px;fill:#94a3b8}</style>' + "".join(pieces) + "</svg>")
    output_path = out_base + ".svg"
    with open(output_path, "w", encoding="utf-8") as output:
        output.write(svg)
    return output_path

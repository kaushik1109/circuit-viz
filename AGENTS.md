# Commenting Style

Use comments consistently across the circuit simulator.

Comments should explain structure, reasoning, assumptions, or non-obvious decisions. Do not add comments that simply restate the next line of code.

## Major Sections

Use this format for major logical stages:

```python
# =============================================================================
# LOAD CIRCUIT AND SOLVE
# =============================================================================
```

Examples:

```python
# =============================================================================
# BUILD THE MODIFIED NODAL ANALYSIS SYSTEM
# =============================================================================

# =============================================================================
# SOLVE FOR NODE VOLTAGES AND SOURCE CURRENTS
# =============================================================================

# =============================================================================
# RENDER THE CIRCUIT SCHEMATIC
# =============================================================================
```

Major section headings should:

- Describe a meaningful logical stage.
- Use uppercase text.
- Stay concise.
- Appear only at major stages, not before every small code block.

## Subsections

Use this format for smaller logical groups inside a major section:

```python
# ---------------------------------------------------------------------------
# Stamp resistor conductances into the nodal matrix
# ---------------------------------------------------------------------------
```

Examples:

```python
# ---------------------------------------------------------------------------
# Add voltage-source constraints and current variables
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Place parallel components on separate schematic branches
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Calculate voltage, current, and power for each component
# ---------------------------------------------------------------------------
```

Subsection comments should describe the purpose of the following block.

## Inline Comments

Use inline comments only when they explain useful reasoning or a circuit-specific assumption.

Good:

```python
# Keep node identifiers as strings because circuit JSON uses labels such as "0" and "1".
nodes = sorted({node for component in components for node in component["nodes"]})
```

Good:

```python
# A voltage source current is an MNA unknown; its sign here reports current delivered by the source.
current = -x[len(nodes) + source_index]
```

Avoid:

```python
# Convert the voltage to a float.
voltage = float(value)
```

Avoid excessive comments that make straightforward solver or drawing code harder to read.

## Docstrings

Use short, useful function and module docstrings. Explain what the function does, important circuit assumptions, non-obvious return values, or relevant exceptions.

Prefer:

```python
def solve(self):
    """Solve the circuit with modified nodal analysis and return node and component results."""
```

Avoid boilerplate that repeats parameter names or narrates each line. Use more detail when documenting domain behavior, such as the positive terminal convention for voltage sources or the ground-node requirement.

# Circuit Simulator

A small Python DC circuit simulator. It solves resistor networks with ideal voltage sources, prints the node voltages and component measurements, and writes an SVG schematic for each run.

## Requirements

- Python 3.10 or later
- No third-party Python packages are needed
- Docker is optional

## Run locally

From the project directory, run the default 9 V voltage divider:

```sh
python3 main.py
```

To run the other included example, a mixed series and parallel network:

```sh
python3 main.py circuits/series_parallel.json
```

The program prints node voltages and a component table containing voltage, current, and power. It also creates an `output` directory and writes an SVG diagram there:

```text
output/voltage_divider.svg
output/series_parallel.svg
```

Open the SVG in a web browser or image viewer. It shows the wires, resistor and voltage source symbols, circular node markers, node voltages, and solved component values. The output directory is next to `main.py`, even if the script is launched from another working directory.

Set `OUTPUT_DIR` to choose another output location. Relative paths are resolved from the project directory:

```sh
OUTPUT_DIR=results python3 main.py
```

## Run with Docker

Build the image from the project directory:

```sh
docker build -t circuit-simulator .
```

Run the default example and mount a local `output` directory so the SVG is available on your computer:

```sh
mkdir -p output
docker run --rm -v "$(pwd)/output:/app/output" circuit-simulator
```

The diagram will be at `output/voltage_divider.svg` on the host. To run the other example:

```sh
docker run --rm -v "$(pwd)/output:/app/output" circuit-simulator circuits/series_parallel.json
```

Without the volume mount, the output file stays inside the container at `/app/output/` and is removed when a `--rm` container exits.

## How it works

- `main.py` reads a circuit JSON file, solves it, prints the results, and calls the renderer.
- `simulator/circuit.py` builds and solves the circuit equations using Modified Nodal Analysis (MNA). Resistors are represented as conductances, voltage sources add current variables, and Gaussian elimination solves the resulting linear system.
- `simulator/render.py` writes a self-contained SVG schematic using Python's standard library.
- `circuits/` contains the example circuit definitions. Each component has a `type`, `name`, two `nodes`, and a numeric `value`. Node `0` is ground. For a voltage source, the first node is its positive terminal.

## Example: voltage divider

The default circuit has a 9 V source and 1 kΩ and 2 kΩ resistors in series. Since the midpoint connects only those two resistors, the same current passes through both:

```text
R_total = 1,000 Ω + 2,000 Ω = 3,000 Ω
I       = 9 V / 3,000 Ω = 0.003 A = 3 mA
V_R1    = 3 mA × 1,000 Ω = 3 V
V_R2    = 3 mA × 2,000 Ω = 6 V
```

So node 1 is 9 V, node 2 is 6 V, and ground is 0 V. Conventional current flows from the source's positive node through R1 and R2 to ground, then returns through the source.

The `series_parallel.json` example is a mixed network: R2 and R3 share the same two nodes, so they are in parallel; that parallel pair is in series with R1.

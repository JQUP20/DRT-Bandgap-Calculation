# DFT Bandgap Calculation for Semiconductors

A Python-based framework for calculating electronic structure and bandgaps of semiconductor materials using Density Functional Theory (DFT).

## Features

- **Automated DFT Calculations**: Calculate electronic band structures and bandgaps for various semiconductor materials
- **Multiple Materials Support**: Pre-configured for Silicon (Si) and Gallium Nitride (GaN)
- **Flexible DFT Backend**: Uses ASE (Atomic Simulation Environment) with GPAW for DFT calculations
- **Visualization Tools**: Generate band structure plots and density of states (DOS)
- **Extensible Framework**: Easy to add new materials and calculation methods

## Supported Materials

- **Silicon (Si)**: Diamond cubic structure
- **Gallium Nitride (GaN)**: Wurtzite structure
- Easily extensible to other semiconductors

## Installation

### Prerequisites

- Python 3.8+
- GPAW (Grid-based Projected Augmented Wave method)
- ASE (Atomic Simulation Environment)

### Setup

```bash
# Clone the repository
git clone <repository-url>
cd DRT-Bandgap-Calculation

# Install dependencies
pip install -r requirements.txt

# For GPAW, you may need additional system dependencies
# See: https://wiki.fysik.dtu.dk/gpaw/install.html
```

## Usage

### Basic Bandgap Calculation

```python
from src.calculator import BandgapCalculator
from src.materials import get_silicon, get_gan

# Calculate Silicon bandgap
calc = BandgapCalculator(material='Si')
bandgap = calc.calculate_bandgap()
print(f"Silicon bandgap: {bandgap:.3f} eV")

# Calculate GaN bandgap
calc = BandgapCalculator(material='GaN')
bandgap = calc.calculate_bandgap()
print(f"GaN bandgap: {bandgap:.3f} eV")
```

### Run Example Scripts

```bash
# Calculate Silicon properties
python examples/calculate_silicon.py

# Calculate GaN properties
python examples/calculate_gan.py

# Run full band structure calculation
python examples/full_band_structure.py
```

## Project Structure

```
DRT-Bandgap-Calculation/
├── src/
│   ├── calculator.py       # Main DFT calculator class
│   ├── materials.py        # Material structure definitions
│   ├── bandstructure.py    # Band structure calculation utilities
│   └── visualization.py    # Plotting and visualization tools
├── examples/
│   ├── calculate_silicon.py
│   ├── calculate_gan.py
│   └── full_band_structure.py
├── configs/
│   ├── dft_params.yaml     # DFT calculation parameters
│   └── kpoints.yaml        # K-point sampling configurations
├── tests/
│   └── test_calculator.py
├── requirements.txt
└── README.md
```

## DFT Methods

This framework uses:
- **Exchange-Correlation Functional**: PBE (Perdew-Burke-Ernzerhof)
- **Basis Set**: Plane waves with PAW pseudopotentials
- **K-point Sampling**: Monkhorst-Pack grid
- **Energy Cutoff**: Material-dependent (typically 400-500 eV)

### Note on Bandgap Accuracy

Standard DFT (PBE) typically **underestimates** bandgaps. For more accurate results, consider:
- Hybrid functionals (HSE06, PBE0)
- GW approximation
- Meta-GGA functionals (TB-mBJ)

## Expected Results

| Material | Structure  | Experimental Bandgap | DFT-PBE (typical) |
|----------|-----------|---------------------|-------------------|
| Si       | Diamond   | 1.12 eV (indirect)  | ~0.6 eV          |
| GaN      | Wurtzite  | 3.4 eV (direct)     | ~1.8-2.2 eV      |

## Examples

### Silicon Bandgap Calculation

```python
from src.calculator import BandgapCalculator

# Initialize calculator for Silicon
calc = BandgapCalculator(
    material='Si',
    xc='PBE',           # Exchange-correlation functional
    kpts=(8, 8, 8),     # K-point grid
    energy_cutoff=500   # eV
)

# Run calculation
results = calc.run_full_calculation()

print(f"Bandgap: {results['bandgap']:.3f} eV")
print(f"Band type: {results['band_type']}")  # direct or indirect
```

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

## References

- ASE Documentation: https://wiki.fysik.dtu.dk/ase/
- GPAW Documentation: https://wiki.fysik.dtu.dk/gpaw/
- DFT Theory: Martin, R.M. "Electronic Structure: Basic Theory and Practical Methods"

## License

MIT License

## Authors

DFT Bandgap Calculation Framework

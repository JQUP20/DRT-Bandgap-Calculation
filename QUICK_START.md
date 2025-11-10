# Quick Start Guide

Get started with DFT bandgap calculations in 5 minutes!

## Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd DRT-Bandgap-Calculation

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Quick Examples

### Example 1: Calculate Silicon Bandgap

```python
from src import BandgapCalculator

# Create calculator
calc = BandgapCalculator(material='Si', kpts=(6, 6, 6))

# Run calculation
calc.calculate_ground_state()
bandgap = calc.calculate_bandgap()

print(f"Silicon bandgap: {bandgap:.3f} eV")
```

### Example 2: Use Pre-built Scripts

```bash
# Calculate Silicon properties
python examples/calculate_silicon.py

# Calculate GaN properties
python examples/calculate_gan.py

# Compare multiple materials
python examples/compare_materials.py
```

### Example 3: Full Band Structure

```python
from src import BandgapCalculator

calc = BandgapCalculator(material='GaN')
results = calc.run_full_calculation(
    include_bands=True,
    include_dos=True
)
```

## Understanding the Results

### DFT-PBE vs Experimental

DFT with PBE functional typically **underestimates** bandgaps:

| Material | Experimental | DFT-PBE (typical) | Error |
|----------|--------------|-------------------|-------|
| Si       | 1.12 eV      | ~0.6 eV          | -46%  |
| GaN      | 3.4 eV       | ~1.9 eV          | -44%  |
| GaAs     | 1.42 eV      | ~0.5 eV          | -65%  |

**Why?** PBE is a semi-local functional that doesn't fully account for:
- Self-interaction errors
- Derivative discontinuity of the exact functional
- Long-range exchange effects

**Solutions for better accuracy:**
1. Use hybrid functionals (HSE06, PBE0)
2. Apply GW corrections
3. Use empirical corrections (scissors operator)

## Project Structure

```
DRT-Bandgap-Calculation/
├── src/                  # Core modules
│   ├── calculator.py     # Main DFT calculator
│   ├── materials.py      # Material definitions
│   ├── visualization.py  # Plotting tools
│   └── bandstructure.py  # Band structure utilities
│
├── examples/             # Example scripts
│   ├── calculate_silicon.py
│   ├── calculate_gan.py
│   └── compare_materials.py
│
├── configs/              # Configuration files
│   ├── dft_params.yaml   # DFT parameters
│   └── kpoints.yaml      # K-point settings
│
└── tests/                # Unit tests
```

## Key Concepts

### 1. K-point Sampling

More k-points = better accuracy but slower:
- **Quick test**: 4×4×4
- **Standard**: 8×8×8
- **High quality**: 12×12×12

### 2. Energy Cutoff

Higher cutoff = better basis set:
- **Standard**: 400 eV
- **High quality**: 500 eV
- **Very high**: 600 eV

### 3. Convergence Testing

Always test convergence:

```python
cutoffs = [300, 400, 500, 600]
for cutoff in cutoffs:
    calc = BandgapCalculator(material='Si', energy_cutoff=cutoff)
    bandgap = calc.calculate_bandgap()
    print(f"{cutoff} eV: {bandgap:.3f} eV")
```

## Adding New Materials

```python
from src.materials import Material

class MyMaterial(Material):
    def __init__(self):
        super().__init__(
            name="My Material",
            structure_type="rocksalt",
            lattice_params={'a': 5.0}
        )

    def get_atoms(self):
        from ase.build import bulk
        return bulk('NaCl', 'rocksalt', a=self.lattice_params['a'])

    @property
    def experimental_bandgap(self):
        return 3.5  # eV
```

## Troubleshooting

### GPAW Not Available

If you see warnings about GPAW:
```bash
# Install GPAW (requires additional dependencies)
pip install gpaw

# Or follow: https://wiki.fysik.dtu.dk/gpaw/install.html
```

### Calculation Too Slow

Reduce computational cost:
1. Lower k-point grid: `kpts=(4,4,4)`
2. Lower energy cutoff: `energy_cutoff=300`
3. Use fewer bands: `nbands=20`

### Memory Issues

For large calculations:
1. Use plane wave mode (default)
2. Reduce k-points
3. Run on HPC cluster

## Next Steps

1. **Read the main README.md** for detailed documentation
2. **Check configs/** for parameter recommendations
3. **Run examples/** to see the code in action
4. **Modify** for your specific materials
5. **Validate** against experimental data

## Getting Help

- Check documentation in `README.md`
- Look at examples in `examples/`
- See test suite in `tests/`
- Read GPAW docs: https://wiki.fysik.dtu.dk/gpaw/

## Citation

If you use this code in your research, please cite:
- GPAW: https://wiki.fysik.dtu.dk/gpaw/cite.html
- ASE: https://wiki.fysik.dtu.dk/ase/about.html

---

**Happy Computing!** 🚀

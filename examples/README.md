# Examples

This directory contains example scripts demonstrating how to use the DFT Bandgap Calculation framework.

## Available Examples

### 1. calculate_silicon.py

Calculate electronic structure and bandgap of Silicon.

```bash
python examples/calculate_silicon.py
```

**What it does:**
- Creates Silicon crystal structure
- Runs DFT ground state calculation
- Calculates bandgap
- Generates DOS plot
- Saves results to JSON

**Expected output:**
- `silicon_structure.png` - Crystal structure visualization
- `silicon_dos.png` - Density of states plot
- `silicon_results.json` - Calculation results

### 2. calculate_gan.py

Calculate electronic structure and bandgap of Gallium Nitride (wurtzite).

```bash
python examples/calculate_gan.py
```

**What it does:**
- Creates GaN wurtzite structure
- Runs DFT calculation with hexagonal k-points
- Calculates direct bandgap
- Generates visualizations

**Expected output:**
- `gan_structure.png` - Wurtzite crystal structure
- `gan_dos.png` - Density of states
- `gan_results.json` - Results summary

### 3. full_band_structure.py

Calculate complete band structure along high-symmetry paths.

```bash
# Default (Silicon)
python examples/full_band_structure.py

# Specify material
python examples/full_band_structure.py GaN

# Skip DOS calculation
python examples/full_band_structure.py Si --no-dos
```

**What it does:**
- Ground state calculation
- Band structure along BZ path
- Optional DOS calculation
- Combined visualization

**Expected output:**
- `{material}_bands.png` - Band structure plot
- `{material}_bands_dos.png` - Combined plot
- `{material}_full_results.json` - Complete results

### 4. compare_materials.py

Compare bandgaps across multiple semiconductor materials.

```bash
# Compare default materials (Si, GaN, GaAs)
python examples/compare_materials.py

# Compare specific materials
python examples/compare_materials.py --materials Si GaN

# Use full calculation settings
python examples/compare_materials.py --full
```

**What it does:**
- Calculates bandgaps for multiple materials
- Compares DFT vs experimental values
- Generates comparison plots
- Shows systematic errors

**Expected output:**
- `bandgap_comparison.png` - Bar chart comparison
- `bandgap_errors.png` - Error analysis plot
- Console table with results

## Usage Tips

### Quick Testing

For quick tests (faster but less accurate):

```python
calc = BandgapCalculator(
    material='Si',
    kpts=(4, 4, 4),      # Reduced k-points
    energy_cutoff=300     # Lower cutoff
)
```

### Production Quality

For publication-quality results:

```python
calc = BandgapCalculator(
    material='Si',
    kpts=(12, 12, 12),    # Dense k-points
    energy_cutoff=500     # High cutoff
)
```

### Custom Materials

Extend with your own materials:

```python
from src.materials import Material
from ase.build import bulk

class MyMaterial(Material):
    def __init__(self):
        super().__init__(
            name="Custom Material",
            structure_type="rocksalt",
            lattice_params={'a': 5.0}
        )

    def get_atoms(self):
        return bulk('MgO', 'rocksalt', a=5.0)

    @property
    def experimental_bandgap(self):
        return 7.8  # eV
```

## Expected Calculation Times

Times are approximate on a modern laptop (Intel i7, 16GB RAM):

| Example | K-points | Time (approx) |
|---------|----------|---------------|
| Silicon (quick) | 4×4×4 | 2-5 min |
| Silicon (standard) | 8×8×8 | 10-20 min |
| GaN (quick) | 4×4×3 | 3-7 min |
| GaN (standard) | 8×8×6 | 15-30 min |
| Full band structure | - | 30-60 min |

**Note:** Times increase dramatically for:
- Hybrid functionals (~100x slower)
- Higher k-point density
- Band structure calculations
- Systems with more atoms

## Understanding the Output

### Console Output

The scripts provide detailed progress information:
- Structure information
- Calculation parameters
- Convergence status
- Final results and comparison

### JSON Results

Results are saved in JSON format:

```json
{
  "material": "Silicon",
  "xc_functional": "PBE",
  "energy_cutoff": 400,
  "kpts": [8, 8, 8],
  "total_energy": -212.34,
  "calculated_bandgap": 0.62,
  "experimental_bandgap": 1.12,
  "band_type": "indirect"
}
```

### Plots

Generated plots include:
- Crystal structures (3D visualization)
- Density of states
- Band structures along k-paths
- Comparison bar charts

## Troubleshooting

### "GPAW not available"

Install GPAW:
```bash
pip install gpaw
# Or see: https://wiki.fysik.dtu.dk/gpaw/install.html
```

### Calculation hangs

Reduce computational cost:
```python
# Use smaller k-point grid
calc = BandgapCalculator(material='Si', kpts=(2, 2, 2))
```

### Out of memory

For large calculations:
1. Close other applications
2. Reduce k-points or bands
3. Run on HPC cluster

### Wrong bandgap values

Remember: PBE underestimates bandgaps!
- Si: Expect ~0.6 eV (not 1.12 eV)
- GaN: Expect ~1.9 eV (not 3.4 eV)
- This is normal DFT behavior

## Customization

### Modify DFT Parameters

Edit the calculator parameters:

```python
calc = BandgapCalculator(
    material='Si',
    xc='PBE',              # Try: 'LDA', 'RPBE', etc.
    energy_cutoff=500,     # Increase for accuracy
    kpts=(10, 10, 10),     # Denser sampling
    nbands=40,             # More bands
)
```

### Change Visualization

Modify plotting functions:

```python
from src.visualization import plot_dos

fig, ax = plot_dos(
    energies, dos_values,
    xlim=(-5, 10),         # Custom energy range
    title="My Custom Title",
    save_file='my_dos.png'
)
```

## Next Steps

1. Run the examples to familiarize yourself with the workflow
2. Modify parameters to see their effects
3. Add your own materials
4. Perform convergence tests
5. Compare with experimental data

## References

- GPAW Tutorial: https://wiki.fysik.dtu.dk/gpaw/tutori als/
- ASE Documentation: https://wiki.fysik.dtu.dk/ase/
- DFT Bandgap Problem: Phys. Rev. Lett. 51, 1888 (1983)

---

For more information, see the main README.md in the repository root.

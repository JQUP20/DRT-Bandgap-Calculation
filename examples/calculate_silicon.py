#!/usr/bin/env python3
"""
Silicon Bandgap Calculation Example

This script demonstrates how to calculate the electronic structure and
bandgap of Silicon using DFT with the PBE functional.

Expected Results:
- Experimental bandgap: 1.12 eV (indirect)
- DFT-PBE typically gives: ~0.6 eV (underestimation is expected)
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.calculator import BandgapCalculator
from src.materials import get_silicon
from src.visualization import plot_dos, plot_crystal_structure
import matplotlib.pyplot as plt


def main():
    """Run Silicon bandgap calculation"""

    print("\n" + "="*70)
    print("  Silicon (Si) - Electronic Structure and Bandgap Calculation")
    print("="*70 + "\n")

    # Get Silicon material information
    silicon = get_silicon()
    print(f"Material: {silicon.name}")
    print(f"Structure: {silicon.structure_type}")
    print(f"Lattice parameter: {silicon.lattice_params['a']:.3f} Å")
    print(f"Experimental bandgap: {silicon.experimental_bandgap:.2f} eV ({silicon.band_type})")
    print(f"Band path for calculation: {silicon.get_band_path()}")
    print()

    # Visualize crystal structure
    atoms = silicon.get_atoms()
    print("Visualizing crystal structure...")
    try:
        fig, ax = plot_crystal_structure(atoms, rotation='10x,10y,0z')
        if fig:
            plt.savefig('silicon_structure.png', dpi=150)
            print("✓ Crystal structure saved to: silicon_structure.png\n")
    except Exception as e:
        print(f"Note: Could not visualize structure: {e}\n")

    # Setup DFT calculator
    print("Setting up DFT calculation...")
    print("  XC functional: PBE")
    print("  Energy cutoff: 400 eV")
    print("  K-point grid: 6x6x6 (for faster example)")
    print()

    calc = BandgapCalculator(
        material='Si',
        xc='PBE',
        energy_cutoff=400,  # eV
        kpts=(6, 6, 6),     # Reduced for faster calculation
        nbands=None,        # Automatic
    )

    # Note about calculation time
    print("="*70)
    print("NOTE: Full DFT calculations can take significant time!")
    print("      For a quick test, the calculator will use reduced settings.")
    print("      For production calculations, increase k-points to (8,8,8) or higher")
    print("      and energy cutoff to 500 eV.")
    print("="*70 + "\n")

    try:
        # Run ground state calculation
        print("Starting ground state calculation...")
        results = calc.calculate_ground_state()

        # Calculate bandgap
        print("\nCalculating bandgap...")
        bandgap = calc.calculate_bandgap()

        # Get results summary
        print("\n" + "="*70)
        print("  CALCULATION RESULTS SUMMARY")
        print("="*70)

        summary = calc.get_results_summary()
        for key, value in summary.items():
            if isinstance(value, float):
                print(f"  {key:.<40} {value:.4f}")
            else:
                print(f"  {key:.<40} {value}")

        print("="*70 + "\n")

        # Save results
        calc.save_results('silicon_results.json')

        # Calculate and plot DOS (if possible)
        print("\nAttempting to calculate Density of States...")
        try:
            energies, dos_values = calc.calculate_dos(npts=500, width=0.1)

            if energies is not None:
                fig, ax = plot_dos(
                    energies,
                    dos_values,
                    fermi_level=0.0,
                    title='Silicon Density of States',
                    xlim=(-10, 10)
                )
                plt.savefig('silicon_dos.png', dpi=300)
                print("✓ DOS plot saved to: silicon_dos.png")
        except Exception as e:
            print(f"Note: DOS calculation skipped: {e}")

        print("\n" + "="*70)
        print("  INTERPRETATION")
        print("="*70)
        print(f"  Silicon has an indirect bandgap at the Gamma-X points.")
        print(f"  DFT-PBE typically underestimates the bandgap by ~40-50%.")
        print(f"  For more accurate results, consider using:")
        print(f"    - Hybrid functionals (HSE06, PBE0)")
        print(f"    - GW approximation")
        print(f"    - Meta-GGA functionals (TB-mBJ)")
        print("="*70 + "\n")

    except Exception as e:
        print(f"\n✗ Calculation failed: {e}")
        print("\nThis example requires GPAW to be installed.")
        print("If GPAW is not available, the code structure and workflow")
        print("are still demonstrated above.\n")
        return 1

    print("Calculation completed successfully!\n")
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)

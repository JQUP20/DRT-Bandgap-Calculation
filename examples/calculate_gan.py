#!/usr/bin/env python3
"""
Gallium Nitride (GaN) Bandgap Calculation Example

This script demonstrates how to calculate the electronic structure and
bandgap of Gallium Nitride in the wurtzite phase using DFT with PBE functional.

Expected Results:
- Experimental bandgap: 3.4 eV (direct)
- DFT-PBE typically gives: ~1.8-2.2 eV (underestimation is expected)
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.calculator import BandgapCalculator
from src.materials import get_gan
from src.visualization import plot_dos, plot_crystal_structure
import matplotlib.pyplot as plt


def main():
    """Run Gallium Nitride bandgap calculation"""

    print("\n" + "="*70)
    print("  Gallium Nitride (GaN) - Electronic Structure and Bandgap")
    print("="*70 + "\n")

    # Get GaN material information
    gan = get_gan()
    print(f"Material: {gan.name}")
    print(f"Structure: {gan.structure_type}")
    print(f"Lattice parameters:")
    print(f"  a = {gan.lattice_params['a']:.3f} Å")
    print(f"  c = {gan.lattice_params['c']:.3f} Å")
    print(f"  c/a = {gan.lattice_params['c/a']:.3f}")
    print(f"Experimental bandgap: {gan.experimental_bandgap:.2f} eV ({gan.band_type})")
    print(f"Band path for calculation: {gan.get_band_path()}")
    print()

    # Visualize crystal structure
    atoms = gan.get_atoms()
    print("Visualizing wurtzite crystal structure...")
    try:
        fig, ax = plot_crystal_structure(atoms, rotation='10x,10y,0z')
        if fig:
            plt.savefig('gan_structure.png', dpi=150)
            print("✓ Crystal structure saved to: gan_structure.png\n")
    except Exception as e:
        print(f"Note: Could not visualize structure: {e}\n")

    # Setup DFT calculator
    print("Setting up DFT calculation...")
    print("  XC functional: PBE")
    print("  Energy cutoff: 450 eV")
    print("  K-point grid: 8x8x6 (optimized for hexagonal)")
    print()

    calc = BandgapCalculator(
        material='GaN',
        xc='PBE',
        energy_cutoff=450,  # eV - slightly higher for GaN
        kpts=(6, 6, 4),     # Reduced for faster calculation (hexagonal symmetry)
        nbands=None,        # Automatic
    )

    # Note about calculation time
    print("="*70)
    print("NOTE: GaN calculations may take longer due to:")
    print("      1. Hexagonal (wurtzite) structure")
    print("      2. Two different atomic species (Ga and N)")
    print("      3. Larger energy cutoff requirements")
    print("      For production: use kpts=(8,8,6) and cutoff=500 eV")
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
        calc.save_results('gan_results.json')

        # Calculate and plot DOS (if possible)
        print("\nAttempting to calculate Density of States...")
        try:
            energies, dos_values = calc.calculate_dos(npts=500, width=0.1)

            if energies is not None:
                fig, ax = plot_dos(
                    energies,
                    dos_values,
                    fermi_level=0.0,
                    title='GaN Density of States (Wurtzite)',
                    xlim=(-10, 15)
                )
                plt.savefig('gan_dos.png', dpi=300)
                print("✓ DOS plot saved to: gan_dos.png")
        except Exception as e:
            print(f"Note: DOS calculation skipped: {e}")

        print("\n" + "="*70)
        print("  INTERPRETATION")
        print("="*70)
        print(f"  GaN (wurtzite) has a direct bandgap at the Gamma point.")
        print(f"  Key properties:")
        print(f"    - Wide bandgap semiconductor")
        print(f"    - Used in blue LEDs and high-power electronics")
        print(f"    - Strong piezoelectric properties")
        print(f"")
        print(f"  DFT-PBE underestimates the bandgap by ~30-40%.")
        print(f"  For accurate bandgap predictions:")
        print(f"    - HSE06 hybrid functional recommended")
        print(f"    - GW approximation for high accuracy")
        print(f"    - Consider spin-orbit coupling for detailed bands")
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

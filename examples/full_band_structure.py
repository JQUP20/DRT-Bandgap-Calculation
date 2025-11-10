#!/usr/bin/env python3
"""
Full Band Structure Calculation Example

This script demonstrates how to calculate complete electronic band structures
along high-symmetry paths in the Brillouin zone.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.calculator import BandgapCalculator
from src.materials import get_material
from src.visualization import plot_band_structure, plot_band_structure_and_dos
import matplotlib.pyplot as plt
import argparse


def calculate_full_band_structure(material_name='Si', include_dos=True):
    """
    Calculate full band structure for a given material

    Args:
        material_name (str): Material to calculate ('Si', 'GaN', 'GaAs')
        include_dos (bool): Also calculate density of states
    """

    print("\n" + "="*70)
    print(f"  Full Band Structure Calculation: {material_name}")
    print("="*70 + "\n")

    # Get material
    material = get_material(material_name)

    print(f"Material: {material.name}")
    print(f"Structure: {material.structure_type}")
    print(f"Expected bandgap: {material.experimental_bandgap} eV ({material.band_type})")
    print()

    # Setup calculator with optimized parameters
    print("Setting up DFT calculator...")

    # Get material-specific k-points
    kpts = material.get_optimized_kpoints()['scf']

    calc = BandgapCalculator(
        material=material_name,
        xc='PBE',
        energy_cutoff=500,  # Higher cutoff for accuracy
        kpts=kpts,
        nbands='auto',  # Automatic band count
    )

    print(f"K-point sampling: {kpts}")
    print(f"Band path: {material.get_band_path()}")
    print()

    try:
        # Step 1: Ground state
        print("Step 1/4: Ground state calculation...")
        calc.calculate_ground_state()

        # Step 2: Bandgap
        print("\nStep 2/4: Bandgap calculation...")
        bandgap = calc.calculate_bandgap()

        # Step 3: Band structure
        print("\nStep 3/4: Band structure along high-symmetry path...")
        band_structure = calc.calculate_band_structure(
            save_file=f'{material_name}_bandstructure.json'
        )

        # Step 4: DOS (optional)
        dos_energies, dos_values = None, None
        if include_dos:
            print("\nStep 4/4: Density of States calculation...")
            dos_energies, dos_values = calc.calculate_dos(npts=1000, width=0.05)

        # Visualization
        print("\nGenerating plots...")

        # Plot band structure only
        if band_structure is not None:
            fig1, ax1 = plot_band_structure(
                band_structure,
                title=f'{material.name} Band Structure (DFT-PBE)',
                ylim=(-10, 10),
                save_file=f'{material_name}_bands.png'
            )

        # Combined band structure and DOS
        if band_structure is not None and dos_energies is not None:
            fig2, axes = plot_band_structure_and_dos(
                band_structure,
                dos_energies,
                dos_values,
                ylim=(-10, 10),
                title=f'{material.name} Electronic Structure',
                save_file=f'{material_name}_bands_dos.png'
            )

        # Save results
        calc.save_results(f'{material_name}_full_results.json')

        # Summary
        print("\n" + "="*70)
        print("  BAND STRUCTURE ANALYSIS")
        print("="*70)
        print(f"  Material: {material.name}")
        print(f"  DFT-PBE Bandgap: {bandgap:.3f} eV")
        print(f"  Experimental: {material.experimental_bandgap:.3f} eV")
        print(f"  Error: {abs(bandgap - material.experimental_bandgap):.3f} eV")
        print(f"  Band type: {material.band_type}")
        print("="*70 + "\n")

        print("✓ Full calculation completed successfully!")
        print(f"  Output files:")
        print(f"    - {material_name}_bands.png")
        print(f"    - {material_name}_bands_dos.png (if DOS calculated)")
        print(f"    - {material_name}_full_results.json")
        print()

        return 0

    except Exception as e:
        print(f"\n✗ Calculation failed: {e}")
        print("\nNote: This example requires GPAW to be properly installed.")
        return 1


def main():
    """Main function with argument parsing"""

    parser = argparse.ArgumentParser(
        description='Calculate full band structure for semiconductor materials'
    )
    parser.add_argument(
        'material',
        type=str,
        nargs='?',
        default='Si',
        choices=['Si', 'GaN', 'GaAs'],
        help='Material to calculate (default: Si)'
    )
    parser.add_argument(
        '--no-dos',
        action='store_true',
        help='Skip DOS calculation'
    )

    args = parser.parse_args()

    return calculate_full_band_structure(
        material_name=args.material,
        include_dos=not args.no_dos
    )


if __name__ == "__main__":
    sys.exit(main())

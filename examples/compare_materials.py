#!/usr/bin/env python3
"""
Material Comparison Example

Calculate and compare bandgaps across multiple semiconductor materials.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.calculator import BandgapCalculator
from src.materials import get_material
from src.visualization import plot_comparison
import matplotlib.pyplot as plt


def compare_materials(materials=['Si', 'GaN', 'GaAs'], quick_mode=True):
    """
    Compare bandgaps across multiple materials

    Args:
        materials (list): List of material names
        quick_mode (bool): Use reduced settings for faster calculation
    """

    print("\n" + "="*70)
    print("  Semiconductor Bandgap Comparison")
    print("="*70 + "\n")

    results_data = {}

    for mat_name in materials:
        print(f"\n{'─'*70}")
        print(f"Calculating: {mat_name}")
        print(f"{'─'*70}\n")

        material = get_material(mat_name)

        # Setup calculator
        kpts = (4, 4, 4) if quick_mode else material.get_optimized_kpoints()['scf']

        calc = BandgapCalculator(
            material=mat_name,
            xc='PBE',
            energy_cutoff=400 if quick_mode else 500,
            kpts=kpts,
        )

        try:
            # Run calculation
            calc.calculate_ground_state()
            bandgap = calc.calculate_bandgap()

            # Store results
            results_data[mat_name] = {
                'calculated_bandgap': bandgap,
                'experimental_bandgap': material.experimental_bandgap,
                'band_type': material.band_type,
                'structure': material.structure_type,
                'error_abs': abs(bandgap - material.experimental_bandgap),
                'error_rel': abs(bandgap - material.experimental_bandgap) / material.experimental_bandgap * 100
            }

        except Exception as e:
            print(f"Warning: Could not calculate {mat_name}: {e}")
            results_data[mat_name] = {
                'calculated_bandgap': 0.0,
                'experimental_bandgap': material.experimental_bandgap,
                'band_type': material.band_type,
                'structure': material.structure_type,
            }

    # Print comparison table
    print("\n" + "="*70)
    print("  BANDGAP COMPARISON TABLE")
    print("="*70)
    print(f"{'Material':<12} {'Structure':<12} {'Type':<10} {'DFT-PBE':<10} {'Expt.':<10} {'Error':<10}")
    print("─"*70)

    for mat_name, data in results_data.items():
        print(f"{mat_name:<12} {data['structure']:<12} {data['band_type']:<10} "
              f"{data['calculated_bandgap']:<10.3f} {data['experimental_bandgap']:<10.3f} "
              f"{data.get('error_rel', 0.0):<10.1f}%")

    print("="*70 + "\n")

    # Visualization
    print("Generating comparison plots...")

    fig, ax = plot_comparison(
        results_data,
        property_name='bandgap',
        title='Semiconductor Bandgap Comparison: DFT-PBE vs Experiment',
        save_file='bandgap_comparison.png'
    )

    # Additional analysis plot
    fig2, ax2 = plt.subplots(figsize=(10, 6))

    materials_list = list(results_data.keys())
    errors = [results_data[m].get('error_abs', 0.0) for m in materials_list]

    ax2.bar(materials_list, errors, color='coral', alpha=0.7)
    ax2.set_ylabel('Absolute Error (eV)', fontsize=12)
    ax2.set_xlabel('Material', fontsize=12)
    ax2.set_title('DFT-PBE Bandgap Errors', fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3, axis='y')

    for i, (mat, err) in enumerate(zip(materials_list, errors)):
        ax2.text(i, err, f'{err:.2f}', ha='center', va='bottom')

    plt.tight_layout()
    plt.savefig('bandgap_errors.png', dpi=300)

    print("✓ Comparison plots saved:")
    print("  - bandgap_comparison.png")
    print("  - bandgap_errors.png")

    print("\n" + "="*70)
    print("  KEY OBSERVATIONS")
    print("="*70)
    print("  1. DFT-PBE systematically underestimates bandgaps")
    print("  2. Error is larger for wide-bandgap materials (GaN)")
    print("  3. Relative error typically 30-50% for semiconductors")
    print("  4. For accurate bandgaps, use hybrid functionals or GW")
    print("="*70 + "\n")

    return results_data


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description='Compare bandgaps across semiconductor materials'
    )
    parser.add_argument(
        '--materials',
        type=str,
        nargs='+',
        default=['Si', 'GaN', 'GaAs'],
        help='Materials to compare'
    )
    parser.add_argument(
        '--full',
        action='store_true',
        help='Use full calculation settings (slower but more accurate)'
    )

    args = parser.parse_args()

    results = compare_materials(
        materials=args.materials,
        quick_mode=not args.full
    )

    sys.exit(0)

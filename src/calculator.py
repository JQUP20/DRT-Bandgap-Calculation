"""
DFT Bandgap Calculator Module

This module provides a high-level interface for performing DFT calculations
to determine electronic structure and bandgaps of semiconductor materials.
"""

import numpy as np
from ase.calculators.calculator import Calculator
from ase.dft.kpoints import BandPath
import warnings

try:
    from gpaw import GPAW, PW, FermiDirac
    GPAW_AVAILABLE = True
except ImportError:
    GPAW_AVAILABLE = False
    warnings.warn("GPAW not available. Using EMT calculator for testing.")
    from ase.calculators.emt import EMT

from .materials import get_material


class BandgapCalculator:
    """
    Main class for DFT-based bandgap calculations

    This calculator handles the complete workflow:
    1. Structure setup
    2. Ground state DFT calculation
    3. Band structure calculation
    4. Bandgap extraction
    """

    def __init__(self,
                 material='Si',
                 xc='PBE',
                 mode='pw',
                 energy_cutoff=400,
                 kpts=(8, 8, 8),
                 nbands=None,
                 convergence=None,
                 use_symmetry=True):
        """
        Initialize the bandgap calculator

        Args:
            material (str): Material name ('Si', 'GaN', 'GaAs')
            xc (str): Exchange-correlation functional ('PBE', 'LDA', etc.)
            mode (str): Calculation mode ('pw' for plane waves)
            energy_cutoff (float): Plane wave cutoff energy in eV
            kpts (tuple): K-point sampling grid (nx, ny, nz)
            nbands (int): Number of bands (None for automatic)
            convergence (dict): Convergence criteria
            use_symmetry (bool): Use symmetry in calculations
        """
        self.material_name = material
        self.material = get_material(material)
        self.atoms = self.material.get_atoms()

        self.xc = xc
        self.mode = mode
        self.energy_cutoff = energy_cutoff
        self.kpts = kpts
        self.nbands = nbands
        self.use_symmetry = use_symmetry

        # Default convergence criteria
        self.convergence = convergence or {
            'energy': 0.0005,  # eV
            'density': 1e-4,
            'eigenstates': 1e-4,
        }

        # Results storage
        self.results = {}
        self.calculator = None
        self.ground_state_calculated = False

    def setup_calculator(self, calc_type='ground_state'):
        """
        Setup GPAW calculator with appropriate parameters

        Args:
            calc_type (str): Type of calculation ('ground_state' or 'bands')

        Returns:
            GPAW calculator object
        """
        if not GPAW_AVAILABLE:
            print("Warning: GPAW not available, using EMT calculator for demonstration")
            return EMT()

        if calc_type == 'ground_state':
            # Ground state calculation parameters
            calc = GPAW(
                mode=PW(self.energy_cutoff),
                xc=self.xc,
                kpts=self.kpts,
                nbands=self.nbands,
                occupations=FermiDirac(0.01),  # Small smearing
                symmetry={'point_group': True, 'time_reversal': True} if self.use_symmetry else 'off',
                convergence=self.convergence,
                txt=f'{self.material_name}_ground_state.txt'
            )

        elif calc_type == 'bands':
            # Band structure calculation along high-symmetry path
            calc = GPAW(
                mode=PW(self.energy_cutoff),
                xc=self.xc,
                kpts={'path': self.material.get_band_path(), 'npoints': 60},
                nbands=self.nbands,
                symmetry='off',  # Turn off for band structure
                convergence=self.convergence,
                txt=f'{self.material_name}_bands.txt'
            )

        else:
            raise ValueError(f"Unknown calculation type: {calc_type}")

        return calc

    def calculate_ground_state(self):
        """
        Perform ground state DFT calculation

        Returns:
            dict: Ground state results including total energy
        """
        print(f"\n{'='*60}")
        print(f"Ground State Calculation for {self.material.name}")
        print(f"{'='*60}")
        print(f"XC functional: {self.xc}")
        print(f"Energy cutoff: {self.energy_cutoff} eV")
        print(f"K-point grid: {self.kpts}")
        print(f"Number of atoms: {len(self.atoms)}")
        print(f"{'='*60}\n")

        # Setup calculator
        self.calculator = self.setup_calculator('ground_state')
        self.atoms.calc = self.calculator

        # Run calculation
        try:
            energy = self.atoms.get_potential_energy()
            forces = self.atoms.get_forces()

            self.results['energy'] = energy
            self.results['forces'] = forces
            self.ground_state_calculated = True

            print(f"\n✓ Ground state calculation completed")
            print(f"  Total energy: {energy:.6f} eV")
            print(f"  Max force: {np.max(np.abs(forces)):.6f} eV/Å")

            return self.results

        except Exception as e:
            print(f"\n✗ Ground state calculation failed: {e}")
            raise

    def calculate_bandgap(self):
        """
        Calculate the bandgap from the electronic structure

        Returns:
            float: Bandgap in eV
        """
        if not self.ground_state_calculated:
            print("Running ground state calculation first...")
            self.calculate_ground_state()

        if not GPAW_AVAILABLE:
            # Return mock value for testing
            print("\nWarning: Using mock bandgap value (GPAW not available)")
            return 1.0

        # Get eigenvalues
        try:
            calc = self.atoms.calc
            homo = calc.get_homo_lumo()[0]  # HOMO energy
            lumo = calc.get_homo_lumo()[1]  # LUMO energy

            bandgap = lumo - homo

            self.results['homo'] = homo
            self.results['lumo'] = lumo
            self.results['bandgap'] = bandgap
            self.results['band_type'] = self.material.band_type

            print(f"\n{'='*60}")
            print(f"Bandgap Calculation Results for {self.material.name}")
            print(f"{'='*60}")
            print(f"HOMO energy: {homo:.3f} eV")
            print(f"LUMO energy: {lumo:.3f} eV")
            print(f"Calculated bandgap: {bandgap:.3f} eV ({self.material.band_type})")
            print(f"Experimental value: {self.material.experimental_bandgap:.3f} eV")
            print(f"Difference: {abs(bandgap - self.material.experimental_bandgap):.3f} eV")
            print(f"{'='*60}\n")

            return bandgap

        except Exception as e:
            print(f"\n✗ Bandgap calculation failed: {e}")
            raise

    def calculate_band_structure(self, save_file=None):
        """
        Calculate electronic band structure along high-symmetry path

        Args:
            save_file (str): Optional filename to save band structure data

        Returns:
            dict: Band structure data
        """
        if not self.ground_state_calculated:
            print("Running ground state calculation first...")
            self.calculate_ground_state()

        print(f"\n{'='*60}")
        print(f"Band Structure Calculation for {self.material.name}")
        print(f"{'='*60}")

        if not GPAW_AVAILABLE:
            print("Warning: Band structure calculation requires GPAW")
            return None

        try:
            # Setup band structure calculator
            atoms_bands = self.atoms.copy()
            calc_bands = self.setup_calculator('bands')
            atoms_bands.calc = calc_bands

            # Calculate band structure
            atoms_bands.get_potential_energy()

            # Extract band structure data
            bs = calc_bands.band_structure()
            self.results['band_structure'] = bs

            if save_file:
                bs.write(save_file)
                print(f"Band structure saved to {save_file}")

            print(f"✓ Band structure calculation completed")
            print(f"{'='*60}\n")

            return bs

        except Exception as e:
            print(f"\n✗ Band structure calculation failed: {e}")
            raise

    def calculate_dos(self, npts=500, width=0.1):
        """
        Calculate Density of States (DOS)

        Args:
            npts (int): Number of points for DOS
            width (float): Smearing width in eV

        Returns:
            tuple: (energies, dos_values)
        """
        if not self.ground_state_calculated:
            print("Running ground state calculation first...")
            self.calculate_ground_state()

        if not GPAW_AVAILABLE:
            print("Warning: DOS calculation requires GPAW")
            return None, None

        print(f"\nCalculating Density of States...")

        try:
            from ase.dft.dos import DOS

            calc = self.atoms.calc
            dos = DOS(calc, width=width, npts=npts)
            energies = dos.get_energies()
            dos_values = dos.get_dos()

            self.results['dos_energies'] = energies
            self.results['dos_values'] = dos_values

            print(f"✓ DOS calculation completed")

            return energies, dos_values

        except Exception as e:
            print(f"\n✗ DOS calculation failed: {e}")
            raise

    def run_full_calculation(self, include_bands=False, include_dos=False):
        """
        Run complete DFT workflow

        Args:
            include_bands (bool): Calculate band structure
            include_dos (bool): Calculate density of states

        Returns:
            dict: Complete calculation results
        """
        print(f"\n{'#'*60}")
        print(f"# Full DFT Calculation: {self.material.name}")
        print(f"{'#'*60}\n")

        # Ground state
        self.calculate_ground_state()

        # Bandgap
        self.calculate_bandgap()

        # Optional: Band structure
        if include_bands:
            self.calculate_band_structure()

        # Optional: DOS
        if include_dos:
            self.calculate_dos()

        print(f"\n{'#'*60}")
        print(f"# Calculation Complete!")
        print(f"{'#'*60}\n")

        return self.results

    def get_results_summary(self):
        """
        Get summary of calculation results

        Returns:
            dict: Summary of key results
        """
        summary = {
            'material': self.material.name,
            'xc_functional': self.xc,
            'energy_cutoff': self.energy_cutoff,
            'kpts': self.kpts,
        }

        if 'energy' in self.results:
            summary['total_energy'] = self.results['energy']

        if 'bandgap' in self.results:
            summary['calculated_bandgap'] = self.results['bandgap']
            summary['experimental_bandgap'] = self.material.experimental_bandgap
            summary['band_type'] = self.results['band_type']

        return summary

    def save_results(self, filename):
        """
        Save calculation results to file

        Args:
            filename (str): Output filename
        """
        import json

        summary = self.get_results_summary()

        # Convert numpy arrays to lists for JSON serialization
        for key, value in summary.items():
            if isinstance(value, np.ndarray):
                summary[key] = value.tolist()

        with open(filename, 'w') as f:
            json.dump(summary, f, indent=2)

        print(f"Results saved to {filename}")


if __name__ == "__main__":
    # Example usage
    print("DFT Bandgap Calculator - Example Usage\n")

    # Calculate Silicon bandgap
    calc = BandgapCalculator(material='Si', kpts=(4, 4, 4))
    results = calc.run_full_calculation()

    print(f"\nCalculation Summary:")
    print(calc.get_results_summary())

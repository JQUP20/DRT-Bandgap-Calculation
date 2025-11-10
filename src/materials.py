"""
Material Structure Definitions for DFT Bandgap Calculations

This module provides functions to create atomic structures for various
semiconductor materials using the Atomic Simulation Environment (ASE).
"""

from ase import Atoms
from ase.build import bulk
import numpy as np


class Material:
    """Base class for material definitions"""

    def __init__(self, name, structure_type, lattice_params):
        self.name = name
        self.structure_type = structure_type
        self.lattice_params = lattice_params

    def get_atoms(self):
        """Return ASE Atoms object for the material"""
        raise NotImplementedError("Subclasses must implement get_atoms()")


class Silicon(Material):
    """Silicon (Si) - Diamond cubic structure"""

    def __init__(self):
        super().__init__(
            name="Silicon",
            structure_type="diamond",
            lattice_params={'a': 5.431}  # Angstroms
        )

    def get_atoms(self):
        """
        Create Silicon crystal structure

        Returns:
            ASE Atoms object representing Si in diamond cubic structure
        """
        # Create diamond structure using ASE
        atoms = bulk('Si', 'diamond', a=self.lattice_params['a'])
        return atoms

    def get_optimized_kpoints(self):
        """Return recommended k-point sampling for convergence"""
        return {
            'scf': (8, 8, 8),           # Self-consistent field calculation
            'dos': (12, 12, 12),         # Density of states
            'bands': None                # Use high-symmetry path
        }

    def get_band_path(self):
        """Return high-symmetry k-point path for band structure"""
        # Standard path for FCC lattice: Gamma-X-W-K-Gamma-L-U-W-L-K|U-X
        return 'GXWKGLUWLK'

    @property
    def experimental_bandgap(self):
        """Experimental bandgap (indirect) at 300K"""
        return 1.12  # eV

    @property
    def band_type(self):
        """Type of bandgap"""
        return "indirect"


class GalliumNitride(Material):
    """Gallium Nitride (GaN) - Wurtzite structure"""

    def __init__(self):
        super().__init__(
            name="Gallium Nitride",
            structure_type="wurtzite",
            lattice_params={
                'a': 3.189,  # Angstroms
                'c': 5.185,  # Angstroms
                'c/a': 1.626
            }
        )

    def get_atoms(self):
        """
        Create GaN crystal structure in wurtzite phase

        Returns:
            ASE Atoms object representing GaN in wurtzite structure
        """
        a = self.lattice_params['a']
        c = self.lattice_params['c']

        # Create wurtzite structure
        # Wurtzite has hexagonal symmetry with two atoms per primitive cell
        atoms = bulk('GaN', 'wurtzite', a=a, c=c)

        return atoms

    def get_optimized_kpoints(self):
        """Return recommended k-point sampling for convergence"""
        return {
            'scf': (8, 8, 6),            # Different for hexagonal c-axis
            'dos': (12, 12, 8),
            'bands': None
        }

    def get_band_path(self):
        """Return high-symmetry k-point path for wurtzite band structure"""
        # Standard path for hexagonal lattice
        return 'GMKGALHA'

    @property
    def experimental_bandgap(self):
        """Experimental bandgap (direct) at 300K"""
        return 3.4  # eV

    @property
    def band_type(self):
        """Type of bandgap"""
        return "direct"


class GalliumArsenide(Material):
    """Gallium Arsenide (GaAs) - Zinc blende structure"""

    def __init__(self):
        super().__init__(
            name="Gallium Arsenide",
            structure_type="zincblende",
            lattice_params={'a': 5.653}  # Angstroms
        )

    def get_atoms(self):
        """Create GaAs crystal structure"""
        atoms = bulk('GaAs', 'zincblende', a=self.lattice_params['a'])
        return atoms

    def get_optimized_kpoints(self):
        """Return recommended k-point sampling"""
        return {
            'scf': (8, 8, 8),
            'dos': (12, 12, 12),
            'bands': None
        }

    def get_band_path(self):
        """Return high-symmetry k-point path"""
        return 'GXWKGLUWLK'

    @property
    def experimental_bandgap(self):
        """Experimental bandgap (direct) at 300K"""
        return 1.42  # eV

    @property
    def band_type(self):
        """Type of bandgap"""
        return "direct"


# Factory function to get material objects
def get_material(material_name):
    """
    Factory function to create material objects

    Args:
        material_name (str): Name of the material ('Si', 'GaN', 'GaAs')

    Returns:
        Material object
    """
    materials = {
        'Si': Silicon,
        'Silicon': Silicon,
        'GaN': GalliumNitride,
        'Gallium Nitride': GalliumNitride,
        'GaAs': GalliumArsenide,
        'Gallium Arsenide': GalliumArsenide,
    }

    if material_name not in materials:
        raise ValueError(f"Material '{material_name}' not recognized. "
                        f"Available materials: {list(materials.keys())}")

    return materials[material_name]()


# Convenience functions
def get_silicon():
    """Get Silicon material object"""
    return Silicon()


def get_gan():
    """Get Gallium Nitride material object"""
    return GalliumNitride()


def get_gaas():
    """Get Gallium Arsenide material object"""
    return GalliumArsenide()


def print_material_info(material):
    """
    Print information about a material

    Args:
        material: Material object
    """
    print(f"\n{'='*60}")
    print(f"Material: {material.name}")
    print(f"{'='*60}")
    print(f"Structure Type: {material.structure_type}")
    print(f"Lattice Parameters: {material.lattice_params}")
    print(f"Experimental Bandgap: {material.experimental_bandgap} eV ({material.band_type})")
    print(f"Optimized K-points (SCF): {material.get_optimized_kpoints()['scf']}")
    print(f"Band Path: {material.get_band_path()}")

    atoms = material.get_atoms()
    print(f"\nAtomic Structure:")
    print(f"  Chemical Formula: {atoms.get_chemical_formula()}")
    print(f"  Number of atoms: {len(atoms)}")
    print(f"  Cell volume: {atoms.get_volume():.3f} Å³")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    # Example usage
    print("Available Materials for DFT Bandgap Calculations\n")

    for mat_name in ['Si', 'GaN', 'GaAs']:
        material = get_material(mat_name)
        print_material_info(material)

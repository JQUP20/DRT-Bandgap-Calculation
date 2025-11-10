"""
Unit tests for DFT Bandgap Calculator

These tests verify the basic functionality without running expensive DFT calculations.
"""

import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.materials import get_material, Silicon, GalliumNitride, get_silicon, get_gan
from src.calculator import BandgapCalculator


class TestMaterials:
    """Test material definitions"""

    def test_get_silicon(self):
        """Test Silicon material creation"""
        si = get_silicon()
        assert si.name == "Silicon"
        assert si.structure_type == "diamond"
        assert si.experimental_bandgap == 1.12
        assert si.band_type == "indirect"

    def test_get_gan(self):
        """Test GaN material creation"""
        gan = get_gan()
        assert gan.name == "Gallium Nitride"
        assert gan.structure_type == "wurtzite"
        assert gan.experimental_bandgap == 3.4
        assert gan.band_type == "direct"

    def test_get_material_factory(self):
        """Test material factory function"""
        si = get_material('Si')
        assert isinstance(si, Silicon)

        gan = get_material('GaN')
        assert isinstance(gan, GalliumNitride)

    def test_invalid_material(self):
        """Test that invalid material raises error"""
        with pytest.raises(ValueError):
            get_material('InvalidMaterial')

    def test_silicon_atoms(self):
        """Test Silicon atomic structure"""
        si = get_silicon()
        atoms = si.get_atoms()
        assert len(atoms) == 2  # Primitive cell has 2 atoms
        assert atoms.get_chemical_formula() == 'Si2'

    def test_gan_atoms(self):
        """Test GaN atomic structure"""
        gan = get_gan()
        atoms = gan.get_atoms()
        assert 'Ga' in atoms.get_chemical_symbols()
        assert 'N' in atoms.get_chemical_symbols()

    def test_kpoint_recommendations(self):
        """Test k-point recommendations"""
        si = get_silicon()
        kpts = si.get_optimized_kpoints()
        assert 'scf' in kpts
        assert 'dos' in kpts
        assert 'bands' in kpts
        assert isinstance(kpts['scf'], tuple)
        assert len(kpts['scf']) == 3


class TestCalculator:
    """Test bandgap calculator"""

    def test_calculator_initialization(self):
        """Test calculator can be initialized"""
        calc = BandgapCalculator(material='Si')
        assert calc.material_name == 'Si'
        assert calc.xc == 'PBE'
        assert calc.energy_cutoff == 400

    def test_calculator_custom_params(self):
        """Test calculator with custom parameters"""
        calc = BandgapCalculator(
            material='GaN',
            xc='LDA',
            energy_cutoff=500,
            kpts=(10, 10, 8)
        )
        assert calc.material_name == 'GaN'
        assert calc.xc == 'LDA'
        assert calc.energy_cutoff == 500
        assert calc.kpts == (10, 10, 8)

    def test_calculator_atoms_setup(self):
        """Test that calculator sets up atoms correctly"""
        calc = BandgapCalculator(material='Si')
        assert calc.atoms is not None
        assert len(calc.atoms) == 2

    def test_results_summary_empty(self):
        """Test results summary before calculation"""
        calc = BandgapCalculator(material='Si')
        summary = calc.get_results_summary()
        assert 'material' in summary
        assert summary['material'] == 'Silicon'
        assert 'xc_functional' in summary

    def test_multiple_materials(self):
        """Test calculator with different materials"""
        for mat in ['Si', 'GaN', 'GaAs']:
            calc = BandgapCalculator(material=mat)
            assert calc.material is not None
            assert calc.atoms is not None


class TestVisualization:
    """Test visualization module imports"""

    def test_visualization_import(self):
        """Test that visualization module can be imported"""
        from src import visualization
        assert hasattr(visualization, 'plot_band_structure')
        assert hasattr(visualization, 'plot_dos')
        assert hasattr(visualization, 'plot_comparison')


class TestPackageImports:
    """Test package-level imports"""

    def test_main_imports(self):
        """Test main package imports"""
        from src import get_silicon, get_gan, BandgapCalculator
        assert get_silicon is not None
        assert get_gan is not None
        assert BandgapCalculator is not None

    def test_package_version(self):
        """Test package has version"""
        import src
        assert hasattr(src, '__version__')


# Integration tests (these would require GPAW)
class TestIntegration:
    """Integration tests - skipped if GPAW not available"""

    @pytest.mark.skipif(True, reason="Requires GPAW installation")
    def test_ground_state_calculation(self):
        """Test ground state calculation (requires GPAW)"""
        calc = BandgapCalculator(material='Si', kpts=(2, 2, 2))
        results = calc.calculate_ground_state()
        assert 'energy' in results

    @pytest.mark.skipif(True, reason="Requires GPAW installation")
    def test_bandgap_calculation(self):
        """Test bandgap calculation (requires GPAW)"""
        calc = BandgapCalculator(material='Si', kpts=(2, 2, 2))
        bandgap = calc.calculate_bandgap()
        assert isinstance(bandgap, float)
        assert bandgap > 0


if __name__ == "__main__":
    pytest.main([__file__, '-v'])

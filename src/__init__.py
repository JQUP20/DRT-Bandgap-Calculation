"""
DFT Bandgap Calculation Package

A comprehensive framework for calculating electronic structure and bandgaps
of semiconductor materials using Density Functional Theory.
"""

__version__ = "1.0.0"
__author__ = "DFT Bandgap Calculation Team"

from .materials import (
    get_material,
    get_silicon,
    get_gan,
    get_gaas,
    Silicon,
    GalliumNitride,
    GalliumArsenide,
)

from .calculator import BandgapCalculator

__all__ = [
    'get_material',
    'get_silicon',
    'get_gan',
    'get_gaas',
    'Silicon',
    'GalliumNitride',
    'GalliumArsenide',
    'BandgapCalculator',
]

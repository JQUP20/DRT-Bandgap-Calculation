"""
Visualization Module for DFT Bandgap Calculations

Provides plotting functions for:
- Band structures
- Density of States (DOS)
- Crystal structures
- Convergence plots
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import warnings


def plot_band_structure(band_structure,
                       title=None,
                       ylim=None,
                       fermi_level=0.0,
                       save_file=None):
    """
    Plot electronic band structure

    Args:
        band_structure: ASE BandStructure object
        title (str): Plot title
        ylim (tuple): Y-axis limits (emin, emax)
        fermi_level (float): Fermi level to center bands
        save_file (str): Filename to save plot
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    # Plot band structure
    band_structure.plot(ax=ax, emin=ylim[0] if ylim else None,
                       emax=ylim[1] if ylim else None)

    # Add Fermi level line
    ax.axhline(y=fermi_level, color='k', linestyle='--',
               linewidth=0.8, label='Fermi Level')

    # Formatting
    ax.set_ylabel('Energy (eV)', fontsize=12)
    ax.set_title(title or 'Electronic Band Structure', fontsize=14, fontweight='bold')
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3)

    plt.tight_layout()

    if save_file:
        plt.savefig(save_file, dpi=300, bbox_inches='tight')
        print(f"Band structure plot saved to {save_file}")

    return fig, ax


def plot_dos(energies, dos_values,
             fermi_level=0.0,
             title=None,
             xlim=None,
             save_file=None):
    """
    Plot Density of States

    Args:
        energies (array): Energy values
        dos_values (array): DOS values
        fermi_level (float): Fermi energy
        title (str): Plot title
        xlim (tuple): Energy limits
        save_file (str): Filename to save plot
    """
    fig, ax = plt.subplots(figsize=(8, 6))

    # Plot DOS
    ax.plot(energies, dos_values, linewidth=2, color='steelblue')
    ax.fill_between(energies, 0, dos_values, alpha=0.3, color='steelblue')

    # Fermi level
    ax.axvline(x=fermi_level, color='red', linestyle='--',
               linewidth=1.5, label=f'Fermi Level ({fermi_level:.2f} eV)')

    # Formatting
    ax.set_xlabel('Energy (eV)', fontsize=12)
    ax.set_ylabel('Density of States (states/eV)', fontsize=12)
    ax.set_title(title or 'Density of States', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)

    if xlim:
        ax.set_xlim(xlim)

    plt.tight_layout()

    if save_file:
        plt.savefig(save_file, dpi=300, bbox_inches='tight')
        print(f"DOS plot saved to {save_file}")

    return fig, ax


def plot_band_structure_and_dos(band_structure,
                                energies,
                                dos_values,
                                fermi_level=0.0,
                                ylim=None,
                                title=None,
                                save_file=None):
    """
    Combined plot of band structure and DOS

    Args:
        band_structure: ASE BandStructure object
        energies (array): DOS energy values
        dos_values (array): DOS values
        fermi_level (float): Fermi energy
        ylim (tuple): Energy limits
        title (str): Main title
        save_file (str): Filename to save plot
    """
    fig = plt.figure(figsize=(14, 6))
    gs = GridSpec(1, 2, width_ratios=[3, 1], wspace=0.05)

    # Band structure subplot
    ax1 = fig.add_subplot(gs[0])
    band_structure.plot(ax=ax1, emin=ylim[0] if ylim else None,
                       emax=ylim[1] if ylim else None)
    ax1.axhline(y=fermi_level, color='red', linestyle='--', linewidth=1)
    ax1.set_ylabel('Energy (eV)', fontsize=12)
    ax1.grid(True, alpha=0.3)

    # DOS subplot
    ax2 = fig.add_subplot(gs[1], sharey=ax1)
    ax2.plot(dos_values, energies, linewidth=2, color='steelblue')
    ax2.fill_betweenx(energies, 0, dos_values, alpha=0.3, color='steelblue')
    ax2.axhline(y=fermi_level, color='red', linestyle='--', linewidth=1)
    ax2.set_xlabel('DOS', fontsize=12)
    ax2.set_yticklabels([])
    ax2.grid(True, alpha=0.3, axis='y')

    if ylim:
        ax1.set_ylim(ylim)
        ax2.set_ylim(ylim)

    if title:
        fig.suptitle(title, fontsize=14, fontweight='bold')

    plt.tight_layout()

    if save_file:
        plt.savefig(save_file, dpi=300, bbox_inches='tight')
        print(f"Combined plot saved to {save_file}")

    return fig, (ax1, ax2)


def plot_convergence(parameters, values,
                    param_name='Parameter',
                    value_name='Value',
                    title=None,
                    save_file=None):
    """
    Plot convergence of DFT calculations

    Args:
        parameters (array): Parameter values (e.g., k-points, cutoff energy)
        values (array): Calculated values (e.g., total energy, bandgap)
        param_name (str): Name of parameter
        value_name (str): Name of value
        title (str): Plot title
        save_file (str): Filename to save plot
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    ax.plot(parameters, values, 'o-', linewidth=2, markersize=8)

    # Calculate convergence (change from previous value)
    if len(values) > 1:
        changes = np.abs(np.diff(values))
        ax2 = ax.twinx()
        ax2.plot(parameters[1:], changes, 's--', color='red',
                alpha=0.6, label='Absolute Change')
        ax2.set_ylabel('|Change|', fontsize=12, color='red')
        ax2.tick_params(axis='y', labelcolor='red')

    ax.set_xlabel(param_name, fontsize=12)
    ax.set_ylabel(value_name, fontsize=12)
    ax.set_title(title or f'{value_name} Convergence', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)

    plt.tight_layout()

    if save_file:
        plt.savefig(save_file, dpi=300, bbox_inches='tight')
        print(f"Convergence plot saved to {save_file}")

    return fig, ax


def plot_crystal_structure(atoms,
                          rotation='0x,0y,0z',
                          show_unit_cell=True,
                          save_file=None):
    """
    Visualize crystal structure

    Args:
        atoms: ASE Atoms object
        rotation (str): Rotation angles
        show_unit_cell (bool): Show unit cell boundaries
        save_file (str): Filename to save plot
    """
    try:
        from ase.visualize.plot import plot_atoms

        fig, ax = plt.subplots(figsize=(8, 8))

        plot_atoms(atoms, ax, rotation=rotation, show_unit_cell=show_unit_cell)

        ax.set_title(f'Crystal Structure: {atoms.get_chemical_formula()}',
                    fontsize=14, fontweight='bold')

        plt.tight_layout()

        if save_file:
            plt.savefig(save_file, dpi=300, bbox_inches='tight')
            print(f"Crystal structure plot saved to {save_file}")

        return fig, ax

    except ImportError:
        print("Warning: ASE visualization tools not available")
        return None, None


def plot_comparison(materials_data,
                   property_name='bandgap',
                   title=None,
                   save_file=None):
    """
    Compare properties across multiple materials

    Args:
        materials_data (dict): Dictionary with material names as keys
                              and property dictionaries as values
        property_name (str): Property to compare
        title (str): Plot title
        save_file (str): Filename to save plot
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    materials = list(materials_data.keys())
    calculated = [data.get(f'calculated_{property_name}', 0)
                 for data in materials_data.values()]
    experimental = [data.get(f'experimental_{property_name}', 0)
                   for data in materials_data.values()]

    x = np.arange(len(materials))
    width = 0.35

    bars1 = ax.bar(x - width/2, calculated, width, label='DFT-PBE', alpha=0.8)
    bars2 = ax.bar(x + width/2, experimental, width, label='Experimental', alpha=0.8)

    ax.set_xlabel('Material', fontsize=12)
    ax.set_ylabel(f'{property_name.capitalize()} (eV)', fontsize=12)
    ax.set_title(title or f'{property_name.capitalize()} Comparison',
                fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(materials)
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')

    # Add value labels on bars
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}',
                   ha='center', va='bottom', fontsize=10)

    plt.tight_layout()

    if save_file:
        plt.savefig(save_file, dpi=300, bbox_inches='tight')
        print(f"Comparison plot saved to {save_file}")

    return fig, ax


def create_summary_figure(calculator_results, save_file=None):
    """
    Create comprehensive summary figure with multiple subplots

    Args:
        calculator_results (dict): Results from BandgapCalculator
        save_file (str): Filename to save plot
    """
    fig = plt.figure(figsize=(16, 10))
    gs = GridSpec(2, 2, hspace=0.3, wspace=0.3)

    # Placeholder subplots - customize based on available data

    # 1. Energy convergence or band gap
    ax1 = fig.add_subplot(gs[0, 0])
    if 'bandgap' in calculator_results:
        bg_calc = calculator_results['bandgap']
        bg_exp = calculator_results.get('experimental_bandgap', 0)
        ax1.bar(['Calculated', 'Experimental'], [bg_calc, bg_exp])
        ax1.set_ylabel('Bandgap (eV)')
        ax1.set_title('Bandgap Comparison')
        ax1.grid(True, alpha=0.3, axis='y')

    # 2. DOS
    ax2 = fig.add_subplot(gs[0, 1])
    if 'dos_energies' in calculator_results and 'dos_values' in calculator_results:
        energies = calculator_results['dos_energies']
        dos = calculator_results['dos_values']
        ax2.plot(energies, dos)
        ax2.fill_between(energies, 0, dos, alpha=0.3)
        ax2.set_xlabel('Energy (eV)')
        ax2.set_ylabel('DOS')
        ax2.set_title('Density of States')
        ax2.grid(True, alpha=0.3)

    # 3. Band structure (if available)
    ax3 = fig.add_subplot(gs[1, :])
    if 'band_structure' in calculator_results:
        bs = calculator_results['band_structure']
        bs.plot(ax=ax3)
        ax3.set_title('Band Structure')
        ax3.grid(True, alpha=0.3)
    else:
        ax3.text(0.5, 0.5, 'Band structure not calculated',
                ha='center', va='center', fontsize=12)
        ax3.set_title('Band Structure')

    plt.suptitle('DFT Calculation Summary', fontsize=16, fontweight='bold')

    if save_file:
        plt.savefig(save_file, dpi=300, bbox_inches='tight')
        print(f"Summary figure saved to {save_file}")

    return fig


# Interactive plotting (optional, requires plotly)
def plot_interactive_band_structure(band_structure_data, save_html=None):
    """
    Create interactive band structure plot using plotly

    Args:
        band_structure_data: Band structure data
        save_html (str): Filename to save HTML plot
    """
    try:
        import plotly.graph_objects as go

        # Create plotly figure
        fig = go.Figure()

        # Add band structure traces
        # Implementation depends on data structure

        fig.update_layout(
            title='Interactive Band Structure',
            xaxis_title='k-path',
            yaxis_title='Energy (eV)',
            hovermode='closest'
        )

        if save_html:
            fig.write_html(save_html)
            print(f"Interactive plot saved to {save_html}")

        return fig

    except ImportError:
        print("Plotly not available for interactive plots")
        return None


if __name__ == "__main__":
    print("Visualization module for DFT bandgap calculations")
    print("Import this module to use plotting functions")

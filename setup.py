from setuptools import setup, find_packages

setup(
    name="magic-viewer",
    version="0.1.0",
    description="A high-performance, cross-platform surgical volume viewer for CT/MRI/DICOM volumes",
    author="Mohammad",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "vtk>=9.0.0",
        "pyvista>=0.43.0",
        "PySide6>=6.4.0",
        "numpy>=1.23.0",
        "pydicom>=2.3.0",
        "nibabel>=4.0.0",
        "nrrd>=0.4.2",
        "spec-kit",
    ],
    entry_points={
        "console_scripts": [
            "magic-viewer=magic_viewer.main:main",
        ],
    },
)

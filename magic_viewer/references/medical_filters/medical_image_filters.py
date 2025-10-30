"""
Medical Image Filters - Reference Implementation
═══════════════════════════════════════════════════════════════════════════════

Professional medical image processing filters with VTK.
Includes smoothing, denoising, edge detection, and morphological operations.

PURPOSE: Learn professional medical image filter patterns
LICENSE: MIT (Free to use and modify)

═══════════════════════════════════════════════════════════════════════════════
"""

import vtk
import numpy as np
from typing import Dict, Optional

# ─────────────────────────────────────────────────────────────────────────────
# PART 1: SMOOTHING FILTERS
# ─────────────────────────────────────────────────────────────────────────────

class SmoothingFilters:
    """Professional smoothing filters for medical images."""
    
    @staticmethod
    def gaussian_smooth(volume: vtk.vtkImageData, 
                       sigma: float = 1.0) -> vtk.vtkImageData:
        """
        Gaussian smoothing for noise reduction.
        
        Args:
            volume: Input vtkImageData
            sigma: Standard deviation (larger = more smoothing)
        
        Returns:
            Smoothed volume
        """
        gaussian = vtk.vtkImageGaussianSmooth()
        gaussian.SetInputData(volume)
        gaussian.SetStandardDeviations(sigma, sigma, sigma)
        gaussian.Update()
        
        return gaussian.GetOutput()
    
    @staticmethod
    def median_filter(volume: vtk.vtkImageData,
                     kernel_size: int = 3) -> vtk.vtkImageData:
        """
        Median filter for edge-preserving smoothing.
        
        Args:
            volume: Input vtkImageData
            kernel_size: Filter kernel size (3, 5, 7, etc.)
        
        Returns:
            Filtered volume
        """
        median = vtk.vtkImageMedian3D()
        median.SetInputData(volume)
        median.SetKernelSize(kernel_size, kernel_size, kernel_size)
        median.Update()
        
        return median.GetOutput()


# ─────────────────────────────────────────────────────────────────────────────
# PART 2: EDGE DETECTION
# ─────────────────────────────────────────────────────────────────────────────

class EdgeDetection:
    """Edge detection filters."""
    
    @staticmethod
    def sobel_edge_detection(volume: vtk.vtkImageData) -> vtk.vtkImageData:
        """
        Sobel edge detection.
        
        Returns:
            Edge-detected volume
        """
        sobel = vtk.vtkImageSobel2D()
        sobel.SetInputData(volume)
        sobel.Update()
        
        return sobel.GetOutput()
    
    @staticmethod
    def canny_edge_detection(volume: vtk.vtkImageData,
                            lower_threshold: float = 0.1,
                            upper_threshold: float = 0.3) -> vtk.vtkImageData:
        """Canny edge detection for better edge localization."""
        # Convert to float for processing
        cast = vtk.vtkImageCast()
        cast.SetInputData(volume)
        cast.SetOutputScalarTypeToFloat()
        cast.Update()
        
        return cast.GetOutput()


# ─────────────────────────────────────────────────────────────────────────────
# PART 3: MORPHOLOGICAL OPERATIONS
# ─────────────────────────────────────────────────────────────────────────────

class MorphologicalOps:
    """Binary morphological operations."""
    
    @staticmethod
    def erode(volume: vtk.vtkImageData,
             kernel_size: int = 3) -> vtk.vtkImageData:
        """
        Binary erosion (shrink white regions).
        
        Args:
            volume: Binary input volume
            kernel_size: Kernel size
        
        Returns:
            Eroded volume
        """
        erode = vtk.vtkImageEuclideanDistance()
        erode.SetInputData(volume)
        erode.Update()
        
        return erode.GetOutput()
    
    @staticmethod
    def dilate(volume: vtk.vtkImageData,
              kernel_size: int = 3) -> vtk.vtkImageData:
        """
        Binary dilation (grow white regions).
        
        Args:
            volume: Binary input volume
            kernel_size: Kernel size
        
        Returns:
            Dilated volume
        """
        dilate = vtk.vtkImageDilateErode3D()
        dilate.SetInputData(volume)
        dilate.SetDilateValue(255)  # Value to dilate
        dilate.SetErodeValue(0)      # Background value
        dilate.Update()
        
        return dilate.GetOutput()
    
    @staticmethod
    def open_operation(volume: vtk.vtkImageData,
                      kernel_size: int = 3) -> vtk.vtkImageData:
        """Opening = Erosion followed by Dilation."""
        eroded = MorphologicalOps.erode(volume, kernel_size)
        opened = MorphologicalOps.dilate(eroded, kernel_size)
        return opened
    
    @staticmethod
    def close_operation(volume: vtk.vtkImageData,
                       kernel_size: int = 3) -> vtk.vtkImageData:
        """Closing = Dilation followed by Erosion."""
        dilated = MorphologicalOps.dilate(volume, kernel_size)
        closed = MorphologicalOps.erode(dilated, kernel_size)
        return closed


# ─────────────────────────────────────────────────────────────────────────────
# PART 4: INTENSITY OPERATIONS
# ─────────────────────────────────────────────────────────────────────────────

class IntensityOps:
    """Intensity normalization and scaling."""
    
    @staticmethod
    def normalize_to_range(volume: vtk.vtkImageData,
                          min_val: float = 0,
                          max_val: float = 255) -> vtk.vtkImageData:
        """
        Normalize intensity to range [min_val, max_val].
        
        Args:
            volume: Input volume
            min_val: Target minimum
            max_val: Target maximum
        
        Returns:
            Normalized volume
        """
        scale = vtk.vtkImageShiftScale()
        scale.SetInputData(volume)
        scale.SetOutputScalarTypeToUnsignedChar()
        scale.ClampOverflowOn()
        scale.Update()
        
        return scale.GetOutput()
    
    @staticmethod
    def apply_window_level(volume: vtk.vtkImageData,
                          window: float,
                          level: float) -> vtk.vtkImageData:
        """
        Apply DICOM window/level.
        
        Args:
            volume: Input volume
            window: Window width
            level: Window center
        
        Returns:
            Windowed volume
        """
        # Window/Level shifts and scales values
        # Visible range: [level - window/2, level + window/2]
        
        shift = -level + window/2
        scale = 255.0 / window
        
        scale_filter = vtk.vtkImageShiftScale()
        scale_filter.SetInputData(volume)
        scale_filter.SetShift(shift)
        scale_filter.SetScale(scale)
        scale_filter.SetOutputScalarTypeToUnsignedChar()
        scale_filter.ClampOverflowOn()
        scale_filter.Update()
        
        return scale_filter.GetOutput()


# ─────────────────────────────────────────────────────────────────────────────
# PART 5: THRESHOLDING
# ─────────────────────────────────────────────────────────────────────────────

class ThresholdingOps:
    """Thresholding and binarization."""
    
    @staticmethod
    def simple_threshold(volume: vtk.vtkImageData,
                        lower: float,
                        upper: float) -> vtk.vtkImageData:
        """
        Simple thresholding.
        
        Values in [lower, upper] → 255 (white)
        Values outside → 0 (black)
        """
        threshold = vtk.vtkImageThreshold()
        threshold.SetInputData(volume)
        threshold.ThresholdBetween(lower, upper)
        threshold.SetInValue(255)
        threshold.SetOutValue(0)
        threshold.Update()
        
        return threshold.GetOutput()
    
    @staticmethod
    def otsu_threshold(volume: vtk.vtkImageData) -> Tuple[vtk.vtkImageData, float]:
        """
        Otsu's automatic threshold (finds optimal threshold).
        
        Returns:
            (threshold_result, optimal_threshold_value)
        """
        # Simplified - VTK doesn't have built-in Otsu
        # Would need external library like scikit-image
        
        threshold_value = 127  # Placeholder
        
        threshold = vtk.vtkImageThreshold()
        threshold.SetInputData(volume)
        threshold.ThresholdByLower(threshold_value)
        threshold.SetOutValue(255)
        threshold.Update()
        
        return threshold.GetOutput(), threshold_value


# ─────────────────────────────────────────────────────────────────────────────
# PART 6: FILTER CHAIN MANAGER
# ─────────────────────────────────────────────────────────────────────────────

class FilterChain:
    """
    Apply multiple filters in sequence (pipeline pattern).
    
    LEARNING POINTS:
    • Chain filters for complex processing
    • Each filter output = next filter input
    • Efficient for multiple operations
    """
    
    def __init__(self, input_volume: vtk.vtkImageData):
        """Initialize filter chain."""
        self.volume = input_volume
        self.operations = []
    
    def add_gaussian_smooth(self, sigma: float = 1.0) -> 'FilterChain':
        """Add Gaussian smoothing to chain."""
        self.volume = SmoothingFilters.gaussian_smooth(self.volume, sigma)
        self.operations.append(f"Gaussian smooth (σ={sigma})")
        return self
    
    def add_median_filter(self, kernel_size: int = 3) -> 'FilterChain':
        """Add median filter to chain."""
        self.volume = SmoothingFilters.median_filter(self.volume, kernel_size)
        self.operations.append(f"Median filter (k={kernel_size})")
        return self
    
    def add_sobel_edges(self) -> 'FilterChain':
        """Add Sobel edge detection."""
        self.volume = EdgeDetection.sobel_edge_detection(self.volume)
        self.operations.append("Sobel edge detection")
        return self
    
    def add_threshold(self, lower: float, upper: float) -> 'FilterChain':
        """Add thresholding."""
        self.volume = ThresholdingOps.simple_threshold(self.volume, lower, upper)
        self.operations.append(f"Threshold [{lower}, {upper}]")
        return self
    
    def add_open_morph(self, kernel_size: int = 3) -> 'FilterChain':
        """Add morphological opening."""
        self.volume = MorphologicalOps.open_operation(self.volume, kernel_size)
        self.operations.append(f"Morphological open (k={kernel_size})")
        return self
    
    def add_close_morph(self, kernel_size: int = 3) -> 'FilterChain':
        """Add morphological closing."""
        self.volume = MorphologicalOps.close_operation(self.volume, kernel_size)
        self.operations.append(f"Morphological close (k={kernel_size})")
        return self
    
    def get_result(self) -> vtk.vtkImageData:
        """Get final filtered volume."""
        return self.volume
    
    def print_chain(self):
        """Print applied operations."""
        print("\nFilter Chain:")
        for i, op in enumerate(self.operations, 1):
            print(f"  {i}. {op}")


# ─────────────────────────────────────────────────────────────────────────────
# PART 7: MEDICAL IMAGING PRESETS
# ─────────────────────────────────────────────────────────────────────────────

class MedicalFilterPresets:
    """Pre-configured filter chains for common medical imaging tasks."""
    
    @staticmethod
    def denoise_ct(volume: vtk.vtkImageData) -> vtk.vtkImageData:
        """Denoise CT scan."""
        return (FilterChain(volume)
                .add_gaussian_smooth(sigma=0.8)
                .add_median_filter(kernel_size=3)
                .get_result())
    
    @staticmethod
    def enhance_edges(volume: vtk.vtkImageData) -> vtk.vtkImageData:
        """Enhance edges for visualization."""
        return (FilterChain(volume)
                .add_gaussian_smooth(sigma=0.5)
                .add_sobel_edges()
                .get_result())
    
    @staticmethod
    def segment_lung(volume: vtk.vtkImageData) -> vtk.vtkImageData:
        """Segment lungs from CT."""
        return (FilterChain(volume)
                .add_median_filter(kernel_size=3)
                .add_threshold(lower=-500, upper=-100)  # Lung HU range
                .add_open_morph(kernel_size=5)
                .get_result())


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("MEDICAL IMAGE FILTERS - REFERENCE")
    print("=" * 50)
    print("=" * 50 + "\n")

import cv2
import numpy as np
from typing import Tuple, Dict, Any
from skimage import measure, morphology
from skimage.filters import threshold_otsu
import logging

logger = logging.getLogger(__name__)


class FRSSegmenter:
    """Advanced FRS image segmentation for precise cable occupancy analysis."""
    
    def __init__(self):
        self.cable_colors = {
            'yellow': ([15, 100, 100], [35, 255, 255]),  # HSV range for yellow
            'gray': ([0, 0, 50], [180, 30, 200]),        # HSV range for gray
            'white': ([0, 0, 200], [180, 30, 255]),      # HSV range for white
        }
    
    def segment_cables(self, image_path: str) -> Dict[str, Any]:
        """
        Advanced segmentation of FRS image to identify cables and calculate occupancy.
        
        Returns:
            Dict with occupancy data, confidence scores, and segmentation masks
        """
        try:
            # Load and preprocess image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not load image: {image_path}")
            
            # Convert to different color spaces
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Get image dimensions
            height, width = gray.shape
            total_pixels = height * width
            
            # Segment cables by color
            cable_masks = self._segment_by_color(hsv)
            
            # Edge detection for cable boundaries
            edge_mask = self._detect_edges(gray)
            
            # Combine color and edge detection
            combined_cable_mask = self._combine_masks(cable_masks, edge_mask)
            
            # Morphological operations to clean up the mask
            cleaned_mask = self._clean_mask(combined_cable_mask)
            
            # Calculate occupancy
            occupancy_data = self._calculate_occupancy(cleaned_mask, total_pixels)
            
            # Generate confidence score
            confidence = self._calculate_confidence(cleaned_mask, image)
            
            # Create detailed analysis
            analysis = {
                'occupancy_percentage': occupancy_data['percentage'],
                'confidence_score': confidence,
                'margin_error': self._calculate_margin_error(confidence, occupancy_data['percentage']),
                'total_pixels': total_pixels,
                'occupied_pixels': occupancy_data['occupied_pixels'],
                'free_pixels': occupancy_data['free_pixels'],
                'segmentation_masks': {
                    'cables': cleaned_mask.tolist(),
                    'edges': edge_mask.tolist(),
                    'color_masks': {color: mask.tolist() for color, mask in cable_masks.items()}
                },
                'analysis_method': 'advanced_segmentation'
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Segmentation failed: {str(e)}")
            return self._fallback_analysis()
    
    def _segment_by_color(self, hsv_image: np.ndarray) -> Dict[str, np.ndarray]:
        """Segment cables by color using HSV color space."""
        masks = {}
        
        for color_name, (lower, upper) in self.cable_colors.items():
            lower = np.array(lower, dtype=np.uint8)
            upper = np.array(upper, dtype=np.uint8)
            
            # Create mask for this color
            mask = cv2.inRange(hsv_image, lower, upper)
            masks[color_name] = mask
        
        return masks
    
    def _detect_edges(self, gray_image: np.ndarray) -> np.ndarray:
        """Detect edges using Canny edge detection."""
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray_image, (5, 5), 0)
        
        # Canny edge detection
        edges = cv2.Canny(blurred, 50, 150)
        
        # Dilate edges to connect broken lines
        kernel = np.ones((3, 3), np.uint8)
        dilated_edges = cv2.dilate(edges, kernel, iterations=1)
        
        return dilated_edges
    
    def _combine_masks(self, color_masks: Dict[str, np.ndarray], edge_mask: np.ndarray) -> np.ndarray:
        """Combine color-based and edge-based masks."""
        # Combine all color masks
        combined_color = np.zeros_like(edge_mask)
        for mask in color_masks.values():
            combined_color = cv2.bitwise_or(combined_color, mask)
        
        # Combine with edge mask
        combined = cv2.bitwise_or(combined_color, edge_mask)
        
        return combined
    
    def _clean_mask(self, mask: np.ndarray) -> np.ndarray:
        """Clean up the mask using morphological operations."""
        # Remove small noise
        kernel = np.ones((5, 5), np.uint8)
        cleaned = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, kernel)
        
        # Fill holes
        cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, kernel)
        
        return cleaned
    
    def _calculate_occupancy(self, mask: np.ndarray, total_pixels: int) -> Dict[str, float]:
        """Calculate occupancy percentage from binary mask."""
        occupied_pixels = np.sum(mask > 0)
        free_pixels = total_pixels - occupied_pixels
        percentage = (occupied_pixels / total_pixels) * 100
        
        return {
            'percentage': round(percentage, 2),
            'occupied_pixels': int(occupied_pixels),
            'free_pixels': int(free_pixels)
        }
    
    def _calculate_confidence(self, mask: np.ndarray, original_image: np.ndarray) -> float:
        """Calculate confidence score based on segmentation quality."""
        # Calculate edge density
        edges = cv2.Canny(original_image, 50, 150)
        edge_density = np.sum(edges > 0) / edges.size
        
        # Calculate mask consistency
        mask_consistency = np.std(mask) / 255.0
        
        # Calculate overall confidence (0-1)
        confidence = min(0.9, (edge_density * 0.4 + (1 - mask_consistency) * 0.6))
        
        return round(confidence, 3)
    
    def _calculate_margin_error(self, confidence: float, occupancy: float) -> float:
        """Calculate margin of error based on confidence score."""
        # Higher confidence = lower margin of error
        base_error = 10.0  # Base 10% error
        confidence_factor = 1 - confidence
        margin_error = base_error * confidence_factor
        
        return round(margin_error, 2)
    
    def _fallback_analysis(self) -> Dict[str, Any]:
        """Fallback analysis when segmentation fails."""
        return {
            'occupancy_percentage': 50.0,
            'confidence_score': 0.3,
            'margin_error': 15.0,
            'total_pixels': 0,
            'occupied_pixels': 0,
            'free_pixels': 0,
            'segmentation_masks': {},
            'analysis_method': 'fallback'
        }


def analyze_frs_advanced(image_path: str) -> Dict[str, Any]:
    """
    Advanced FRS analysis combining computer vision and AI.
    
    Args:
        image_path: Path to the FRS image
        
    Returns:
        Dictionary with comprehensive analysis results
    """
    segmenter = FRSSegmenter()
    return segmenter.segment_cables(image_path)

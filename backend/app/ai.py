import base64
from typing import Optional, Dict, Any
from openai import OpenAI, BadRequestError
from .config import settings
from .segmentation import analyze_frs_advanced


def estimate_occupancy_from_image(image_path: str) -> tuple[str, Optional[float], Dict[str, Any]]:
    """
    Advanced FRS analysis combining computer vision segmentation and AI description.
    
    Returns:
        Tuple of (description, occupancy_percentage, detailed_analysis)
    """
    # First, perform advanced computer vision analysis
    cv_analysis = analyze_frs_advanced(image_path)
    
    # Get AI description and validation
    ai_description, ai_occupancy = _get_ai_analysis(image_path)
    
    # Combine CV and AI results
    final_occupancy = _combine_analysis_results(cv_analysis, ai_occupancy)
    
    # Create comprehensive analysis
    detailed_analysis = {
        'cv_analysis': cv_analysis,
        'ai_description': ai_description,
        'ai_occupancy': ai_occupancy,
        'final_occupancy': final_occupancy,
        'confidence_score': cv_analysis['confidence_score'],
        'margin_error': cv_analysis['margin_error'],
        'analysis_method': 'hybrid_cv_ai'
    }
    
    return ai_description, final_occupancy, detailed_analysis


def _get_ai_analysis(image_path: str) -> tuple[str, Optional[float]]:
    """Get AI description and occupancy estimation."""
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")

    prompt = (
        "Analyze the image of an FRS (Fiber Retention System). "
        "Describe visible cables vs free space. "
        "Return a single number from 0 to 100 representing cable occupancy percentage. "
        "Response format: 'description=...; occupancy=NN'."
    )

    # If no API key, return a fallback suggestion to avoid 500s
    if not settings.openai_api_key or settings.openai_api_key.startswith("sk-proj-xxxx"):
        return (
            "No valid API key: using computer vision analysis only.",
            None,
        )

    client = OpenAI(api_key=settings.openai_api_key)

    # Ensure we use a vision-capable model even if env is text-only
    model = settings.openai_model.strip()
    if not (model.startswith("gpt-4o") or model.startswith("gpt-4.1")):
        model = "gpt-4o-mini"

    # Use chat.completions with image_url for vision-capable model
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are an assistant that analyzes technical images."},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                    ],
                },
            ],
            max_tokens=200,
        )
        text = resp.choices[0].message.content or ""
    except Exception as e:
        return (f"Error calling OpenAI: {str(e)}", None)
    
    description = None
    occupancy = None
    try:
        parts = [p.strip() for p in text.split(";")]
        for p in parts:
            if p.lower().startswith("description="):
                description = p.split("=", 1)[1].strip()
            elif p.lower().startswith("occupancy="):
                val = p.split("=", 1)[1].strip().replace("%", "")
                occupancy = float(val)
    except Exception:
        pass

    return description or text, occupancy


def _combine_analysis_results(cv_analysis: Dict[str, Any], ai_occupancy: Optional[float]) -> float:
    """
    Combine computer vision and AI results for final occupancy estimation.
    
    Strategy:
    - If AI analysis is available, use weighted average (70% CV, 30% AI)
    - If AI fails, use CV analysis only
    - Apply confidence-based weighting
    """
    cv_occupancy = cv_analysis['occupancy_percentage']
    cv_confidence = cv_analysis['confidence_score']
    
    if ai_occupancy is not None:
        # Weighted average: CV gets more weight due to precision
        cv_weight = 0.7 * cv_confidence
        ai_weight = 0.3 * (1 - cv_confidence)
        
        # Normalize weights
        total_weight = cv_weight + ai_weight
        if total_weight > 0:
            final_occupancy = (cv_occupancy * cv_weight + ai_occupancy * ai_weight) / total_weight
        else:
            final_occupancy = cv_occupancy
    else:
        # Use CV analysis only
        final_occupancy = cv_occupancy
    
    return round(final_occupancy, 2)


def get_comprehensive_analysis(image_path: str) -> Dict[str, Any]:
    """
    Get comprehensive FRS analysis with both CV and AI results.
    
    Returns:
        Complete analysis dictionary with all metrics and confidence scores
    """
    description, occupancy, detailed_analysis = estimate_occupancy_from_image(image_path)
    
    return {
        'description': description,
        'suggested_occupancy': occupancy,
        'confidence_score': detailed_analysis['confidence_score'],
        'margin_error': detailed_analysis['margin_error'],
        'cv_occupancy': detailed_analysis['cv_analysis']['occupancy_percentage'],
        'ai_occupancy': detailed_analysis['ai_occupancy'],
        'total_pixels': detailed_analysis['cv_analysis']['total_pixels'],
        'occupied_pixels': detailed_analysis['cv_analysis']['occupied_pixels'],
        'free_pixels': detailed_analysis['cv_analysis']['free_pixels'],
        'analysis_method': detailed_analysis['analysis_method'],
        'segmentation_data': detailed_analysis['cv_analysis']['segmentation_masks']
    }



from pydantic import BaseModel
from typing import Optional, Dict, Any


class FRSResultBase(BaseModel):
	description: Optional[str] = None
	suggested_occupancy: Optional[float] = None
	confirmed_occupancy: Optional[float] = None
	confidence_score: Optional[float] = None
	margin_error: Optional[float] = None
	cv_occupancy: Optional[float] = None
	ai_occupancy: Optional[float] = None
	total_pixels: Optional[int] = None
	occupied_pixels: Optional[int] = None
	free_pixels: Optional[int] = None
	analysis_method: Optional[str] = None
	segmentation_data: Optional[Dict[str, Any]] = None


class FRSResultCreate(FRSResultBase):
	image_path: str


class FRSResultOut(FRSResultBase):
	id: int
	image_path: str

	class Config:
		from_attributes = True



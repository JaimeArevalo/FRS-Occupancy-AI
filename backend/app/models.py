from sqlalchemy import Column, Integer, String, Float, DateTime, func, JSON
from .db import Base


class FRSResult(Base):
	__tablename__ = "frs_results"

	id = Column(Integer, primary_key=True, index=True)
	image_path = Column(String, nullable=False)
	description = Column(String, nullable=True)
	suggested_occupancy = Column(Float, nullable=True)
	confirmed_occupancy = Column(Float, nullable=True)
	confidence_score = Column(Float, nullable=True)
	margin_error = Column(Float, nullable=True)
	cv_occupancy = Column(Float, nullable=True)
	ai_occupancy = Column(Float, nullable=True)
	total_pixels = Column(Integer, nullable=True)
	occupied_pixels = Column(Integer, nullable=True)
	free_pixels = Column(Integer, nullable=True)
	analysis_method = Column(String, nullable=True)
	segmentation_data = Column(JSON, nullable=True)
	created_at = Column(DateTime(timezone=True), server_default=func.now())



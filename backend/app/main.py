import os
from typing import List, Optional
from fastapi import FastAPI, Depends, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from .config import settings
from .db import Base, engine, get_db
from .models import FRSResult
from .schemas import FRSResultOut
from .ai import get_comprehensive_analysis
from .utils import pick_clearest_image


os.makedirs(settings.upload_dir, exist_ok=True)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="FRS Occupancy AI")

app.add_middleware(
	CORSMiddleware,
	allow_origins=[
		"http://localhost:5173",
		"http://127.0.0.1:5173",
	],
	allow_credentials=False,
	allow_methods=["*"],
	allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")


@app.get("/health")
def health():
	return {"status": "ok"}


@app.post("/upload", response_model=FRSResultOut)
async def upload_and_process(
	files: List[UploadFile] = File(...),
	db: Session = Depends(get_db),
):
	if not files:
		raise HTTPException(status_code=400, detail="No files uploaded")

	paths: List[str] = []
	for f in files:
		filename = f.filename or "upload.jpg"
		safe_name = filename.replace("/", "_").replace("\\", "_")
		store_path = os.path.join(settings.upload_dir, safe_name)
		content = await f.read()
		with open(store_path, "wb") as out:
			out.write(content)
		paths.append(store_path)

	chosen = pick_clearest_image(paths) if len(paths) > 1 else paths[0]
	
	# Get comprehensive analysis with CV + AI
	analysis = get_comprehensive_analysis(chosen)

	# Default confirmed_occupancy to suggested if present
	confirmed = analysis['suggested_occupancy'] if analysis['suggested_occupancy'] is not None else None

	result = FRSResult(
		image_path=chosen,
		description=analysis['description'],
		suggested_occupancy=analysis['suggested_occupancy'],
		confirmed_occupancy=confirmed,
		confidence_score=analysis['confidence_score'],
		margin_error=analysis['margin_error'],
		cv_occupancy=analysis['cv_occupancy'],
		ai_occupancy=analysis['ai_occupancy'],
		total_pixels=analysis['total_pixels'],
		occupied_pixels=analysis['occupied_pixels'],
		free_pixels=analysis['free_pixels'],
		analysis_method=analysis['analysis_method'],
		segmentation_data=analysis['segmentation_data'],
	)
	db.add(result)
	db.commit()
	db.refresh(result)
	return result


@app.post("/confirm/{result_id}", response_model=FRSResultOut)
def confirm_result(
	result_id: int,
	confirmed_occupancy: float = Form(...),
	db: Session = Depends(get_db),
):
	result = db.get(FRSResult, result_id)
	if not result:
		raise HTTPException(status_code=404, detail="Result not found")
	result.confirmed_occupancy = confirmed_occupancy
	db.commit()
	db.refresh(result)
	return result


@app.get("/results", response_model=List[FRSResultOut])
def list_results(db: Session = Depends(get_db)):
	return db.query(FRSResult).order_by(FRSResult.created_at.desc()).all()



import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface FRSResult {
	id: number;
	image_path: string;
	description?: string | null;
	suggested_occupancy?: number | null;
	confirmed_occupancy?: number | null;
	confidence_score?: number | null;
	margin_error?: number | null;
	cv_occupancy?: number | null;
	ai_occupancy?: number | null;
	total_pixels?: number | null;
	occupied_pixels?: number | null;
	free_pixels?: number | null;
	analysis_method?: string | null;
	segmentation_data?: Record<string, any> | null;
}

export async function uploadImages(files: File[]): Promise<FRSResult> {
	const form = new FormData();
	files.forEach((f) => form.append('files', f));
	const { data } = await axios.post(`${API_URL}/upload`, form, {
		headers: { 'Content-Type': 'multipart/form-data' },
	});
	return data as FRSResult;
}

export async function confirmResult(id: number, confirmed: number): Promise<FRSResult> {
	const form = new FormData();
	form.append('confirmed_occupancy', String(confirmed));
	const { data } = await axios.post(`${API_URL}/confirm/${id}`, form);
	return data as FRSResult;
}

export function imagePublicUrl(imagePath: string): string {
	if (imagePath.startsWith('http')) return imagePath;
	return `${API_URL}/${imagePath.replace(/^\/*/, '')}`; // ensure leading slash only once
}



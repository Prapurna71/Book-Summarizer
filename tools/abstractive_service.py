"""Lightweight FastAPI service to host an abstractive summarization model.

Start with:
  conda create -n summarizer_abstractive python=3.11 -y
  conda activate summarizer_abstractive
  pip install torch transformers fastapi uvicorn[standard]

Run:
  uvicorn tools.abstractive_service:app --host 127.0.0.1 --port 8001 --workers 1

This service exposes POST /summarize with JSON {"text":..., "max_length":60}
and returns {"summary": "..."}.
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging

logger = logging.getLogger(__name__)
app = FastAPI(title="Abstractive Summarizer Service")


class SummarizeRequest(BaseModel):
    text: str
    max_length: Optional[int] = 80
    num_beams: Optional[int] = 1


class SummarizeResponse(BaseModel):
    summary: str


# Lazy-loaded model objects
_tokenizer = None
_model = None


@app.on_event("startup")
def load_model():
    global _tokenizer, _model
    try:
        from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
        import torch
        model_name = 'sshleifer/distilbart-cnn-12-6'
        logger.info(f"Loading abstractive model: {model_name}")
        _tokenizer = AutoTokenizer.from_pretrained(model_name)
        _model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        _model.eval()
        # keep on CPU by default; user can switch to GPU when running service in suitable env
    except Exception as e:
        logger.exception(f"Failed to load abstractive model: {e}")
        _tokenizer = None
        _model = None


@app.post('/summarize', response_model=SummarizeResponse)
def summarize(req: SummarizeRequest):
    if _model is None or _tokenizer is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    try:
        import torch
        inputs = _tokenizer(req.text, truncation=True, padding=True, return_tensors='pt')
        with torch.no_grad():
            outputs = _model.generate(**inputs, max_length=req.max_length, num_beams=req.num_beams, early_stopping=True)
        summary = _tokenizer.decode(outputs[0], skip_special_tokens=True)
        return SummarizeResponse(summary=summary)
    except Exception as e:
        logger.exception(f"Abstractive summarization failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

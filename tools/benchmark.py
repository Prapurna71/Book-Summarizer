"""Quick benchmark: measure summarization + audio generation latency.
Run from project root: `python tools/benchmark.py`
"""
import time
import statistics
import sys
from pathlib import Path

# Ensure project root is on sys.path so `from app import ...` works when this
# script is executed from the `tools/` directory.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.summarizer import SummarizerFactory, SummarizationConfig
from app.audio_generator import SummaryAudioExporter, AudioConfig


def run_once(text, summarizer, audio_exporter, audio_cfg):
    t0 = time.time()
    summary = summarizer.summarize(text)
    t1 = time.time()
    try:
        ok, audio_bytes, msg = audio_exporter.export_summary_audio(summary, include_intro=False, config=audio_cfg)
    except Exception as e:
        ok = False
        audio_bytes = None
        msg = f"audio error: {e}"
    t2 = time.time()
    return summary, ok, msg, t1 - t0, t2 - t1, t2 - t0


def main():
    sample_text = (
        "Recent advances in machine learning have dramatically improved the state of the art "
        "in natural language processing. Models are now able to summarize, translate, "
        "and generate text with a high degree of fluency. However, large models can be slow "
        "to run on CPU, and network latency can further increase end-to-end time. This benchmark "
        "measures a hybrid approach: a fast extractive pass followed by an optional lightweight "
        "abstractive refinement, then converts the result to audio."
    )

    cfg = SummarizationConfig()
    # DistilBART with greedy decoding for speed + quality
    cfg.model_name = "sshleifer/distilbart-cnn-12-6"
    cfg.max_length = 130
    cfg.min_length = 40
    cfg.num_beams = 1  # Greedy for speed

    summarizer = SummarizerFactory.create_summarizer("huggingface", config=cfg)

    audio_cfg = AudioConfig()
    audio_cfg.engine = audio_cfg.engine  # keep default
    audio_cfg.speed = 1.3

    audio_exporter = SummaryAudioExporter()

    runs = 3
    summ_times = []
    tts_times = []
    total_times = []

    print("Running benchmark (may attempt to load models)...")
    for i in range(runs):
        print(f"Run {i+1}/{runs}")
        summary, ok, msg, t_summ, t_tts, t_total = run_once(sample_text, summarizer, audio_exporter, audio_cfg)
        print(f" summary_len={len(summary.split())} summ_time={t_summ:.3f}s tts_time={t_tts:.3f}s total={t_total:.3f}s ok={ok} msg={msg}")
        summ_times.append(t_summ)
        tts_times.append(t_tts)
        total_times.append(t_total)

    print("\nResults:")
    print(f" summary time avg={statistics.mean(summ_times):.3f}s median={statistics.median(summ_times):.3f}s")
    print(f" tts time avg={statistics.mean(tts_times):.3f}s median={statistics.median(tts_times):.3f}s")
    print(f" total time avg={statistics.mean(total_times):.3f}s median={statistics.median(total_times):.3f}s")


if __name__ == '__main__':
    main()

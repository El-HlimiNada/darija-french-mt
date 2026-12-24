# Darija ⇄ French Machine Translation

Fine-tuning small open-source models to translate **Moroccan Darija (Arabic script) ⇄ French**, and comparing them with a large LLM (Gemini).

> Status: 🚧 in progress (step 3/6 done)

## Why this project?

- Large LLMs are still weak in Moroccan Darija.
- Existing Darija translation models mostly cover **English** (e.g. AtlasIA's Terjman). **Darija ⇄ French** is less covered, yet French is widely used in Morocco and in France.

## Plan

| Step | What | Status |
|---|---|---|
| 1 | Data exploration, cleaning, train / valid / test split | ✅ `notebooks/01_data_exploration.ipynb` |
| 2 | Baseline: NLLB-200 and Gemini **before** training (BLEU / chrF) | ✅ `notebooks/02_baseline.ipynb` |
| 3 | Fine-tuning NLLB-200 (600M) | ✅ `notebooks/03_finetune_nllb.ipynb` |
| 4 | Fine-tuning a small LLM (Qwen2.5-1.5B) with LoRA | ⏳ |
| 5 | Evaluation and comparison table | ⏳ |
| 6 | Publish the model + demo on Hugging Face | ⏳ |

## Data

[DODa-10K](https://huggingface.co/datasets/MBZUAI-Paris/DODa-10K) (MBZUAI-Paris, part of the Darija Open Dataset), license **CC-BY-NC-4.0**.

After cleaning (empty and duplicated sentences removed): **9,795 pairs**, split into:

| Split | Pairs | Use |
|---|---|---|
| train | 8,295 | training |
| valid | 500 | tuning |
| test | 1,000 | final evaluation only (never used for training) |

The splits are in `data/` (fixed random seed = 42).

Before training, 255 train rows that share a sentence with valid or test (same Darija or same French, ignoring punctuation) are also removed, so the model never sees a test answer. This leaves **8,040** training pairs.

## Results so far

Test set (1,000 sentences), normalized text:

| Model | Direction | BLEU | chrF |
|---|---|---|---|
| NLLB-200 600M (no training) | Darija → French | 12.9 | 34.9 |
| NLLB-200 600M (no training) | French → Darija | 1.4 | 23.4 |
| **NLLB-200 600M (fine-tuned)** | Darija → French | 31.7 | 51.0 |
| **NLLB-200 600M (fine-tuned)** | French → Darija | **9.7** | **37.0** |
| Gemini 3.5 Flash-Lite (no training) | Darija → French | **36.5** | **59.7** |
| Gemini 3.5 Flash-Lite (no training) | French → Darija | 4.0 | 27.2 |

After fine-tuning (3 epochs on a free T4 GPU), our small model beats Gemini towards Darija, but Gemini is still better towards French. Part of the gain towards Darija probably comes from learning the spelling style of this dataset.

BLEU is low towards Darija partly because Darija has no standard spelling: a correct translation can be written in several ways. chrF is more tolerant.

## Run

The notebooks run for free in **Google Colab** (GPU for the training steps) or locally:

```
pip install -r requirements.txt
```

## Author

Nada El Hlimi – Master WISD (USMBA Fès) / EID2 (Université Sorbonne Paris Nord)

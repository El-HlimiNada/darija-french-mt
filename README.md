# Darija ⇄ French Machine Translation

Fine-tuning small open-source models to translate **Moroccan Darija (Arabic script) ⇄ French**, and comparing them with a large LLM (Gemini).

> Status: 🚧 in progress (step 2/6 ready to run)

## Why this project?

- Large LLMs are still weak in Moroccan Darija.
- Existing Darija translation models mostly cover **English** (e.g. AtlasIA's Terjman). **Darija ⇄ French** is less covered, yet French is widely used in Morocco and in France.

## Plan

| Step | What | Status |
|---|---|---|
| 1 | Data exploration, cleaning, train / valid / test split | ✅ `notebooks/01_data_exploration.ipynb` |
| 2 | Baseline: NLLB-200 and Gemini **before** training (BLEU / chrF) | 🟡 `notebooks/02_baseline.ipynb` (to run in Colab) |
| 3 | Fine-tuning NLLB-200 (600M) | ⏳ |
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

## Run

The notebooks run for free in **Google Colab** (GPU for the training steps) or locally:

```
pip install -r requirements.txt
```

## Author

Nada El Hlimi – Master WISD (USMBA Fès) / EID2 (Université Sorbonne Paris Nord)

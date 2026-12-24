# Darija ⇄ French Machine Translation

Fine-tuning small open-source models to translate **Moroccan Darija (Arabic script) ⇄ French**, and comparing them with a large LLM (Gemini).

🌍 **Web app:** [terjemli.streamlit.app](https://terjemli.streamlit.app) (Arabic script or Latin letters like `fin ghadi`)

🤗 **Model:** [El-HlimiNada/nllb-darija-french](https://huggingface.co/El-HlimiNada/nllb-darija-french)

▶️ **Try it (free, no GPU needed):** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/El-HlimiNada/darija-french-mt/blob/main/notebooks/06_demo.ipynb)

## Why this project?

- Large LLMs are still weak in Moroccan Darija.
- Existing Darija translation models mostly cover **English** (e.g. AtlasIA's Terjman). **Darija ⇄ French** is less covered, yet French is widely used in Morocco and in France.

## Plan

| Step | What | Status |
|---|---|---|
| 1 | Data exploration, cleaning, train / valid / test split | ✅ `notebooks/01_data_exploration.ipynb` |
| 2 | Baseline: NLLB-200 and Gemini **before** training (BLEU / chrF) | ✅ `notebooks/02_baseline.ipynb` |
| 3 | Fine-tuning NLLB-200 (600M) | ✅ `notebooks/03_finetune_nllb.ipynb` |
| 4 | Fine-tuning a small LLM (Qwen2.5-1.5B) with LoRA | ✅ `notebooks/04_finetune_qwen_lora.ipynb` |
| 5 | Evaluation and comparison table | ✅ `notebooks/05_comparison.ipynb` |
| 6 | Publish the model + demo | ✅ [Hugging Face](https://huggingface.co/El-HlimiNada/nllb-darija-french) and `notebooks/06_demo.ipynb` |
| 7 | Web app (Streamlit + custom interface, small int8 model) | ✅ `app/` |

## The web app

[Terjemli](https://terjemli.streamlit.app) uses our NLLB model, with four helpers around it (they are **not** used for the scores below):

- **Latin letters**: `fin ghadi` is first turned into `فين غادي` with simple rules.
- **Everyday expressions**: a short list (`app/phrases.py`) for expressions missing from the training data, like `توحشتك` = *tu me manques*.
- **Voice**: the speech recognition of the browser writes the sentence, then the model translates it.
- **Corrections**: a visitor can send a better translation. Only what they choose to send is saved, in a private dataset, and it is checked by hand before any training.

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

## Results

![Comparison of the models](results/comparison.png)

Test set (1,000 sentences), normalized text:

| Model | Direction | BLEU | chrF |
|---|---|---|---|
| NLLB-200 600M (no training) | Darija → French | 12.9 | 34.9 |
| NLLB-200 600M (no training) | French → Darija | 1.4 | 23.4 |
| **NLLB-200 600M (fine-tuned)** | Darija → French | 31.7 | 51.0 |
| **NLLB-200 600M (fine-tuned)** | French → Darija | **9.7** | **37.0** |
| Qwen2.5-1.5B (no training) | Darija → French | 2.5 | 19.4 |
| Qwen2.5-1.5B (no training) | French → Darija | 0.6 | 12.3 |
| **Qwen2.5-1.5B (LoRA)** | Darija → French | 23.9 | 44.5 |
| **Qwen2.5-1.5B (LoRA)** | French → Darija | 8.5 | 34.8 |
| Gemini 3.5 Flash-Lite (no training) | Darija → French | **36.5** | **59.7** |
| Gemini 3.5 Flash-Lite (no training) | French → Darija | 4.0 | 27.2 |

**What we learned**

- **Towards Darija**, both small models score higher than Gemini after fine-tuning on a free T4 GPU.
- **Towards French**, Gemini is still the best.
- NLLB, built for translation, stays ahead of Qwen, a general chat model. For Qwen we kept epoch 2: at epoch 3 the valid loss went up again (overfitting).

**Is the comparison with Gemini fair?** Gemini wrote 150 of its 1,000 Darija answers in Latin letters, although the prompt asked for Arabic script, and these get a score close to 0. On the other 850 sentences, chrF towards Darija is **36.9** for NLLB, **34.7** for Qwen and **32.0** for Gemini: we are still ahead, but by less than in the table. Our models also learned the spelling style of this dataset, which Gemini could not.

**Weak points:** Darija expressions, rare words and long sentences (examples in notebook 05).

BLEU is low towards Darija partly because Darija has no standard spelling: a correct translation can be written in several ways. chrF is more tolerant.

## Run

The notebooks run for free in **Google Colab** (GPU for the training steps) or locally:

```
pip install -r requirements.txt
```

## Author

Nada El Hlimi – Master WISD (USMBA Fès) / EID2 (Université Sorbonne Paris Nord)

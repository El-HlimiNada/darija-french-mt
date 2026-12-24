"""Terjemli: Moroccan Darija <-> French translator."""
import base64
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import streamlit as st

from translator import DarijaTranslator

MODEL_REPO = "El-HlimiNada/nllb-darija-french-ct2"   # small int8 version of our model
UI = Path(__file__).parent / "ui"

st.set_page_config(page_title="Terjemli, traducteur darija-français", page_icon="💬", layout="wide")


@st.cache_resource(show_spinner=False)
def start_translator():
    """Load the model once, in the background, so that the page shows immediately."""
    def load():
        folder = os.environ.get("MODEL_DIR")
        if not folder:
            from huggingface_hub import snapshot_download
            folder = snapshot_download(MODEL_REPO)
        return DarijaTranslator(folder, os.path.join(folder, "tokenizer.json"))

    worker = ThreadPoolExecutor(max_workers=1)   # one translation at a time: small free server
    return worker, worker.submit(load)


@st.cache_data(show_spinner=False, max_entries=500)
def translate(text, to_french):
    worker, model = start_translator()
    return worker.submit(lambda: model.result().translate(text, to_french)).result(timeout=240)


@st.cache_data
def styles():
    font = ""
    for letters, unicode_range in [("arabic", "U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF"),
                                   ("latin", "U+0000-024F,U+2000-206F,U+20AC")]:
        for weight in (400, 500, 600):
            data = base64.b64encode((UI / f"plex-{letters}-{weight}.woff2").read_bytes()).decode()
            font += (f"@font-face{{font-family:'Terjemli Plex';font-weight:{weight};font-display:swap;"
                     f"src:url(data:font/woff2;base64,{data}) format('woff2');unicode-range:{unicode_range}}}")
    hide = ("header[data-testid=stHeader],[data-testid=stToolbar],[data-testid=stDecoration],[data-testid=stStatusWidget]{display:none!important}"
            "[data-testid=stMainBlockContainer]{padding:0!important;max-width:none!important}"
            "[data-testid=stVerticalBlock]{gap:0!important}[data-stale=true]{opacity:1!important}")
    return f"<style>{font}{hide}</style>"


def on_request():
    ask = st.session_state.app.request
    if not ask:
        return
    answer = {"id": ask["id"], "text": "", "read_as": "", "error": False}
    try:
        answer["text"], answer["read_as"] = translate(str(ask["text"])[:400], ask["dir"] == "fr")
    except Exception as error:
        print("translation failed:", repr(error))
        answer["error"] = True
    st.session_state.answer = answer


start_translator()
st.html(styles())
page = st.components.v2.component(
    "terjemli",
    html=(UI / "page.html").read_text("utf-8"),
    css=(UI / "style.css").read_text("utf-8"),
    js=(UI / "page.js").read_text("utf-8"),
    isolate_styles=False,
)
page(key="app", data=st.session_state.get("answer"), on_request_change=on_request)

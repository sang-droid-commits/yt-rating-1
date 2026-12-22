"""A small web page: paste a YouTube link, see the rating.

Run it with:   streamlit run app.py
"""

import os

import streamlit as st

from combine import DO_NOT_RATE, NEEDS_REVIEW
from rate_video import rate_video
from rubric import AREAS

st.set_page_config(page_title="YouTube age rating", page_icon="🎬")
st.title("YouTube age rating")
st.caption(
    "Guidance only, based on New Zealand's G to R18 labels. "
    "Not an official New Zealand classification."
)

link = st.text_input("YouTube link", placeholder="https://www.youtube.com/watch?v=...")
have_youtube_key = bool(os.environ.get("YOUTUBE_API_KEY"))
if not have_youtube_key:
    st.info("No YOUTUBE_API_KEY set, so the tool reads the captions only (no title, tags or YouTube's own 18+ flag).")

if st.button("Rate this video", type="primary", disabled=not link):
    with st.spinner("Reading the captions and rating..."):
        try:
            rating, info = rate_video(link, os.environ.get("YOUTUBE_API_KEY"))
        except ValueError as exc:
            st.error(str(exc))
            st.stop()

    details = info["details"]
    if details:
        st.subheader(details.title)
        st.write(f"{details.channel}" + ("  ·  YouTube marks it 18+" if details.age_restricted else ""))

    left, right = st.columns([1, 3])
    left.metric("Rating", rating.label or "-")
    if rating.status == DO_NOT_RATE:
        right.error(rating.reason_line)
    elif rating.status == NEEDS_REVIEW:
        right.warning(rating.reason_line)
    else:
        right.success(rating.reason_line)

    if rating.content_warnings:
        st.write("**Content warnings:** " + ", ".join(rating.content_warnings))

    if rating.review_reasons:
        st.write("**A person should check this video because:**")
        for reason in rating.review_reasons:
            st.write(f"- {reason}")

    if rating.areas:
        st.write("**Each content area**")
        st.table([
            {
                "Area": AREAS[key],
                "Label": score.label,
                "Strongest moment": score.timestamp or "-",
                "Why": score.reason,
                "Confidence": score.confidence,
            }
            for key, score in rating.areas.items()
        ])

    for note in rating.notes:
        st.caption(note)
    for problem in info["problems"]:
        st.caption(problem)
    if rating.model:
        st.caption(f"Rated by {rating.model}")

    if info["transcript"]:
        with st.expander("Show the captions the tool read"):
            st.text(info["transcript"].as_text())

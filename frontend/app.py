from __future__ import annotations

import os
import time

import requests
import streamlit as st

API_URL = os.getenv("VIDEOGEN_API_URL", "http://localhost:8000")
API_KEY = os.getenv("VIDEOGEN_API_KEY", "dev-key")

st.title("VideoGen Prototype")
prompt = st.text_area("Prompt (100-2000 chars)", height=220)

if st.button("Generate"):
    with st.spinner("Submitting job..."):
        response = requests.post(
            f"{API_URL}/generate-video",
            headers={"X-API-Key": API_KEY},
            json={"prompt": prompt, "duration_secs": 20},
            timeout=20,
        )
    if response.status_code != 202:
        st.error(response.text)
    else:
        data = response.json()
        job_id = data["job_id"]
        st.success(f"Job queued: {job_id}")
        status_placeholder = st.empty()

        while True:
            status_resp = requests.get(
                f"{API_URL}/status/{job_id}", headers={"X-API-Key": API_KEY}, timeout=20
            )
            payload = status_resp.json()
            status_placeholder.info(f"Status: {payload['status']} ({payload['progress']}%)")
            if payload["status"] == "complete":
                st.write("YouTube URL:", payload.get("youtube_url"))
                st.components.v1.iframe(payload.get("youtube_url"), height=400)
                break
            if payload["status"] == "error":
                st.error(payload.get("error_message", "unknown error"))
                break
            time.sleep(10)

import asyncio

import streamlit as st

from plan import run_pipeline

st.title("TripPilot AI")
st.caption("Prices are made-up sample data. Only Chennai to Kerala is covered.")

text = st.text_area(
    "Describe your trip",
    "Five-day trip from Chennai to Kerala for two people, "
    "budget 16000 rupees, beaches, nature and adventure",
)

if st.button("Plan my trip"):
    itinerary = None
    with st.status("Agents are working...", expanded=True) as status:
        try:
            itinerary = asyncio.run(run_pipeline(text, log=st.text))
        except Exception as error:  # for example, the Gemini rate limit
            st.error(f"Something failed: {error}")
        status.update(
            label="Plan ready" if itinerary else "No plan made",
            state="complete" if itinerary else "error",
        )
    if itinerary:
        st.markdown(itinerary)

import streamlit as st
import replicate
import requests
import os

# App UI configuration
st.set_page_config(page_title="AI Music App", page_icon="🎵")
st.title("🎵 AI Music Generator")
st.write("Turn your ideas into a 30-second track!")

# Safely grab the Replicate API token from Streamlit's secure vault
try:
    os.environ["REPLICATE_API_TOKEN"] = st.secrets["REPLICATE_API_TOKEN"]
except KeyError:
    st.error("🚨 API Key not found! Please add REPLICATE_API_TOKEN to your Streamlit secrets.")
    st.stop()

# --- User Inputs ---
genre = st.selectbox(
    "Select a Genre:",
    ["Rock", "KPOP", "Hip Hop", "Rat Pack"]
)

blurb = st.text_area(
    "What is the song about?",
    placeholder="Write a small blurb here..."
)

# --- Generation Logic ---
if st.button("Generate 30-Second Song"):
    if not blurb.strip():
        st.warning("Please enter a blurb about the song before generating.")
    else:
        with st.spinner(f"Generating your {genre} track... (This takes about 1-2 minutes)"):
            try:
                # Construct the instruction for the model
                prompt = f"A {genre} song. The song is about: {blurb}"
                
                # Call Meta's MusicGen model via Replicate
                output = replicate.run(
                    "meta/musicgen:7a76a8258b23fae65c5a22debb8ce6f662659ec8e469c70a382b15312858b5fd",
                    input={
                        "prompt": prompt,
                        "model_version": "stereo-large",
                        "output_format": "mp3",
                        "duration": 30
                    }
                )
                
                # Output is a URL to the generated audio file
                audio_url = output
                
                st.success("Track generated successfully!")
                
                # Display an audio player widget in the app
                st.audio(audio_url, format='audio/mp3')
                
                # Fetch the audio data for the download button
                audio_data = requests.get(audio_url).content
                st.download_button(
                    label="Download MP3",
                    data=audio_data,
                    file_name=f"{genre.lower().replace(' ', '_')}_track.mp3",
                    mime="audio/mp3"
                )
                
            except Exception as e:
                st.error(f"An error occurred during generation: {e}")

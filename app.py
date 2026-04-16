import streamlit as st
import replicate
import requests
import os

# App UI configuration
st.set_page_config(page_title="RJ MUSIC PLUS", page_icon="🎧", layout="centered")

# --- Custom CSS for Aesthetics ---
st.markdown("""
<style>
    /* Main title styling */
    .main-title {
        font-size: 50px !important;
        font-weight: 800;
        color: #FF4B4B; /* Streamlit Red */
        margin-bottom: 0px;
        text-align: center;
    }
    /* Subtitle styling */
    .sub-title {
        font-size: 18px;
        color: #888888;
        text-align: center;
        margin-bottom: 30px;
    }
    /* Style the generate button to make it pop */
    .stButton>button {
        border-radius: 20px;
        font-weight: bold;
        font-size: 18px;
    }
</style>
""", unsafe_allow_html=True)

# --- Header ---
st.markdown('<p class="main-title">🎧 RJ MUSIC PLUS</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Turn your ideas into a professional 30-second track!</p>', unsafe_allow_html=True)
st.divider()

# Safely grab the Replicate API token from Streamlit's secure vault
try:
    os.environ["REPLICATE_API_TOKEN"] = st.secrets["REPLICATE_API_TOKEN"]
except KeyError:
    st.error("🚨 API Key not found! Please add REPLICATE_API_TOKEN to your Streamlit secrets.")
    st.stop()

# --- User Inputs (Using Columns for better layout) ---
col1, col2 = st.columns([1, 2])

with col1:
    genre = st.selectbox(
        "🎶 Select a Genre:",
        ["Rock", "KPOP", "Hip Hop", "Rat Pack", "Synthwave", "Cinematic"]
    )

with col2:
    blurb = st.text_area(
        "📝 What is the song about?",
        placeholder="Describe the vibe, the lyrics, or the story...",
        height=100
    )

st.write("") # Add a little vertical space

# --- Generation Logic ---
# Center the generate button
_, col_btn, _ = st.columns([1, 2, 1])

with col_btn:
    generate_btn = st.button("🚀 Generate Hit Track", use_container_width=True)

if generate_btn:
    if not blurb.strip():
        st.warning("Please enter a blurb about the song before generating.")
    else:
        with st.spinner(f"🔥 Mixing your {genre} track... (This takes about 1-2 minutes)"):
            try:
                # Construct the instruction for the model
                prompt = f"A {genre} song. The song is about: {blurb}"
                
                # Call Meta's MusicGen model via Replicate
                output = replicate.run(
                    "meta/musicgen:671ac645ce5e552cc63a54a2bbff63fcf798043055d2dac5fc9e36a837eedcfb",
                    input={
                        "prompt": prompt,
                        "model_version": "stereo-large",
                        "output_format": "mp3",
                        "duration": 30
                    }
                )
                
                # REPLICATE UPDATE FIX:
                # Extract the URL properly since Replicate now returns FileOutput objects
                if isinstance(output, list):
                    audio_url = output[0].url if hasattr(output[0], 'url') else str(output[0])
                else:
                    audio_url = output.url if hasattr(output, 'url') else str(output)
                
                # --- Success & Results Area ---
                st.success("✨ Track generated successfully!")
                
                # Put the audio player and download button inside a nice visual container
                with st.container():
                    st.markdown("### 🎧 Your New Track")
                    st.audio(audio_url, format='audio/mp3')
                    
                    # Fetch the audio data for the download button
                    audio_data = requests.get(audio_url).content
                    st.download_button(
                        label="💾 Download MP3",
                        data=audio_data,
                        file_name=f"{genre.lower().replace(' ', '_')}_rj_music_plus.mp3",
                        mime="audio/mp3",
                        use_container_width=True
                    )
                
            except Exception as e:
                st.error(f"An error occurred during generation: {e}")

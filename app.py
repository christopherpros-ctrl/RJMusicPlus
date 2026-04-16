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
st.markdown('<p class="sub-title">Turn your ideas into a professional vocal track!</p>', unsafe_allow_html=True)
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
        placeholder="write your inspiration, or lyrics, or ideas here, i.e. A man just bought a Chevy Equinox EV",
        height=100
    )

st.write("") # Add a little vertical space

# --- Generation Logic ---
# Center the generate button
_, col_btn, _ = st.columns([1, 2, 1])

with col_btn:
    generate_btn = st.button("🚀 Generate Vocal Track", use_container_width=True)

if generate_btn:
    if not blurb.strip():
        st.warning("Please enter a blurb about the song before generating.")
    else:
        with st.spinner(f"🎤 Writing lyrics and recording vocals for your {genre} track... (This takes about 2-3 minutes)"):
            try:
                # Call MiniMax's music-2.6 model which supports vocals and automatic lyric generation
                output = replicate.run(
                    "minimax/music-2.6",
                    input={
                        "prompt": f"Genre: {genre}. Theme: {blurb}",
                        "lyrics_optimizer": True
                    }
                )
                
                # Extract the URL properly
                if isinstance(output, list):
                    audio_url = output[0].url if hasattr(output[0], 'url') else str(output[0])
                else:
                    audio_url = output.url if hasattr(output, 'url') else str(output)
                
                # --- Success & Results Area ---
                st.success("✨ Vocal track generated successfully!")
                
                # Put the audio player and download button inside a nice visual container
                with st.container():
                    st.markdown("### 🎧 Your New Track")
                    st.audio(audio_url, format='audio/mp3')
                    
                    # Fetch the audio data for the download button
                    audio_data = requests.get(audio_url).content
                    st.download_button(
                        label="💾 Download MP3",
                        data=audio_data,
                        file_name=f"{genre.lower().replace(' ', '_')}_vocal_track.mp3",
                        mime="audio/mp3",
                        use_container_width=True
                    )
                
            except Exception as e:
                st.error(f"An error occurred during generation: {e}")

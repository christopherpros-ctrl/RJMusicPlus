import streamlit as st
from google import genai

# Initialize the Gemini API client
# Ensure your environment variable GEMINI_API_KEY is set in Streamlit Cloud Secrets
client = genai.Client()

# App UI configuration
st.set_page_config(page_title="Gemini Music App", page_icon="🎵")
st.title("🎵 AI Music Generator")
st.write("Turn your ideas into a 30-second track!")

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
        with st.spinner(f"Generating your {genre} track..."):
            try:
                # Construct the instruction for the model
                prompt = f"Create a 30-second {genre} song. The song is about: {blurb}"
                
                # Call Google's Lyria 3 music model via the Gemini API
                response = client.models.generate_content(
                    model='lyria-3',
                    contents=prompt
                )
                
                # Extract the generated audio bytes from the API response payload
                audio_bytes = response.candidates[0].content.parts[0].inline_data.data
                
                st.success("Track generated successfully!")
                
                # Display an audio player widget in the app
                st.audio(audio_bytes, format='audio/mp3')
                
                # Provide an MP3 Download button
                st.download_button(
                    label="Download MP3",
                    data=audio_bytes,
                    file_name=f"{genre.lower().replace(' ', '_')}_track.mp3",
                    mime="audio/mp3"
                )
                
            except Exception as e:
                st.error(f"An error occurred during generation: {e}")

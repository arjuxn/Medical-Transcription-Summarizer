from builtins import FileNotFoundError
import streamlit as st
import pandas as pd
from summarizer import summarize
import io

st.set_page_config(page_title="Medical Transcription Summarizer", layout="wide", initial_sidebar_state="expanded")

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        color: #1f77b4;
        font-size: 2.5em;
        font-weight: bold;
    }
    .summary-box {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 5px;
        border-left: 4px solid #1f77b4;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown("<div class='main-header'>📋 Medical Transcription Summarizer</div>", unsafe_allow_html=True)
st.markdown("---")

# Sidebar for settings
with st.sidebar:
    st.header("⚙️ Settings")
    num_sentences = st.slider("Number of sentences in summary", min_value=1, max_value=10, value=3, step=1)
    st.info(f"Summary will contain approximately **{num_sentences}** sentences")

# Create tabs for different input methods
tab1, tab2, tab3 = st.tabs(["📝 Text Input", "📤 Upload CSV", "📊 Batch Processing"])

# ============== TAB 1: TEXT INPUT ==============
with tab1:
    st.subheader("Single Transcription")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Enter Medical Transcription:**")
        text_input = st.text_area(
            "Paste your medical transcription here",
            height=250,
            placeholder="Enter medical transcription text...",
            label_visibility="collapsed"
        )
    
    with col2:
        st.write("**Summary:**")
        if text_input.strip():
            with st.spinner("Generating summary..."):
                summary = summarize(text_input)
            st.markdown(f"<div class='summary-box'>{summary}</div>", unsafe_allow_html=True)
            
            # Download button for single summary
            summary_text = f"Original Transcription:\n{text_input}\n\n{'='*50}\n\nSummary:\n{summary}"
            st.download_button(
                label="⬇️ Download Summary",
                data=summary_text,
                file_name="summary.txt",
                mime="text/plain"
            )
        else:
            st.info("Enter a transcription to generate a summary")

# ============== TAB 2: UPLOAD CSV ==============
with tab2:
    st.subheader("Upload Medical Transcriptions CSV")
    
    st.write("Upload a CSV file with a 'transcription' column")
    
    uploaded_file = st.file_uploader("Choose a CSV file", type="csv", key="csv_upload")
    
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            
            if 'transcription' not in df.columns:
                st.error("❌ CSV must contain a 'transcription' column")
            else:
                st.success(f"✅ File loaded successfully! Found {len(df)} transcriptions")
                
                # Display preview
                with st.expander("Preview Data"):
                    st.dataframe(df.head())
                
                if st.button("🚀 Process All Transcriptions"):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    summaries = []
                    for idx, transcription in enumerate(df['transcription']):
                        summary = summarize(str(transcription))
                        summaries.append(summary)
                        
                        progress = (idx + 1) / len(df)
                        progress_bar.progress(progress)
                        status_text.text(f"Processing: {idx + 1}/{len(df)}")
                    
                    df['summary'] = summaries
                    
                    st.success("✅ All transcriptions processed!")
                    
                    with st.expander("View Results"):
                        st.dataframe(df, use_container_width=True)
                    
                    # Download results
                    csv_buffer = io.StringIO()
                    df.to_csv(csv_buffer, index=False)
                    csv_data = csv_buffer.getvalue()
                    
                    st.download_button(
                        label="⬇️ Download Results as CSV",
                        data=csv_data,
                        file_name="summaries.csv",
                        mime="text/csv"
                    )
        
        except Exception as e:
            st.error(f"❌ Error processing file: {str(e)}")

# ============== TAB 3: BATCH PROCESSING ==============
with tab3:
    st.subheader("Batch Processing from Dataset")
    
    st.info("Process multiple random samples from the medical transcriptions dataset")
    
    num_samples = st.slider("Number of transcriptions to process", min_value=1, max_value=50, value=5, step=1)
    
    if st.button("🎲 Generate Sample Summaries"):
        try:
            data = pd.read_csv("dataset/medical_transcriptions.csv")
            samples = data['transcription'].sample(n=min(num_samples, len(data))).reset_index(drop=True)
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            summaries = []
            for idx, transcription in enumerate(samples):
                summary = summarize(str(transcription))
                summaries.append(summary)
                
                progress = (idx + 1) / len(samples)
                progress_bar.progress(progress)
                status_text.text(f"Processing: {idx + 1}/{len(samples)}")
            
            results_df = pd.DataFrame({
                'Transcription': samples,
                'Summary': summaries
            })
            
            st.success("✅ Summaries generated!")
            
            with st.expander("View All Results"):
                st.dataframe(results_df, use_container_width=True)
            
            # Download results
            csv_buffer = io.StringIO()
            results_df.to_csv(csv_buffer, index=False)
            csv_data = csv_buffer.getvalue()
            
            st.download_button(
                label="⬇️ Download Batch Results as CSV",
                data=csv_data,
                file_name="batch_summaries.csv",
                mime="text/csv"
            )
        
        except FileNotFoundError as fnf:
            st.error("❌ Dataset file not found. Please ensure 'dataset/medical_transcriptions.csv' exists.")
        except Exception as e:
            st.error(f"❌ Error processing batch: {str(e)}")

st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: gray; font-size: 0.9em;'>
    Built with Streamlit | Medical Transcription Summ
arizer
    </div>
""", unsafe_allow_html=True)

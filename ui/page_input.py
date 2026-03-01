"""
Input Page — Collect user requirements via text, voice, or document.

Owner: Dhayananth (Team 2)
Version: 1.0.0
"""

import sys, os
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import streamlit as st
from config.settings import SUPPORTED_AUDIO_FORMATS, MAX_AUDIO_SIZE_MB
from orchestration.runner import PipelineRunner
from guardrails.input_guard import validate_input


def render_input_page():
    st.header("📝 Enter Your Requirements")
    st.markdown(
        "Describe your software project requirements. "
        "You can type, upload a document, or record/upload audio."
    )

    # ============== INPUT METHOD TABS ==============
    tab_text, tab_voice, tab_doc = st.tabs(["✏️ Text", "🎤 Voice", "📄 Document"])

    raw_input = ""
    input_type = "text"

    with tab_text:
        raw_input = st.text_area(
            "Describe your project requirements:",
            height=300,
            placeholder=(
                "Example: We need a hospital management system that handles "
                "patient registration, doctor scheduling, appointment booking, "
                "billing, and pharmacy management. The system must comply with "
                "HIPAA regulations and support multiple user roles including "
                "admin, doctor, nurse, receptionist, and patient..."
            ),
        )

    with tab_voice:
        st.info(
            f"Upload an audio file ({', '.join(SUPPORTED_AUDIO_FORMATS)}). "
            f"Max size: {MAX_AUDIO_SIZE_MB} MB."
        )
        audio_file = st.file_uploader(
            "Upload audio",
            type=[fmt.lstrip(".") for fmt in SUPPORTED_AUDIO_FORMATS],
            key="audio_upload",
        )
        if audio_file:
            st.audio(audio_file)
            if st.button("🎙️ Transcribe Audio"):
                with st.spinner("Transcribing with Whisper..."):
                    try:
                        from agents.transcriber import transcribe_bytes
                        raw_input = transcribe_bytes(
                            audio_file.getvalue(), audio_file.name
                        )
                        input_type = "voice"
                        st.success("Transcription complete!")
                        st.text_area("Transcribed text:", value=raw_input, height=200)
                    except Exception as e:
                        st.error(f"Transcription failed: {e}")

    with tab_doc:
        doc_file = st.file_uploader(
            "Upload a document (.txt, .md)",
            type=["txt", "md"],
            key="doc_upload",
        )
        if doc_file:
            raw_input = doc_file.getvalue().decode("utf-8")
            input_type = "document"
            st.text_area("Document content:", value=raw_input[:2000], height=200)

    # ============== VALIDATION + LAUNCH ==============
    st.divider()

    col1, col2 = st.columns([3, 1])
    with col1:
        if raw_input:
            guard_result = validate_input(raw_input)
            if guard_result.warnings:
                for w in guard_result.warnings:
                    st.warning(f"⚠️ {w}")
            if not guard_result.passed:
                for v in guard_result.violations:
                    st.error(f"❌ {v}")

    with col2:
        launch_disabled = not raw_input.strip() or len(raw_input.strip()) < 30
        if st.button(
            "🚀 Generate Backlog",
            type="primary",
            disabled=launch_disabled,
            use_container_width=True,
        ):
            guard_result = validate_input(raw_input)
            if not guard_result.passed:
                st.error("Please fix input issues before proceeding.")
            else:
                with st.spinner("Initializing pipeline..."):
                    runner = PipelineRunner()
                    session_id = runner.start(
                        guard_result.sanitized_input, input_type
                    )
                    st.session_state.pipeline_runner = runner
                    st.session_state.session_id = session_id
                    st.session_state.current_page = "pipeline"
                    st.rerun()

    # ============== EXAMPLE INPUTS ==============
    with st.expander("💡 Example Inputs"):
        examples = {
            "Hospital Management": (
                "Build a hospital management system that handles patient registration, "
                "doctor scheduling, appointment booking, billing, and pharmacy inventory. "
                "Must comply with HIPAA. Users include Admin, Doctor, Nurse, Receptionist, Patient."
            ),
            "E-Commerce Platform": (
                "Create an e-commerce platform with product catalog, shopping cart, "
                "checkout, payment processing, order tracking, and review system. "
                "Must handle GDPR for EU customers. Support seller and buyer roles."
            ),
            "Learning Management System": (
                "Develop an LMS with course creation, student enrollment, progress tracking, "
                "quiz and assignment management, grading, and certificate generation. "
                "Needs SOC2 compliance. Roles: Admin, Instructor, Student, Parent."
            ),
        }
        for name, text in examples.items():
            if st.button(f"Use: {name}", key=f"example_{name}"):
                st.session_state["example_input"] = text
                st.rerun()

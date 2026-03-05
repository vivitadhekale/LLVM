import streamlit as st
import os
from datetime import datetime
import zipfile
import shutil
from pipeline.merge_pipeline import run_full_pipeline

# ---------------------------------------------------
# Page Config
# ---------------------------------------------------
st.set_page_config(
    page_title="C++ Repo Merge System",
    layout="wide"
)

# ---------------------------------------------------
# Session State Initialization
# ---------------------------------------------------
if "sessions" not in st.session_state:
    st.session_state.sessions = []

if "active_session" not in st.session_state:
    st.session_state.active_session = None

def unzip_repository(zip_path, extract_to):
    if os.path.exists(extract_to):
        shutil.rmtree(extract_to)

    os.makedirs(extract_to, exist_ok=True)

    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)

    return extract_to

# ---------------------------------------------------
# Sidebar - Code Sessions
# ---------------------------------------------------

with st.sidebar:

    st.title("Code Sessions")

    # New Session Button
    if st.button("➕ New Session"):
        session_name = f"Session {len(st.session_state.sessions) + 1}"
        st.session_state.sessions.append({
            "name": session_name,
            "created_at": datetime.now()
        })
        st.session_state.active_session = session_name

    st.markdown("---")

    # Display Sessions
    if len(st.session_state.sessions) == 0:
        st.warning("No sessions created.")
    else:
        for session in st.session_state.sessions:
            if st.button(session["name"]):
                st.session_state.active_session = session["name"]

    st.markdown("---")
    st.caption("C++ Repo Merger")


# ---------------------------------------------------
# Main Screen
# ---------------------------------------------------
st.title("C++ Repo Merge System")
st.caption("Analyze and merge two C++ repositories using AST & LLM")

st.markdown("---")


# ---------------------------------------------------
# Repo Upload Section
# ---------------------------------------------------
st.subheader("Upload Repositories")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📂 Upload OLD Repository")
    old_repo = st.file_uploader(
        "Upload old repository (ZIP)",
        type=["zip"],
        key="old_repo"
    )

with col2:
    st.markdown("### 📂 Upload NEW Repository")
    new_repo = st.file_uploader(
        "Upload new repository (ZIP)",
        type=["zip"],
        key="new_repo"
    )

st.markdown("---")

# ---------------------------------------------------
# Process Button
# ---------------------------------------------------
if st.button("🚀 Start Analysis & Merge", use_container_width=True):

    if old_repo is None or new_repo is None:
        st.error("Please upload both repositories.")
    else:
        st.success("Repositories uploaded successfully!")

        os.makedirs("temp", exist_ok=True)

        old_zip_path = os.path.join("temp", old_repo.name)
        new_zip_path = os.path.join("temp", new_repo.name)

        with open(old_zip_path, "wb") as f:
            f.write(old_repo.getbuffer())

        with open(new_zip_path, "wb") as f:
            f.write(new_repo.getbuffer())

        # Unzip
        old_repo_path = unzip_repository(old_zip_path, "temp/old_repo")
        new_repo_path = unzip_repository(new_zip_path, "temp/new_repo")

        st.success("Repositories extracted successfully!")

        st.info(f"Old Repo Path: {old_repo_path}")
        st.info(f"New Repo Path: {new_repo_path}")

        # 🔥 Call your pipeline here
        # run_merge_pipeline(old_repo_path, new_repo_path)
        result = run_full_pipeline(old_repo_path, new_repo_path, st.info)

        if result:

            diff = result["diff"]
            fig = result["figure"]

            st.header("📊 AST Diff Summary")

            # --------------------------------------------------
            # ADDED
            # --------------------------------------------------
            st.subheader("🟢 Added Functions")

            if diff["added_functions"]:
                for func in diff["added_functions"]:
                    st.success(func)
            else:
                st.info("No functions added.")

            # --------------------------------------------------
            # REMOVED
            # --------------------------------------------------
            st.subheader("🔴 Removed Functions")

            if diff["removed_functions"]:
                for func in diff["removed_functions"]:
                    st.error(func)
            else:
                st.info("No functions removed.")

            # --------------------------------------------------
            # MODIFIED
            # --------------------------------------------------
            st.subheader("🟡 Modified Functions")

            if diff["modified_functions"]:
                for item in diff["modified_functions"]:

                    with st.expander(f"🔄 {item['name']}"):
                        for field, values in item["changes"].items():
                            old_val, new_val = values
                            st.write(f"**{field}**")
                            st.write(f"Old: `{old_val}`")
                            st.write(f"New: `{new_val}`")
                            st.markdown("---")
            else:
                st.info("No functions modified.")

            # --------------------------------------------------
            # GRAPH
            # --------------------------------------------------
            # if fig:
            #     st.header("📈 Impact Visualization")
            #     st.pyplot(fig)
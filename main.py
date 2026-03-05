from pipeline.merge_pipeline import process_repo
from db.db_manager import DBManager

if __name__ == "__main__":

    print("Starting CLI Processing...")

    # Reset DB
    import os
    if os.path.exists("ast_data.db"):
        os.remove("ast_data.db")

    # Process repos
    old_id = process_repo("repo1", "OLD_REPO", print)
    new_id = process_repo("repo2", "NEW_REPO", print)

    print("Processing completed successfully.")
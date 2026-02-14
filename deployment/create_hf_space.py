"""
Script to create and upload files to Hugging Face Space
"""

import os
from huggingface_hub import HfApi, create_repo
from huggingface_hub.utils import RepositoryNotFoundError

# Configuration
HF_USERNAME = "RahulSingh211"
SPACE_NAME = "FoodHub-Chatbot"
HF_TOKEN = os.environ.get("HF_TOKEN")

def create_and_upload_space():
    """Create Hugging Face Space and upload files"""
    
    if not HF_TOKEN:
        print("❌ HF_TOKEN environment variable not set!")
        return
    
    # Initialize HuggingFace API
    api = HfApi()
    
    # Create repository ID
    repo_id = f"{HF_USERNAME}/{SPACE_NAME}"
    
    try:
        # Try to create the repository
        print(f"Creating Space: {repo_id}")
        create_repo(
            repo_id=repo_id,
            repo_type="space",
            space_sdk="gradio",
            token=HF_TOKEN,
            exist_ok=True
        )
        print(f"✓ Space created/verified: {repo_id}")
    except Exception as e:
        print(f"Repository creation info: {e}")
    
    # Upload files
    deployment_folder = "foodhub_chatbot/deployment"
    modules_folder = "foodhub_chatbot/modules"
    
    files_to_upload = [
        (f"{deployment_folder}/app.py", "app.py"),
        (f"{deployment_folder}/requirements.txt", "requirements.txt"),
        (f"{deployment_folder}/Dockerfile", "Dockerfile"),
        (f"{deployment_folder}/README.md", "README.md"),
        (f"{modules_folder}/chatbot_core.py", "modules/chatbot_core.py"),
        ("foodhub_chatbot/data/customer_orders.db", "customer_orders.db"),
    ]
    
    print("\nUploading files to Space...")
    for local_path, repo_path in files_to_upload:
        if os.path.exists(local_path):
            try:
                api.upload_file(
                    path_or_fileobj=local_path,
                    path_in_repo=repo_path,
                    repo_id=repo_id,
                    repo_type="space",
                    token=HF_TOKEN
                )
                print(f"✓ Uploaded: {repo_path}")
            except Exception as e:
                print(f"❌ Error uploading {repo_path}: {e}")
        else:
            print(f"⚠️ File not found: {local_path}")
    
    print(f"\n✅ Deployment completed!")
    print(f"🌐 Your Space URL: https://huggingface.co/spaces/{repo_id}")
    print(f"\n⚠️ Don't forget to add GROQ_API_KEY to your Space secrets!")

if __name__ == "__main__":
    create_and_upload_space()

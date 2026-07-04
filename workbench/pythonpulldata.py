from huggingface_hub import snapshot_download

snapshot_download(
    repo_id="totalorganfailure/lobster-data",
    repo_type="dataset",
    local_dir="data/lobster_hf",
)
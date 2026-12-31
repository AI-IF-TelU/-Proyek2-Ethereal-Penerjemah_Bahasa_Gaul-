"""One-command deployment script to publish BAKUIN live on Hugging Face Spaces (Docker SDK, 16 GB RAM CPU).

Usage:
  1. Login once: `hf auth login` (or set `HF_TOKEN` environment variable)
  2. Deploy Space (live web UI + API):
       python scripts/deploy_hf_space.py --space-id <hf-username>/bakuin
  3. Optional — also upload local GGUF Q4_K_M to a public HF Model repo and bind it to the Space:
       python scripts/deploy_hf_space.py --space-id <hf-username>/bakuin \
         --model-repo <hf-username>/bakuin-qwen2.5-3b-gguf \
         --gguf-path models/gguf/bakuin-tuned-q4_k_m.gguf
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from huggingface_hub import HfApi

ROOT = Path(__file__).resolve().parents[1]
HF_DIR = ROOT / "deploy" / "hf_space"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--space-id", required=True, help="Target HF Space ID, e.g. username/bakuin")
    parser.add_argument("--model-repo", default="", help="Optional HF Model repo ID hosting the GGUF file")
    parser.add_argument("--gguf-path", type=Path, default=None, help="Optional local path to bakuin-tuned-q4_k_m.gguf")
    parser.add_argument("--hf-file", default="bakuin-tuned-q4_k_m.gguf", help="GGUF filename inside --model-repo")
    parser.add_argument("--private", action="store_true", help="Create private Space (default: public for grading)")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    token = os.getenv("HF_TOKEN") or None
    api = HfApi(token=token)

    who = api.whoami()
    print(f"Authenticated on Hugging Face as: {who.get('name', 'unknown')}")

    if args.model_repo and args.gguf_path:
        if not args.gguf_path.is_file():
            raise FileNotFoundError(f"GGUF file not found: {args.gguf_path}")
        print(f"Creating/ensuring model repo: {args.model_repo}")
        api.create_repo(repo_id=args.model_repo, repo_type="model", private=args.private, exist_ok=True)
        print(f"Uploading {args.gguf_path.name} ({args.gguf_path.stat().st_size / (1024**3):.2f} GiB)...")
        api.upload_file(
            path_or_fileobj=str(args.gguf_path),
            path_in_repo=args.hf_file,
            repo_id=args.model_repo,
            repo_type="model",
            commit_message="Upload verified BAKUIN Q4_K_M GGUF weights",
        )
        # Upload Qwen Research License & NOTICE alongside weights
        for legal_name in ("LICENSE", "NOTICE"):
            legal_path = ROOT / "reports" / "t005-final" / "merged" / legal_name
            if legal_path.is_file():
                api.upload_file(
                    path_or_fileobj=str(legal_path),
                    path_in_repo=legal_name,
                    repo_id=args.model_repo,
                    repo_type="model",
                    commit_message=f"Include Qwen Research {legal_name}",
                )

    print(f"Creating/ensuring public Docker Space: {args.space_id}")
    api.create_repo(
        repo_id=args.space_id,
        repo_type="space",
        space_sdk="docker",
        private=args.private,
        exist_ok=True,
    )

    # Upload deployment root files
    root_uploads = [
        (HF_DIR / "README.md", "README.md"),
        (HF_DIR / "Dockerfile", "Dockerfile"),
        (HF_DIR / "requirements.txt", "requirements-space.txt"),
        (HF_DIR / "start.sh", "start.sh"),
        (ROOT / "reports" / "eval_predictions.csv", "reports/eval_predictions.csv"),
        (ROOT / "reports" / "hybrid_ablation_metrics.json", "reports/hybrid_ablation_metrics.json"),
    ]
    for local_path, remote_path in root_uploads:
        api.upload_file(
            path_or_fileobj=str(local_path),
            path_in_repo=remote_path,
            repo_id=args.space_id,
            repo_type="space",
            commit_message=f"Deploy {remote_path}",
        )

    # Upload code, frozen prompt, and MIT lexicon folders
    for local_dir, remote_dir in [
        (ROOT / "src", "src"),
        (ROOT / "prompts", "prompts"),
        (ROOT / "data" / "lexicon", "data/lexicon"),
    ]:
        api.upload_folder(
            folder_path=str(local_dir),
            path_in_repo=remote_dir,
            repo_id=args.space_id,
            repo_type="space",
            ignore_patterns=["__pycache__", "*.pyc", ".gitkeep"],
            commit_message=f"Deploy {remote_dir}/",
        )

    if args.model_repo:
        api.add_space_variable(repo_id=args.space_id, key="HF_MODEL_REPO", value=args.model_repo)
        api.add_space_variable(repo_id=args.space_id, key="HF_MODEL_FILE", value=args.hf_file)
        print(f"Configured Space variables: HF_MODEL_REPO={args.model_repo}, HF_MODEL_FILE={args.hf_file}")

    print(f"\nDeployment uploaded! Public Space URL:\n  https://huggingface.co/spaces/{args.space_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

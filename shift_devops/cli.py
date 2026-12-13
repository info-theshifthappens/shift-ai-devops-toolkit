import argparse
import json
import os
import shlex
import subprocess
import sys
from importlib.resources import files
from pathlib import Path
from urllib.error import URLError
from .cost import summarize, ai_advice
from .security import scan


def deployment(args):
    path = Path(args.source).resolve()
    if not path.is_dir():
        raise ValueError("Source must be an existing artifact directory")
    if args.provider == "aws":
        if not args.bucket:
            raise ValueError("--bucket is required for AWS")
        cmd = ["aws", "s3", "sync", str(path), "s3://" + args.bucket, "--no-follow-symlinks"]
        if args.region:
            cmd += ["--region", args.region]
    else:
        if not args.account or not args.container:
            raise ValueError("--account and --container are required for Azure")
        cmd = ["az", "storage", "blob", "upload-batch", "--source", str(path), "--account-name", args.account, "--destination", args.container, "--auth-mode", "login", "--overwrite", "false"]
    print(shlex.join(cmd), flush=True)
    if args.execute:
        if any(p.is_symlink() for p in path.rglob("*")):
            raise ValueError("Artifact directory contains symlinks; remove them first")
        return subprocess.run(cmd, check=False).returncode
    print("Dry run only. Add --execute to upload; cloud charges may apply.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="shift-devops")
    sub = parser.add_subparsers(dest="command", required=True)
    cost = sub.add_parser("cost", help="Summarize normalized cloud cost CSV")
    cost.add_argument("csv")
    cost.add_argument("--ai", action="store_true", help="Send aggregated service totals to OpenAI; may incur cost")
    cost.add_argument("--model", default=os.getenv("OPENAI_MODEL"))
    security = sub.add_parser("scan", help="Scan directory for common risky patterns")
    security.add_argument("path")
    pipeline = sub.add_parser("pipeline", help="Generate GitHub Actions Python CI")
    pipeline.add_argument("--output", default=".github/workflows/ci.yml")
    deploy = sub.add_parser("deploy", help="Upload artifacts to private AWS/Azure storage")
    deploy.add_argument("provider", choices=["aws", "azure"])
    deploy.add_argument("source")
    deploy.add_argument("--bucket")
    deploy.add_argument("--region")
    deploy.add_argument("--account")
    deploy.add_argument("--container")
    deploy.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "cost":
            report = summarize(args.csv)
            if args.ai:
                report["ai_recommendations"] = ai_advice(report, args.model)
            print(json.dumps(report, indent=2))
        elif args.command == "scan":
            report = scan(args.path)
            print(json.dumps(report, indent=2))
            return 1 if report["findings"] else 0
        elif args.command == "pipeline":
            target = Path(args.output)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("x", encoding="utf-8") as f:
                f.write(files("shift_devops").joinpath("pipeline.yml").read_text())
            print(f"Created {target}; existing files are never overwritten.")
        else:
            return deployment(args)
    except (ValueError, OSError, URLError, ArithmeticError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2
    return 0

#!/usr/bin/env python3
"""CLI entry point for scheduled agent runs."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orchestrator.flows import run_analysis_flow, run_full_pipeline, run_ingestion_flow, run_publish_flow


def main():
    parser = argparse.ArgumentParser(description="Autonomous SEO Agent CLI")
    parser.add_argument(
        "job",
        choices=["ingestion", "analysis", "publish", "full"],
        default="full",
        nargs="?",
    )
    args = parser.parse_args()

    runners = {
        "ingestion": run_ingestion_flow,
        "analysis": run_analysis_flow,
        "publish": run_publish_flow,
        "full": run_full_pipeline,
    }
    result = runners[args.job]()
    print(result)


if __name__ == "__main__":
    main()

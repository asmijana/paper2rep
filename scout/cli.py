from __future__ import annotations
from pathlib import Path
import argparse
import pandas as pd
from .all_agents import paper_processing_agent, briefing_agent
from .misc import ensure_path

def main():

    ap = argparse.ArgumentParser()
    ap.add_argument("query", type=str)
    ap.add_argument("--topk", type=int, default=20)
    ap.add_argument("--target", type=int, default=15)
    ap.add_argument("--model", type=str, default="phi3:mini")
    ap.add_argument("--output_dir", type=str, default="out")
    args = ap.parse_args()

    rows = paper_processing_agent(
        query = args.query,
        topk = args.topk,
        model = args.model,
        target = args.target,
    )
    
    overall_brief = briefing_agent(
        model = args.model,
        rows = rows,
    )

    json_path = ensure_path(args.output_dir) / "outputs.jsonl"
    csv_path = ensure_path(args.output_dir) / "outputs.csv"
    report_path = ensure_path(args.output_dir) / "report.md"

    with json_path.open("w") as f:
        for r in rows:
            f.write(r.model_dump_json() + "\n")

    df = pd.DataFrame([r.model_dump() for r in rows])
    df.to_csv(csv_path, index=False)

    with report_path.open("w") as f:
        f.write(overall_brief + "\n")

    print(f"Files written \n {json_path} \n {csv_path} \n {report_path} \n")
    
if __name__ == "__main__":
    main()
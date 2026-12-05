"""Run:  python main.py --cv data/cv.json --vacancy data/vacancy.json"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from cover_letter_graph import build_graph  # noqa: E402
from cover_letter_graph.config import settings  # noqa: E402
from cover_letter_graph.utils import load_json  # noqa: E402


def parse_args():
    p = argparse.ArgumentParser(description="Multi-agent cover letter generator (LangGraph)")
    p.add_argument("--cv", default="data/cv.json")
    p.add_argument("--vacancy", default="data/vacancy.json")
    p.add_argument("--out", default="output")
    p.add_argument("--pass-score", type=int, default=settings.pass_score)
    p.add_argument("--max-attempts", type=int, default=settings.max_attempts)
    p.add_argument("--draw", action="store_true", help="Print the graph as a Mermaid diagram and exit")
    return p.parse_args()


def print_hr(review: dict) -> None:
    print("\n=== HR EVALUATION ===")
    if "error" in review:
        print(f"HR evaluation failed: {review['error']}\nThe cover letter itself was saved; re-run to retry HR.")
        return
    print(f"Score: {review['overall_score']}/10 | Recommendation: {review['recommendation']}")
    for title, key in (("Must-have requirements", "must_have_checks"), ("Nice-to-have requirements", "nice_to_have_checks"),
                       ("Red flags", "red_flags"), ("Strengths", "strengths"), ("Gaps", "gaps")):
        if review[key]:
            print(f"\n{title}:")
            for item in review[key]:
                print(f"  - {item}")
    print(f"\nSummary: {review['summary']}")


def main() -> None:
    args = parse_args()
    app = build_graph(pass_score=args.pass_score, max_attempts=args.max_attempts)

    if args.draw:
        print(app.get_graph().draw_mermaid())
        return

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    state = {"cv": load_json(args.cv), "vacancy": load_json(args.vacancy), "attempt": 0, "history": []}

    for update in app.stream(state, stream_mode="updates"):
        for node, out in update.items():
            state.update(out)
            if node == "writer":
                print(f"[writer]    draft #{out['attempt']} written")
            elif node == "applicant":
                last = out["history"][-1]
                print(f"[applicant] draft #{last['attempt']} scored {last['score']}/10")
                # save the best letter right away, so nothing is lost if a later step is slow or fails
                (out_dir / "cover_letter.txt").write_text(state["best_letter"], encoding="utf-8")
                if last["score"] >= args.pass_score or last["attempt"] >= args.max_attempts:
                    print("[hr]        evaluating the final letter (can take a few minutes)...")
            elif node == "hr":
                print("[hr]        evaluation finished")

    best = max(state["history"], key=lambda h: h["score"])
    if best["score"] < args.pass_score:
        print(f"\nNote: no draft reached {args.pass_score}/10 after {args.max_attempts} attempts. "
              f"Using the best one (#{best['attempt']}, {best['score']}/10).")

    (out_dir / "cover_letter.txt").write_text(state["best_letter"], encoding="utf-8")
    report = {
        "attempts": [{k: h[k] for k in ("attempt", "score", "review")} for h in state["history"]],
        "hr_review": state["hr_review"],
    }
    (out_dir / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n=== FINAL COVER LETTER ===\n")
    print(state["best_letter"])
    print_hr(state["hr_review"])
    print(f"\nSaved to {out_dir}/cover_letter.txt and {out_dir}/report.json")


if __name__ == "__main__":
    main()

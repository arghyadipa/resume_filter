#!/usr/bin/env python3
"""CLI entry point for the Resume Analyzer Agent."""

import argparse
import json
import sys
import os

from analyzer import ResumeAnalyzer


def read_text_file(path: str) -> str:
    """Read and return contents of a text file."""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def main():
    parser = argparse.ArgumentParser(
        description="AI Resume Analyzer Agent — evaluate resumes against job descriptions using RAG.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  # Analyze a text resume against a JD file
  python main.py --resume resume.txt --jd job_description.txt

  # Analyze a PDF resume
  python main.py --resume resume.pdf --jd job_description.txt

  # Save output to a file
  python main.py --resume resume.txt --jd jd.txt --output result.json

  # Use the interactive mode
  python main.py --interactive
""",
    )

    parser.add_argument(
        "--resume",
        help="Path to the resume file (PDF or plain text).",
    )
    parser.add_argument(
        "--jd",
        help="Path to the job description text file.",
    )
    parser.add_argument(
        "--output", "-o",
        help="Path to write the JSON output (default: stdout).",
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode — paste resume and JD directly.",
    )

    args = parser.parse_args()

    if not args.interactive and (not args.resume or not args.jd):
        parser.error("Either provide --resume and --jd, or use --interactive mode.")

    print("Loading semantic model... (first run downloads the model)", file=sys.stderr)
    agent = ResumeAnalyzer()
    print("Model loaded.\n", file=sys.stderr)

    if args.interactive:
        resume_text, jd_text = _interactive_input()
    else:
        resume_text = _load_resume(args.resume)
        jd_text = read_text_file(args.jd)

    print("Analyzing resume against job description...\n", file=sys.stderr)
    result = agent.analyze(resume_text, jd_text)
    output_json = json.dumps(result, indent=2, ensure_ascii=False)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output_json)
        print(f"Results written to {args.output}", file=sys.stderr)
    else:
        print(output_json)

    # Print summary to stderr for quick reading
    _print_summary(result)


def _load_resume(path: str) -> str:
    """Load resume from PDF or text file."""
    if path.lower().endswith(".pdf"):
        from resume_parser import extract_text_from_pdf
        return extract_text_from_pdf(path)
    return read_text_file(path)


def _interactive_input() -> tuple[str, str]:
    """Collect resume and JD text interactively."""
    print("=" * 60, file=sys.stderr)
    print("PASTE YOUR RESUME TEXT BELOW", file=sys.stderr)
    print("(Enter a blank line followed by 'END' on its own line to finish)", file=sys.stderr)
    print("=" * 60, file=sys.stderr)

    resume_lines = _read_until_end()

    print("\n" + "=" * 60, file=sys.stderr)
    print("PASTE THE JOB DESCRIPTION BELOW", file=sys.stderr)
    print("(Enter a blank line followed by 'END' on its own line to finish)", file=sys.stderr)
    print("=" * 60, file=sys.stderr)

    jd_lines = _read_until_end()

    return "\n".join(resume_lines), "\n".join(jd_lines)


def _read_until_end() -> list[str]:
    """Read lines from stdin until 'END' is entered on its own line."""
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip().upper() == "END":
            break
        lines.append(line)
    return lines


def _print_summary(result: dict):
    """Print a human-readable summary to stderr."""
    print("\n" + "=" * 60, file=sys.stderr)
    print(f"  MATCH SCORE: {result['match_score']}%", file=sys.stderr)
    print("=" * 60, file=sys.stderr)

    if result["matched_skills"]:
        print(f"\n  Matched Skills ({len(result['matched_skills'])}):", file=sys.stderr)
        for s in result["matched_skills"]:
            print(f"    ✓ {s}", file=sys.stderr)

    if result["partial_matches"]:
        print(f"\n  Partial Matches ({len(result['partial_matches'])}):", file=sys.stderr)
        for s in result["partial_matches"]:
            print(f"    ~ {s}", file=sys.stderr)

    if result["missing_skills"]:
        print(f"\n  Missing Skills ({len(result['missing_skills'])}):", file=sys.stderr)
        for s in result["missing_skills"]:
            print(f"    ✗ {s}", file=sys.stderr)

    print(f"\n  Experience: {result['experience_analysis']}", file=sys.stderr)
    print(f"  Projects: {result['project_analysis']}", file=sys.stderr)

    if result.get("improvement_suggestions"):
        print("\n  Improvement Suggestions:", file=sys.stderr)
        for i, tip in enumerate(result["improvement_suggestions"], 1):
            print(f"    {i}. {tip}", file=sys.stderr)

    if result.get("suggested_project_ideas"):
        print("\n  Suggested Project Ideas:", file=sys.stderr)
        for i, idea in enumerate(result["suggested_project_ideas"], 1):
            print(f"    {i}. {idea}", file=sys.stderr)

    print("", file=sys.stderr)


if __name__ == "__main__":
    main()

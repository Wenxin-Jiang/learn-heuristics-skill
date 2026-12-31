"""Copy the portable skill into a project or print its standalone instructions."""

import argparse
from pathlib import Path
import shutil
import sys

SOURCE = Path(__file__).resolve().parents[1] / "skills" / "learn-heuristics"
# Several clients read the same .agents directory. Install there once.
LOCATIONS = {
    "shared": ".agents",
    "codex": ".agents",
    "claude-code": ".claude",
    "copilot": ".github",
    "gemini-cli": ".gemini",
    "cursor": ".cursor",
    "opencode": ".opencode",
    "cline": ".cline",
    "devin": ".devin",
    "windsurf": ".windsurf",
    "grok": ".grok",
}


def prompt():
    text = (SOURCE / "SKILL.md").read_text(encoding="utf-8")
    return text.split("---\n", 2)[2].split("\n## Optional resources", 1)[0].strip()


def install(directory):
    target = directory / SOURCE.name
    if target.exists() or target.is_symlink():
        raise FileExistsError(f"Destination already exists: {target}")
    # Copy just the distribution, never local bytecode, extra scripts or symlinks.
    files = ("SKILL.md", "agents/openai.yaml", "references/experiments.md",
             "references/scoring.md", "scripts/compare.py")
    for name in files:
        src = SOURCE / name
        if not src.is_file() or src.resolve() != src:
            raise ValueError(f"Missing or linked file: {name}")
    target.mkdir(parents=True)
    try:
        for name in files:
            path = target / name
            path.parent.mkdir(exist_ok=True)
            shutil.copyfile(SOURCE / name, path)
    except OSError:
        shutil.rmtree(target)
        raise
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--project", type=Path, help="existing project root")
    mode.add_argument("--skills-dir", type=Path, help="custom parent directory for skills")
    mode.add_argument("--prompt", action="store_true", help="print plain Markdown instead")
    parser.add_argument("--agent", choices=sorted(LOCATIONS), help="project layout, default shared")
    args = parser.parse_args()
    if args.agent and not args.project:
        parser.error("--agent requires --project")
    if args.prompt:
        print(prompt())
        return
    directory = args.skills_dir
    if args.project:
        project = args.project.expanduser().resolve()
        if not project.is_dir():
            parser.error("the project must be an existing directory")
        directory = project / LOCATIONS[args.agent or "shared"] / "skills"
        if not directory.resolve().is_relative_to(project):
            parser.error("skills directory links outside project")
    try:
        print(install(directory.expanduser()))
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))


if __name__ == "__main__":
    main()

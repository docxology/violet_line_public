from _cli import require_no_arguments
from violet_line.publication import publication_issues

if __name__ == "__main__":
    require_no_arguments("check_publication.py")
    issues = publication_issues()
    if issues:
        raise SystemExit("\n".join(issues))
    print("PASS publication metadata, manuscript fences, claim map and synthetic vectors")

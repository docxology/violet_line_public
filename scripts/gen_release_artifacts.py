from _cli import require_no_arguments
from violet_line.release_artifacts import build_release_artifacts

if __name__ == "__main__":
    require_no_arguments("gen_release_artifacts.py")
    print(build_release_artifacts())

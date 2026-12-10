from _cli import require_no_arguments
from violet_line.release_report import write_release_packet

if __name__ == "__main__":
    require_no_arguments("gen_release_packet.py")
    print(write_release_packet())

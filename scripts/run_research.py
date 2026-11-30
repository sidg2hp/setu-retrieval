import sys

from setu.benchmark import run_research

run_research(sys.argv[1] if len(sys.argv) > 1 else "dev")

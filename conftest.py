import sys
from pathlib import Path

# source_path = Path(__file__).parent.parent
# sys.path.append(str(source_path))

current_dir = Path(__file__).parent
sys.path.append(str(current_dir))

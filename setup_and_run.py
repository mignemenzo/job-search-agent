"""
One-command launcher for your PC.
Run:  python setup_and_run.py
Then open:  http://localhost:5000
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent


def run(cmd, **kwargs):
    print(f"\n>>> {' '.join(cmd)}")
    subprocess.run(cmd, check=True, **kwargs)


def main():
    # 1. Install dependencies
    run([sys.executable, "-m", "pip", "install", "-r", str(ROOT / "requirements.txt")])

    # 2. Initialise the database
    run([sys.executable, str(ROOT / "init_db.py")], cwd=ROOT)

    # 3. Load sample jobs
    run([sys.executable, str(ROOT / "insert_jobs.py")], cwd=ROOT)

    # 4. Extract skills
    run([sys.executable, str(ROOT / "skill_extractor.py")], cwd=ROOT)

    # 5. Start Flask
    print("\n>>> Starting Flask app at http://localhost:5000  (Ctrl+C to stop)\n")
    run([sys.executable, str(ROOT / "app.py")], cwd=ROOT)


if __name__ == "__main__":
    main()

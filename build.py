"""Build the deck with one command, straight after cloning the repo.

    python build.py

Needs nothing but Python 3.10 or newer. The first run creates a virtual environment in .venv/ and installs
requirements.txt into it. Later runs reuse it, and reinstall only when requirements.txt has changed.

Then it runs, in order:
  make_font.py --if-needed   remakes the bundled font if it lacks a character or has an unwanted one
  verify_cards.py            checks the words, recordings and font, and stops the build if anything is wrong
  build_deck.py              writes Torjes-Hiragana-from-Zero.apkg
"""
import hashlib, os, subprocess, sys, venv
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
VENV = os.path.join(HERE, ".venv")
REQUIREMENTS = os.path.join(HERE, "requirements.txt")
STAMP = os.path.join(VENV, "installed-requirements.sha256")   # the requirements.txt last installed


def venv_python():
    if os.name == "nt":
        return os.path.join(VENV, "Scripts", "python.exe")
    return os.path.join(VENV, "bin", "python")


def setup():
    """Create .venv if needed and install requirements.txt into it if it changed since the last install."""
    # No stamp means the last setup never finished, or the venv predates build.py. Either way, start
    # from an empty venv: a half-made one can lack pip, and one left over from an older Python can
    # lack the libraries while still having a python to run.
    if not (os.path.exists(venv_python()) and os.path.exists(STAMP)):
        print("creating .venv", flush=True)
        try:
            venv.create(VENV, with_pip=True, clear=True)
        except subprocess.CalledProcessError:
            sys.exit("error: couldn't create .venv. On Debian or Ubuntu, install the python3-venv package first.")
    want = hashlib.sha256(Path(REQUIREMENTS).read_bytes()).hexdigest()
    have = Path(STAMP).read_text().strip() if os.path.exists(STAMP) else ""
    if want != have:
        print("installing requirements.txt", flush=True)
        run("-m", "pip", "install", "--quiet", "--disable-pip-version-check", "-r", REQUIREMENTS)
        Path(STAMP).write_text(want + "\n")


def run(*args):
    """Run the venv's Python with these arguments. Stops the build if it fails."""
    # UTF-8 output, so the Japanese in error messages prints even where Windows would pick another encoding.
    # PYTHONIOENCODING is set too, because a value already set there would win over PYTHONUTF8.
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    result = subprocess.run([venv_python(), *args], cwd=HERE, env=env)
    if result.returncode != 0:
        sys.exit(result.returncode)


def main():
    if sys.version_info < (3, 10):
        sys.exit(f"error: Python 3.10 or newer is needed. This is {sys.version.split()[0]}.")
    setup()
    run("make_font.py", "--if-needed")
    run("verify_cards.py")
    run("build_deck.py")


if __name__ == "__main__":
    main()

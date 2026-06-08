"""
verify_setup.py
Run this once after installing pygame and pyamaze.
It checks that everything is in order and that the project is
ready to run.

How to run from VS Code:
    1. Open this file.
    2. Press the green 'Run' arrow (top-right of the editor).

How to run from PowerShell:
    cd C:\\Users\\User\\Desktop\\ai\\SQU-COMP3600-Project
    python verify_setup.py
"""

import sys


GREEN_OK   = "[ OK ]"
RED_FAIL   = "[FAIL]"
YELLOW_TIP = "[TIP ]"


def check_module(name, install_hint):
    """Try to import a module. Print a friendly status line."""
    try:
        mod = __import__(name)
        version = getattr(mod, "__version__", "")
        version = f" (version {version})" if version else ""
        print(f"  {GREEN_OK} {name}{version}")
        return True
    except ImportError:
        print(f"  {RED_FAIL} {name} is NOT installed.")
        print(f"         {YELLOW_TIP} {install_hint}")
        return False


def main():
    bar = "=" * 60
    print(bar)
    print(" COMP3600 Project - Environment Verification")
    print(bar)
    print(f"  Python interpreter: {sys.executable}")
    print(f"  Python version    : {sys.version.split()[0]}")
    print()
    print("  Checking required packages:")

    ok_pygame  = check_module(
        "pygame",
        "Run:  python -m pip install pygame")
    ok_pyamaze = check_module(
        "pyamaze",
        "Run:  python -m pip install pyamaze")

    print()
    if ok_pygame and ok_pyamaze:
        print(bar)
        print(" SUCCESS - your environment is ready.")
        print(bar)
        print(" You can now run any of the three programs:")
        print("   * Part1_Game/game.py")
        print("   * Part2_Task1_Drone/drone_search.py")
        print("   * Part2_Task2_NQueens/nqueens_gui.py")
        print()
        sys.exit(0)
    else:
        print(bar)
        print(" PROBLEM - some packages are missing.")
        print(bar)
        print(" Please run one of these in PowerShell:")
        print()
        print("   Quick fix:")
        print("     python -m pip install pygame pyamaze")
        print()
        print("   Anaconda fix (if you use Conda):")
        print("     conda activate comp3600")
        print("     python -m pip install pygame pyamaze")
        print()
        sys.exit(1)


if __name__ == "__main__":
    main()

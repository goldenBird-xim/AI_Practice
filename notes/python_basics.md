# Python virtual environments

A virtual environment keeps a Python project's installed packages separate from other projects. Run `python -m venv .venv` to create one. On Windows, `.venv\Scripts\python.exe` is the environment's Python executable. Packages installed with this executable's pip go into `.venv\Lib\site-packages`. Your application files can stay outside `.venv` and still be run by this Python executable.

The `requirements.txt` file lists packages needed to recreate the environment on another computer. The `.venv` directory should not be committed to Git.

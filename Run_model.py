import subprocess
import sys
import os
import shutil
import stat
import argparse


def CreateVenv(venv_dir=".venv"):
    """
    Creates a virtual environment and provides instructions to activate it.

    Args:
        venv_dir (str): Directory where the virtual environment will be created.
    """
    # Step 1: Create the virtual environment
    try:
        subprocess.check_call([sys.executable, "-m", "venv", venv_dir])
        print(f"Virtual environment created successfully in '{venv_dir}'!")
    except subprocess.CalledProcessError as e:
        print(f"Error creating virtual environment: {e}")
        sys.exit(1)

    # Step 2: Set execute permissions for the activate script
    activate_script = (
        os.path.join(venv_dir, "bin", "activate")
        if os.name != "nt"
        else os.path.join(venv_dir, "Scripts", "activate.bat")
    )
    if os.path.exists(activate_script):
        os.chmod(activate_script, os.stat(activate_script).st_mode | stat.S_IXUSR)
        print(f"Granted execute permissions to '{activate_script}'")

    # Step 3: Provide activation instructions
    if os.name == "nt":  # Windows
        activation_command = f"{venv_dir}\\Scripts\\activate"
    else:  # macOS/Linux
        activation_command = f"source {venv_dir}/bin/activate"

    print(
        f"\nTo activate the virtual environment, run the following command in your terminal:\n"
    )
    print(f"    {activation_command}\n")
    # Prompt the user to confirm activation
    print(
        "After activating the virtual environment, rerun this script with the 'python3 Run_model.py --proceed' to continue"
    )
    sys.exit(0)  # Exit after providing instructions

def InstallRequiredPackages():
    requirements_file = "requirements.txt"

    # Check if the requirements file exists
    if not os.path.exists(requirements_file):
        print(f"Error: {requirements_file} not found.")
        sys.exit(1)

    # Run pip install -r requirements.txt
    try:
        subprocess.check_call(["python3", "-m", "ensurepip", "--upgrade"])
        subprocess.check_call(["pip", "install", "-r", requirements_file])
        print("All requirements installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Error occurred during installation: {e}")
        sys.exit(1)

def RunLorenz(venv_dir=".venv"):
    """
    Calls the lorenz attractor simulation and outputs the video

    Args:
        venv_dir (str): Directory where the virtual environment is located.
    """
    # run manim render -q u lorenz-attractor.py
    if os.path.exists(venv_dir) and os.path.isdir(venv_dir):
        try:
            subprocess.check_call(['manim', 'render','-q','k','lorenz-attractor.py'])
            print("Producing the model")
        except Exception as e:
            print(f'Error in making the manim movie: {e}')
    else:
        print('Double check that you have manim and all the dependencies installed correctly')
    

def DeleteTempVenv(venv_dir=".venv"):
    """
    Deletes the specified virtual environment directory and all the media files that are left over after running models

    Args:
        venv_dir (str): Directory where the virtual environment is located.
    """
    # Check if the directory exists
    if os.path.exists(venv_dir) and os.path.isdir(venv_dir):
        try:
            shutil.rmtree(venv_dir)  # Remove the directory and its contents
            shutil.rmtree("media")  # Remove the directory and its contents
            shutil.rmtree("__pycache__")  # Remove the directory and its contents
            print(f"Virtual environment '{venv_dir}' and media files were deleted successfully!")
        except Exception as e:
            print(f"Error deleting virtual environment: {e}")
    else:
        print(f"Virtual environment '{venv_dir}' does not exist or is not a directory.")


def main():
    parser = argparse.ArgumentParser(
        description="Run tasks with a virtual environment."
    )
    parser.add_argument(
        "--lorenz",
        action='store_true',
        help='Generate an example of the lorenz attractor'
    )
    parser.add_argument(
        "--create-venv",
        action="store_true",
        help="Create the virtual environment and exit.",
    )
    parser.add_argument(
        "--proceed",
        action="store_true",
        help="Continue with package installation and other tasks.",
    )
    parser.add_argument(
        '--delete-temp-files',
        action="store_true",
        help="Deletes the temp files"
    )
    args = parser.parse_args()

    if args.create_venv:
        CreateVenv()  # Create the virtual environment and exit
    elif args.lorenz:
        RunLorenz() 
    elif args.proceed:
        InstallRequiredPackages()  # Install required packages
    elif args.delete_temp_files:
        DeleteTempVenv()  # Delete the virtual environment
    else:
        print(
            "Usage: python GradingPurposes.py --create-venv OR python GradingPurposes.py --proceed OR python GradingPurposes.py --gpu-optimization"
        )
        sys.exit(1)


if __name__ == "__main__":
    main()

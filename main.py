import setup_venv.py
setup_venv()

from time import sleep
from tqdm import tqdm

def my_subroutine(items):
    for item in tqdm(items, desc="Processing", unit="item"):
        # your work here
        sleep(0.1)

def main():
    data = range(100)
    my_subroutine(data)
    

if __name__ == "__main__":
    main()

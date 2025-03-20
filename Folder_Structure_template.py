# Main logic to create the Folder Structure , 
import os
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO,format='[%(ascitime)s]: %(message)s:') #it will save time and and show message whenever saved or changes made

list_of_files = [
    "src/__init__.py",
    "src/helper.py",
    "src/prompt.py",
    ".env",
    "setup.py",
    "app.py",
    "store_index.py"
    "research/trainls.ipynb"

]

for filepath in list_of_files :
    #Path -- provides the window path or any other os path
    #example : filepath = "trail/t.py" , Path(filepath) - output --- WindowsPath('test/t.py')
    filepath = Path(filepath) 
    filedir , filename = os.path.split(filepath)

    #      p = "trail/t.py"
    # >>> os.path.split(p)
    # ('trail', 't.py')

    filedir, filename = os.path.split(filepath)   

    if filedir !="":
        os.makedirs(filedir, exist_ok=True)
        logging.info(f"Creating directory; {filedir} for the files : {filename}")

    if (not os.path.exists(filepath)) or (os.path.getsize(filepath) == 0):
        with open(filepath, "w") as f:
            pass
            logging.info(f"Creating empty file: {filepath}")

    else:
        logging.info(f"{filename} Already Exists")

import tkinter as tk
from tkinter import filedialog
import audiologger

root = tk.Tk()
root.withdraw() # Hide the root window

def open_folder_dialog(): 
    folder = filedialog.askdirectory()
    if folder:
        print(f"Selected folder: {folder}")
    return folder

def open_file_dialog(): 
    file_path = filedialog.askopenfilename()
    if file_path:
        print(f"Selected file: {file_path}")
    return file_path

def main(): 
    logger = audiologger.setup_logging("Audio App")
    save_path = open_folder_dialog() 
    if save_path:
        logger.debug(f"Folder selected: {save_path}")
    else:
        logger.debug("No folder selected.")
    
    file = open_file_dialog()
    if file:
        logger.debug(f"File selected: {file}")
    else:
        logger.debug("No file selected.")
            
if __name__ == "__main__":
    main()
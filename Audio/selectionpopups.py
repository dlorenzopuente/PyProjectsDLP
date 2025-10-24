import tkinter as tk
from tkinter import filedialog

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
    save_path = open_folder_dialog() 
    if save_path:
        print(f"Folder selected: {save_path}")
    else:
        print("No folder selected.")
    
    file = open_file_dialog()
    if file:
        print(f"File selected: {file}")
    else:
        print("No file selected.")
        
root = tk.Tk()
root.withdraw()  # Hide the root window
            
if __name__ == "__main__":
    main()
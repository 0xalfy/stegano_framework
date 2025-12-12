import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import os
import struct
import zlib
# ---------------- Paths to Tools ----------------
IMGCONCEAL_PATH = r"D:\BFCAI\4th\Semester 7\Steganography\Project\Image\Tools\imgconceal.exe"
GIFSHUF_PATH = r"D:\BFCAI\4th\Semester 7\Steganography\Project\Image\Tools\GIFShuff-Tool\GIFSHUF.EXE"
# ---------------- Helper Functions ----------------
def browse_file(entry):
    filename = filedialog.askopenfilename()
    if filename:
        entry.delete(0, tk.END)
        entry.insert(0, filename)
def browse_folder(entry):
    foldername = filedialog.askdirectory()
    if foldername:
        entry.delete(0, tk.END)
        entry.insert(0, foldername)
# ---------------- imgconceal Functions ----------------
def imgconceal_hide(cover_entry, secret_entry, password_entry, output_entry):
    cover = cover_entry.get()
    secret = secret_entry.get()
    password = password_entry.get()
    output_dir = output_entry.get()
    if not all([cover, secret, password, output_dir]):
        messagebox.showerror("Error", "Please fill all fields.")
        return
    output_file = os.path.join(output_dir, "stego_" + os.path.basename(cover))
    try:
        subprocess.run([IMGCONCEAL_PATH, "--input", cover, "--hide", secret, "--password", password, "--output", output_file], check=True)
        messagebox.showinfo("Success", f"Hidden file created: {output_file}")
    except subprocess.CalledProcessError as e:
        messagebox.showerror("Error", f"imgconceal failed: {e}")
def imgconceal_extract(stego_entry, password_entry, output_entry):
    stego = stego_entry.get()
    password = password_entry.get()
    output_dir = output_entry.get()
    if not all([stego, password, output_dir]):
        messagebox.showerror("Error", "Please fill all fields.")
        return
    try:
        subprocess.run([IMGCONCEAL_PATH, "--extract", stego, "--password", password, "--output", output_dir], check=True)
        messagebox.showinfo("Success", f"Files extracted to: {output_dir}")
    except subprocess.CalledProcessError as e:
        messagebox.showerror("Error", f"imgconceal failed: {e}")
# ---------------- GIFSHUF Text Functions ----------------
def gifshuf_hide_text(carrier_entry, message_entry, password_entry, output_entry):
    carrier = carrier_entry.get()
    message = message_entry.get()
    password = password_entry.get()
    output_dir = output_entry.get()
    if not all([carrier, message, password, output_dir]):
        messagebox.showerror("Error", "Please fill all fields.")
        return
    output_file = os.path.join(output_dir, "stego_" + os.path.basename(carrier))
    try:
        subprocess.run([GIFSHUF_PATH, "-CS", "-m", message, "-p", password, carrier, output_file], check=True)
        messagebox.showinfo("Success", f"Text hidden in: {output_file}")
    except subprocess.CalledProcessError as e:
        messagebox.showerror("Error", f"GIFSHUF failed: {e}")
def gifshuf_extract_text(stego_entry, password_entry):
    stego = stego_entry.get()
    password = password_entry.get()
    if not all([stego, password]):
        messagebox.showerror("Error", "Please fill all fields.")
        return
    try:
        result = subprocess.run([GIFSHUF_PATH, "-C", "-p", password, stego], capture_output=True, text=True, check=True)
        messagebox.showinfo("Extracted Text", f"Hidden Message:\n{result.stdout.strip()}")
    except subprocess.CalledProcessError as e:
        messagebox.showerror("Error", f"GIFSHUF failed: {e}")
# ---------------- PNG Comment Functions ----------------
def hide_in_comment(image_path_entry, secret_text_entry, output_entry):
    image_path = image_path_entry.get()
    secret_text = secret_text_entry.get()
    output_dir = output_entry.get()
    if not all([image_path, secret_text, output_dir]):
        messagebox.showerror("Error", "Please fill all fields.")
        return
    try:
        with open(image_path, "rb") as f:
            data = f.read()
        signature = data[:8]
        rest = data[8:]
        keyword = b"Comment"
        text_bytes = secret_text.encode("utf-8")
        chunk_data = keyword + b'\x00' + text_bytes
        chunk_length = struct.pack(">I", len(chunk_data))
        chunk_type = b'tEXt'
        crc = struct.pack(">I", zlib.crc32(chunk_type + chunk_data) & 0xffffffff)
        text_chunk = chunk_length + chunk_type + chunk_data + crc
        new_data = signature + text_chunk + rest
        output_file = os.path.join(output_dir, "comment_" + os.path.basename(image_path))
        with open(output_file, "wb") as f:
            f.write(new_data)
        messagebox.showinfo("Success", f"Comment hidden in: {output_file}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to hide comment: {e}")
def extract_from_comment(image_path_entry):
    image_path = image_path_entry.get()
    if not image_path:
        messagebox.showerror("Error", "Please select an image.")
        return
    try:
        with open(image_path, "rb") as f:
            data = f.read()
        offset = 8
        found = False
        while offset < len(data):
            length = struct.unpack(">I", data[offset:offset+4])[0]
            chunk_type = data[offset+4:offset+8]
            chunk_data = data[offset+8:offset+8+length]
            if chunk_type == b'tEXt':
                keyword, text = chunk_data.split(b'\x00', 1)
                if keyword == b"Comment":
                    messagebox.showinfo("Comment Extracted", f"Hidden Comment: {text.decode('utf-8')}")
                    found = True
                    break
            offset += length + 12
        if not found:
            messagebox.showinfo("No Comment", "No hidden comment found in this image.")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to extract comment: {e}")
# ---------------- GUI Setup ----------------
root = tk.Tk()
root.title("Steganography GUI - Professional Edition")
root.geometry("1000x800")
root.configure(bg="#1c1c1c")
style = ttk.Style(root)
style.theme_use("clam")
style.configure("TLabel", background="#1c1c1c", foreground="white", font=("Arial", 11))
style.configure("TEntry", font=("Arial", 11))
style.configure("TButton", font=("Arial", 11, "bold"), foreground="white", background="#007acc")
style.map("TButton", background=[("active", "#005f99")])
tab_control = ttk.Notebook(root)
tab_control.pack(expand=1, fill="both")
# ---------------- Tabs ----------------
img_tab = ttk.Frame(tab_control)
gif_text_tab = ttk.Frame(tab_control)
comment_tab = ttk.Frame(tab_control)
back_tab = ttk.Frame(tab_control)
tab_control.add(img_tab, text="imgconceal")
tab_control.add(gif_text_tab, text="GIFSHUF Text")
tab_control.add(comment_tab, text="PNG Comment")
tab_control.add(back_tab, text="Back")
# ---------------- GUI for Tabs ----------------
# imgconceal Tab
def add_imgconceal_gui(tab):
    hide_frame = ttk.LabelFrame(tab, text="Hide File in Image")
    hide_frame.pack(fill="x", padx=15, pady=10)
    tk.Label(hide_frame, text="Cover Image:").grid(row=0, column=0)
    cover_entry = tk.Entry(hide_frame, width=60); cover_entry.grid(row=0, column=1)
    tk.Button(hide_frame, text="Browse", command=lambda: browse_file(cover_entry)).grid(row=0, column=2)
    tk.Label(hide_frame, text="Secret File:").grid(row=1, column=0)
    secret_entry = tk.Entry(hide_frame, width=60); secret_entry.grid(row=1, column=1)
    tk.Button(hide_frame, text="Browse", command=lambda: browse_file(secret_entry)).grid(row=1, column=2)
    tk.Label(hide_frame, text="Password:").grid(row=2, column=0)
    password_entry = tk.Entry(hide_frame, width=60, show="*"); password_entry.grid(row=2, column=1)
    tk.Label(hide_frame, text="Output Folder:").grid(row=3, column=0)
    output_entry = tk.Entry(hide_frame, width=60); output_entry.grid(row=3, column=1)
    tk.Button(hide_frame, text="Browse", command=lambda: browse_folder(output_entry)).grid(row=3, column=2)
    tk.Button(hide_frame, text="Hide", command=lambda: imgconceal_hide(cover_entry, secret_entry, password_entry, output_entry)).grid(row=4, column=1, pady=10)
    extract_frame = ttk.LabelFrame(tab, text="Extract Hidden File")
    extract_frame.pack(fill="x", padx=15, pady=10)
    tk.Label(extract_frame, text="Stego Image:").grid(row=0, column=0)
    stego_entry = tk.Entry(extract_frame, width=60); stego_entry.grid(row=0, column=1)
    tk.Button(extract_frame, text="Browse", command=lambda: browse_file(stego_entry)).grid(row=0, column=2)
    tk.Label(extract_frame, text="Password:").grid(row=1, column=0)
    password_entry2 = tk.Entry(extract_frame, width=60, show="*"); password_entry2.grid(row=1, column=1)
    tk.Label(extract_frame, text="Output Folder:").grid(row=2, column=0)
    output_entry2 = tk.Entry(extract_frame, width=60); output_entry2.grid(row=2, column=1)
    tk.Button(extract_frame, text="Browse", command=lambda: browse_folder(output_entry2)).grid(row=2, column=2)
    tk.Button(extract_frame, text="Extract", command=lambda: imgconceal_extract(stego_entry, password_entry2, output_entry2)).grid(row=3, column=1, pady=10)
# GIFSHUF Text Tab
def add_gif_text_gui(tab):
    hide_frame = ttk.LabelFrame(tab, text="Hide Text in GIF")
    hide_frame.pack(fill="x", padx=15, pady=10)
    tk.Label(hide_frame, text="GIF File:").grid(row=0, column=0)
    carrier_entry = tk.Entry(hide_frame, width=60); carrier_entry.grid(row=0, column=1)
    tk.Button(hide_frame, text="Browse", command=lambda: browse_file(carrier_entry)).grid(row=0, column=2)
    tk.Label(hide_frame, text="Message:").grid(row=1, column=0)
    message_entry = tk.Entry(hide_frame, width=60); message_entry.grid(row=1, column=1)
    tk.Label(hide_frame, text="Password:").grid(row=2, column=0)
    password_entry = tk.Entry(hide_frame, width=60, show="*"); password_entry.grid(row=2, column=1)
    tk.Label(hide_frame, text="Output Folder:").grid(row=3, column=0)
    output_entry = tk.Entry(hide_frame, width=60); output_entry.grid(row=3, column=1)
    tk.Button(hide_frame, text="Browse", command=lambda: browse_folder(output_entry)).grid(row=3, column=2)
    tk.Button(hide_frame, text="Hide Text", command=lambda: gifshuf_hide_text(carrier_entry, message_entry, password_entry, output_entry)).grid(row=4, column=1, pady=10)
    extract_frame = ttk.LabelFrame(tab, text="Extract Text from GIF")
    extract_frame.pack(fill="x", padx=15, pady=10)
    tk.Label(extract_frame, text="Stego GIF:").grid(row=0, column=0)
    stego_entry = tk.Entry(extract_frame, width=60); stego_entry.grid(row=0, column=1)
    tk.Button(extract_frame, text="Browse", command=lambda: browse_file(stego_entry)).grid(row=0, column=2)
    tk.Label(extract_frame, text="Password:").grid(row=1, column=0)
    password_entry2 = tk.Entry(extract_frame, width=60, show="*"); password_entry2.grid(row=1, column=1)
    tk.Button(extract_frame, text="Extract Text", command=lambda: gifshuf_extract_text(stego_entry, password_entry2)).grid(row=2, column=1, pady=10)
# PNG Comment Tab
def add_png_comment_gui(tab):
    hide_frame = ttk.LabelFrame(tab, text="Hide Text in PNG Comment")
    hide_frame.pack(fill="x", padx=15, pady=10)
    tk.Label(hide_frame, text="PNG File:").grid(row=0, column=0)
    image_entry = tk.Entry(hide_frame, width=60); image_entry.grid(row=0, column=1)
    tk.Button(hide_frame, text="Browse", command=lambda: browse_file(image_entry)).grid(row=0, column=2)
    tk.Label(hide_frame, text="Secret Text:").grid(row=1, column=0)
    secret_entry = tk.Entry(hide_frame, width=60); secret_entry.grid(row=1, column=1)
    tk.Label(hide_frame, text="Output Folder:").grid(row=2, column=0)
    output_entry = tk.Entry(hide_frame, width=60); output_entry.grid(row=2, column=1)
    tk.Button(hide_frame, text="Browse", command=lambda: browse_folder(output_entry)).grid(row=2, column=2)
    tk.Button(hide_frame, text="Hide Comment", command=lambda: hide_in_comment(image_entry, secret_entry, output_entry)).grid(row=3, column=1, pady=10)
    extract_frame = ttk.LabelFrame(tab, text="Extract Comment from PNG")
    extract_frame.pack(fill="x", padx=15, pady=10)
    tk.Label(extract_frame, text="PNG File:").grid(row=0, column=0)
    image_entry2 = tk.Entry(extract_frame, width=60); image_entry2.grid(row=0, column=1)
    tk.Button(extract_frame, text="Browse", command=lambda: browse_file(image_entry2)).grid(row=0, column=2)
    tk.Button(extract_frame, text="Extract Comment", command=lambda: extract_from_comment(image_entry2)).grid(row=1, column=1, pady=10)
# ---------------- Add GUI to Tabs ----------------
add_imgconceal_gui(img_tab)
add_gif_text_gui(gif_text_tab)
add_png_comment_gui(comment_tab)
# ---------------- Back Tab Handler ----------------
def on_tab_change(event):
    selected_tab = tab_control.select()
    tab_text = tab_control.tab(selected_tab, "text")
    if tab_text == "Back":
        root.destroy()
        subprocess.run(["python", r"D:\BFCAI\4th\Semester 7\Steganography\stegano_framework\stegano-framework.py"])
tab_control.bind("<<NotebookTabChanged>>", on_tab_change)
# ---------------- Launch GUI ----------------
root.mainloop()
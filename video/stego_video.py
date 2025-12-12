import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import subprocess
import cv2
import numpy as np
import ffmpeg

# ===== Constants =====
MARKER = b"<<SECRET_START>>"
MARKER_STR = "<<SECRET_START>>"

# ===== Helper Functions for Append Method =====
def hide_append(video_path, text_path, output_path):
    try:
        with open(video_path, "rb") as vid, open(text_path, "rb") as txt, open(output_path, "wb") as out:
            out.write(vid.read())
            out.write(MARKER)
            out.write(txt.read())
        messagebox.showinfo("Success", f"Hidden text inside: {output_path}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def extract_append(stego_video, output_text):
    try:
        with open(stego_video, "rb") as f:
            data = f.read()
        pos = data.find(MARKER)
        if pos == -1:
            messagebox.showwarning("Not Found", "No hidden text found!")
            return
        with open(output_text, "wb") as out:
            out.write(data[pos + len(MARKER):])
        messagebox.showinfo("Success", f"Secret extracted to: {output_text}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ===== Helper Functions for LSB Method =====
def text_to_bits(text):
    bits = ''.join([bin(ord(c))[2:].rjust(8,'0') for c in text])
    return bits

def bits_to_text(bits):
    chars = [chr(int(bits[i:i+8],2)) for i in range(0,len(bits),8)]
    return ''.join(chars)

def hide_lsb(video_path, text_path, output_path):
    cap = cv2.VideoCapture(video_path)
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    fps = cap.get(cv2.CAP_PROP_FPS)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out = cv2.VideoWriter(output_path, fourcc, fps, (w,h))
    
    with open(text_path,'r',encoding='utf-8') as f:
        data = MARKER_STR + f.read()
    
    bits = text_to_bits(data)
    bit_idx = 0
    max_bits = w*h*3*int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if len(bits) > max_bits:
        messagebox.showerror("Error", "Text too long for this video!")
        cap.release()
        out.release()
        return
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        flat = frame.flatten()
        for i in range(len(flat)):
            if bit_idx < len(bits):
                flat[i] = (flat[i] & ~1) | int(bits[bit_idx])
                bit_idx += 1
        frame = flat.reshape(frame.shape)
        out.write(frame)
    
    cap.release()
    out.release()
    messagebox.showinfo("Success", f"LSB hiding completed: {output_path}")

def extract_lsb(video_path, output_path):
    cap = cv2.VideoCapture(video_path)
    bits = ""
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        flat = frame.flatten()
        for i in range(len(flat)):
            bits += str(flat[i]&1)
    text = bits_to_text(bits)
    idx = text.find(MARKER_STR)
    if idx == -1:
        messagebox.showwarning("Not Found", "No hidden text found!")
        cap.release()
        return
    hidden = text[idx+len(MARKER_STR):]
    with open(output_path,'w',encoding='utf-8') as f:
        f.write(hidden)
    cap.release()
    messagebox.showinfo("Success", f"LSB extraction completed: {output_path}")

# ===== Helper Functions for Metadata Method =====
def hide_metadata(video_path, text_path, output_path):
    try:
        with open(text_path,'r',encoding='utf-8') as f:
            secret = f.read()
        metadata_text = MARKER_STR + secret
        (
            ffmpeg
            .input(video_path)
            .output(output_path, **{'metadata': f'comment={metadata_text}'})
            .overwrite_output()
            .run(quiet=True)
        )
        messagebox.showinfo("Success", f"Metadata hiding completed: {output_path}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def extract_metadata(video_path, output_path):
    try:
        probe = ffmpeg.probe(video_path)
        comment = ""
        if 'format' in probe and 'tags' in probe['format'] and 'comment' in probe['format']['tags']:
            comment = probe['format']['tags']['comment']
        if MARKER_STR in comment:
            secret = comment.split(MARKER_STR)[1]
            with open(output_path,'w',encoding='utf-8') as f:
                f.write(secret)
            messagebox.showinfo("Success", f"Metadata extraction completed: {output_path}")
        else:
            messagebox.showwarning("Not Found", "No hidden text found in metadata!")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ===== GUI =====
class StegoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Video Steganography GUI")
        self.root.geometry("700x400")

        # Tabs
        tabControl = ttk.Notebook(root)
        self.tab_append = ttk.Frame(tabControl)
        self.tab_lsb = ttk.Frame(tabControl)
        self.tab_meta = ttk.Frame(tabControl)
        tabControl.add(self.tab_append, text='Append Method')
        tabControl.add(self.tab_lsb, text='LSB Method')
        tabControl.add(self.tab_meta, text='Metadata Method')
        tabControl.pack(expand=1, fill="both")

        # Back Button داخل كل Tab
        for tab in [self.tab_append, self.tab_lsb, self.tab_meta]:
            back_btn = tk.Button(tab, text="⬅ Back", bg="#333", fg="white",
                                 font=("Arial", 12), width=10,
                                 command=lambda r=root: subprocess.Popen(
                                     ["python3", "D:/BFCAI/4th/Semester 7/Steganography/stegano_framework/stegano-framework.py"]
                                 ) and root.destroy())
            back_btn.pack(pady=5)

        # Initialize Tabs
        self.init_tab(self.tab_append, hide_append, extract_append)
        self.init_tab(self.tab_lsb, hide_lsb, extract_lsb)
        self.init_tab(self.tab_meta, hide_metadata, extract_metadata)

    def init_tab(self, tab, hide_func, extract_func):
        tk.Label(tab, text="Video File:").pack(pady=5)
        video_entry = tk.Entry(tab, width=60)
        video_entry.pack()
        tk.Button(tab, text="Browse Video", command=lambda: self.browse_file(video_entry, [("MP4 Video","*.mp4")])).pack(pady=5)

        tk.Label(tab, text="Secret TXT File (for Hide/Extract):").pack(pady=5)
        secret_entry = tk.Entry(tab, width=60)
        secret_entry.pack()
        tk.Button(tab, text="Browse Secret", command=lambda: self.browse_file(secret_entry, [("Text File","*.txt")])).pack(pady=5)

        tk.Button(tab, text="Hide Text in Video", width=25, command=lambda: self.hide_action(video_entry, secret_entry, hide_func)).pack(pady=10)
        tk.Button(tab, text="Extract Text from Video", width=25, command=lambda: self.extract_action(video_entry, secret_entry, extract_func)).pack(pady=5)

    def browse_file(self, entry, filetypes):
        path = filedialog.askopenfilename(filetypes=filetypes)
        if path:
            entry.delete(0, tk.END)
            entry.insert(0, path)

    def hide_action(self, video_entry, secret_entry, hide_func):
        video = video_entry.get()
        secret = secret_entry.get()
        if not video or not secret:
            messagebox.showwarning("Input Error", "Please select video and secret TXT file!")
            return
        output_path = filedialog.asksaveasfilename(defaultextension=".mp4", filetypes=[("MP4 Video","*.mp4")], initialfile="stego_output.mp4")
        if not output_path:
            return
        hide_func(video, secret, output_path)

    def extract_action(self, video_entry, secret_entry, extract_func):
        video = video_entry.get()
        if not video:
            messagebox.showwarning("Input Error", "Please select the video file!")
            return
        output_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text File","*.txt")], initialfile="recovered_secret.txt")
        if not output_path:
            return
        extract_func(video, output_path)

# ===== Run GUI =====
if __name__ == "__main__":
    root = tk.Tk()
    app = StegoGUI(root)
    root.mainloop()

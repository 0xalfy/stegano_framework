import tkinter as tk
from tkinter import filedialog, messagebox
import os

MARKER = b"<<SECRET_START>>"

# ===== Stego Functions =====
def hide_text(video_path, text_path, output_path):
    try:
        with open(video_path, "rb") as vid, open(text_path, "rb") as txt, open(output_path, "wb") as out:
            out.write(vid.read())
            out.write(MARKER)
            out.write(txt.read())
        messagebox.showinfo("Success", f"Hidden text inside: {output_path}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def extract_text(stego_video, output_text):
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

# ===== GUI =====
class StegoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("MP4 Steganography GUI")
        self.root.geometry("600x260")
        
        # Video file
        tk.Label(root, text="Video File:").pack(pady=5)
        self.video_entry = tk.Entry(root, width=60)
        self.video_entry.pack()
        tk.Button(root, text="Browse Video", command=self.browse_video).pack(pady=5)
        
        # Secret file
        tk.Label(root, text="Secret TXT File (for Hide or Extract):").pack(pady=5)
        self.secret_entry = tk.Entry(root, width=60)
        self.secret_entry.pack()
        tk.Button(root, text="Browse Secret", command=self.browse_secret).pack(pady=5)
        
        # Buttons
        tk.Button(root, text="Hide Text in Video", width=25, command=self.hide).pack(pady=10)
        tk.Button(root, text="Extract Text from Video", width=25, command=self.extract).pack(pady=5)
    
    def browse_video(self):
        path = filedialog.askopenfilename(filetypes=[("MP4 Video", "*.mp4")])
        if path:
            self.video_entry.delete(0, tk.END)
            self.video_entry.insert(0, path)
    
    def browse_secret(self):
        path = filedialog.askopenfilename(filetypes=[("Text File", "*.txt")])
        if path:
            self.secret_entry.delete(0, tk.END)
            self.secret_entry.insert(0, path)
    
    def hide(self):
        video = self.video_entry.get()
        secret = self.secret_entry.get()
        if not video or not secret:
            messagebox.showwarning("Input Error", "Please select video and secret TXT file!")
            return
        # Output filename automatic .mp4
        output_path = filedialog.asksaveasfilename(defaultextension=".mp4",
                                                   filetypes=[("MP4 Video", "*.mp4")],
                                                   initialfile="stego_output.mp4")
        if not output_path:
            return
        hide_text(video, secret, output_path)
    
    def extract(self):
        video = self.video_entry.get()
        if not video:
            messagebox.showwarning("Input Error", "Please select the video file!")
            return
        # Output filename automatic .txt
        output_path = filedialog.asksaveasfilename(defaultextension=".txt",
                                                   filetypes=[("Text File", "*.txt")],
                                                   initialfile="recovered_secret.txt")
        if not output_path:
            return
        extract_text(video, output_path)

# ===== Run GUI =====
if __name__ == "__main__":
    root = tk.Tk()
    gui = StegoGUI(root)
    root.mainloop()

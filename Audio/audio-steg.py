import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import os
import webbrowser
import sys

# ========================= UPDATE THESE PATHS ONLY =========================
TOOL_FOLDER_MP3STEGO = r"D:\BFCAI\4th\Semester 7\Steganography\Project\Audio\MP3Stego_1_1_19\MP3Stego"
TOOL_STEGHIDE = r"D:\BFCAI\4th\Semester 7\Steganography\Project\Audio\steghide\steghide.exe"
MAIN_PAGE_PATH = r"D:\BFCAI\4th\Semester 7\Steganography\stegano_framework\stegano-framework.py"
# ===========================================================================

os.chdir(TOOL_FOLDER_MP3STEGO)  # Default for MP3Stego Encode/Decode.exe

class MP3StegoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Audio Steganography Toolbox")
        self.root.geometry("840x780")
        self.root.resizable(False, False)

        # Style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Title.TLabel", font=("Arial", 18, "bold"), foreground="#1e40af")
        style.configure("Section.TLabelframe", font=("Arial", 12, "bold"), padding=15)
        style.configure("Section.TLabelframe.Label", foreground="#1e3a8a")
        style.configure("Accent.TButton", font=("Arial", 11, "bold"), padding=10, foreground="white", background="#1e40af")

        # Notebook with 3 tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=25, pady=20)

        self.setup_parity_tab()
        self.setup_lsb_tab()      # ← NEW LSB TAB
        self.setup_back_tab()

    # ========================= PARITY TECHNIQUE TAB =========================
    def setup_parity_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  Parity Technique  ")

        ttk.Label(tab, text="MP3Stego – Parity Bit Steganography", style="Title.TLabel").pack(pady=(25, 35))

        # --------------------- HIDE SECTION ---------------------
        hide_frame = ttk.LabelFrame(tab, text=" Hide Secret Message ", style="Section.TLabelframe")
        hide_frame.pack(fill="x", padx=40, pady=(0, 25))

        self.msg_var = tk.StringVar()
        self.wav_var = tk.StringVar()
        self.pwd_hide_var = tk.StringVar()
        self.out_var = tk.StringVar()

        self.add_entry_row(hide_frame, "Message File (.txt):", self.msg_var, self.browse_msg)
        self.add_entry_row(hide_frame, "Carrier WAV File:", self.wav_var, self.browse_wav)
        self.add_entry_row(hide_frame, "Password:", self.pwd_hide_var)
        self.add_entry_row(hide_frame, "Output MP3 File:", self.out_var, self.browse_out, save=True)

        ttk.Button(hide_frame, text="HIDE DATA NOW", command=self.run_encode,
                   style="Accent.TButton").pack(pady=20)

        # --------------------- EXTRACT SECTION ---------------------
        extract_frame = ttk.LabelFrame(tab, text=" Extract Hidden Message ", style="Section.TLabelframe")
        extract_frame.pack(fill="x", padx=40, pady=(0, 30))

        self.mp3_var = tk.StringVar()
        self.pwd_extract_var = tk.StringVar()

        self.add_entry_row(extract_frame, "Stego MP3 File:", self.mp3_var, self.browse_mp3)
        self.add_entry_row(extract_frame, "Password:", self.pwd_extract_var)

        ttk.Button(extract_frame, text="EXTRACT NOW", command=self.run_decode,
                   style="Accent.TButton").pack(pady=20)

    # ========================= LSB TECHNIQUE TAB (steghide) =========================
    def setup_lsb_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  LSB Technique  ")

        ttk.Label(tab, text="Steghide – LSB Steganography in WAV", style="Title.TLabel").pack(pady=(25, 35))

        # --------------------- EMBED SECTION ---------------------
        embed_frame = ttk.LabelFrame(tab, text=" Embed Secret File ", style="Section.TLabelframe")
        embed_frame.pack(fill="x", padx=40, pady=(0, 25))

        self.lsb_cover_var = tk.StringVar()
        self.lsb_secret_var = tk.StringVar()
        self.lsb_pwd_embed_var = tk.StringVar()
        self.lsb_output_var = tk.StringVar()

        self.add_entry_row(embed_frame, "Cover WAV File:", self.lsb_cover_var, self.browse_lsb_cover)
        self.add_entry_row(embed_frame, "Secret File (any):", self.lsb_secret_var, self.browse_lsb_secret)
        self.add_entry_row(embed_frame, "Password:", self.lsb_pwd_embed_var)
        self.add_entry_row(embed_frame, "Output Stego WAV:", self.lsb_output_var, self.browse_lsb_output, save=True)

        ttk.Button(embed_frame, text="EMBED NOW (LSB)", command=self.run_steghide_embed,
                   style="Accent.TButton").pack(pady=20)

        # --------------------- EXTRACT SECTION ---------------------
        extract_frame = ttk.LabelFrame(tab, text=" Extract Hidden File ", style="Section.TLabelframe")
        extract_frame.pack(fill="x", padx=40, pady=(0, 30))

        self.lsb_stego_var = tk.StringVar()
        self.lsb_pwd_extract_var = tk.StringVar()
        self.lsb_extract_dir_var = tk.StringVar()

        self.add_entry_row(extract_frame, "Stego WAV File:", self.lsb_stego_var, self.browse_lsb_stego)
        self.add_entry_row(extract_frame, "Password:", self.lsb_pwd_extract_var)
        self.add_entry_row(extract_frame, "Extract To Folder:", self.lsb_extract_dir_var, self.browse_extract_dir, save=False)

        ttk.Button(extract_frame, text="EXTRACT NOW (LSB)", command=self.run_steghide_extract,
                   style="Accent.TButton").pack(pady=2)

    # ========================= Browse Functions for LSB =========================
    def browse_lsb_cover(self, _=False):
        f = filedialog.askopenfilename(title="Select Cover WAV File", filetypes=[("WAV files", "*.wav")])
        if f: self.lsb_cover_var.set(f)

    def browse_lsb_secret(self, _=False):
        f = filedialog.askopenfilename(title="Select Secret File to Hide", filetypes=[("All files", "*.*")])
        if f: self.lsb_secret_var.set(f)

    def browse_lsb_output(self, save=True):
        f = filedialog.asksaveasfilename(title="Save Stego WAV As", defaultextension=".wav", filetypes=[("WAV files", "*.wav")])
        if f: self.lsb_output_var.set(f)

    def browse_lsb_stego(self, _=False):
        f = filedialog.askopenfilename(title="Select Stego WAV File", filetypes=[("WAV files", "*.wav")])
        if f: self.lsb_stego_var.set(f)

    def browse_extract_dir(self, _=False):
        d = filedialog.askdirectory(title="Select Folder to Extract To")
        if d: self.lsb_extract_dir_var.set(d)

    # ========================= Steghide EMBED =========================
    def run_steghide_embed(self):
        cover = self.lsb_cover_var.get().strip()
        secret = self.lsb_secret_var.get().strip()
        pwd = self.lsb_pwd_embed_var.get().strip()
        output = self.lsb_output_var.get().strip()

        if not all([cover, secret, pwd, output]):
            messagebox.showerror("Missing Fields", "Please fill all fields in the Embed section!")
            return

        command = [TOOL_STEGHIDE, "embed",
                   "-cf", cover,
                   "-ef", secret,
                   "-p", pwd,
                   "-sf", output,
                   "-f"]  # -f forces overwrite if exists

        try:
            result = subprocess.run(command, capture_output=True, text=True, timeout=300)
            if result.returncode == 0:
                messagebox.showinfo("Success", f"Data embedded successfully using LSB!\n\nOutput: {output}")
            else:
                messagebox.showerror("Embed Failed", f"Error:\n{result.stderr}")
        except subprocess.TimeoutExpired:
            messagebox.showerror("Timeout", "Embedding took too long.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ========================= Steghide EXTRACT =========================
    def run_steghide_extract(self):
        stego = self.lsb_stego_var.get().strip()
        pwd = self.lsb_pwd_extract_var.get().strip()
        extract_dir = self.lsb_extract_dir_var.get().strip()

        if not stego or not pwd:
            messagebox.showerror("Missing Info", "Select stego file and enter password!")
            return

        if not extract_dir:
            extract_dir = os.path.dirname(stego) or "."

        old_cwd = os.getcwd()
        os.chdir(extract_dir)  # steghide extracts to current dir

        command = [TOOL_STEGHIDE, "extract",
                   "-sf", stego,
                   "-p", pwd,
                   "-xf", "extracted_file"]  # optional: rename output

        try:
            result = subprocess.run(command, capture_output=True, text=True, timeout=300)
            os.chdir(old_cwd)  # return to original dir

            if result.returncode == 0:
                messagebox.showinfo("Success", f"Secret file extracted successfully!\n\nLocation: {extract_dir}")
                os.startfile(extract_dir)  # open folder
            else:
                messagebox.showerror("Extraction Failed", f"Wrong password or corrupted file.\n\n{result.stderr}")
        except Exception as e:
            os.chdir(old_cwd)
            messagebox.showerror("Error", str(e))

    # ========================= ORIGINAL PARITY FUNCTIONS (unchanged) =========================
    def add_entry_row(self, parent, label_text, variable, browse_cmd=None, save=False):
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=9, padx=10)
        ttk.Label(row, text=label_text, width=23, anchor="w", font=("Arial", 10, "bold")).pack(side="left")
        entry = ttk.Entry(row, textvariable=variable, font=("Consolas", 11), width=48)
        entry.pack(side="left", padx=(10, 0), fill="x", expand=True)
        if browse_cmd:
            btn_text = "Save As" if save else "Browse"
            ttk.Button(row, text=btn_text,
                       command=lambda: browse_cmd(save) if save else browse_cmd(), width=12).pack(side="right")

    def browse_msg(self, _=False):
        f = filedialog.askopenfilename(title="Select Message File", filetypes=[("Text files", "*.txt")])
        if f: self.msg_var.set(f)

    def browse_wav(self, _=False):
        f = filedialog.askopenfilename(title="Select Carrier WAV", filetypes=[("WAV files", "*.wav")])
        if f: self.wav_var.set(f)

    def browse_out(self, save=True):
        f = filedialog.asksaveasfilename(title="Save Output MP3 As", defaultextension=".mp3", filetypes=[("MP3 files", "*.mp3")])
        if f: self.out_var.set(f)

    def browse_mp3(self, _=False):
        f = filedialog.askopenfilename(title="Select Stego MP3", filetypes=[("MP3 files", "*.mp3")])
        if f: self.mp3_var.set(f)

    def run_encode(self):
        msg = self.msg_var.get().strip()
        wav = self.wav_var.get().strip()
        pwd = self.pwd_hide_var.get().strip()
        out = self.out_var.get().strip()
        if not all([msg, wav, pwd, out]):
            messagebox.showerror("Missing Fields", "Please fill all fields in the Hide section!")
            return
        command = f'.\\Encode.exe -E "{msg}" -P "{pwd}" "{wav}" "{out}"'
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True,
                                    cwd=TOOL_FOLDER_MP3STEGO, timeout=120)
            if result.returncode == 0:
                messagebox.showinfo("Success", f"Message hidden successfully!\n\nOutput: {out}")
            else:
                messagebox.showerror("Encoding Failed", f"Error:\n{result.stderr}")
        except subprocess.TimeoutExpired:
            messagebox.showerror("Timeout", "Encoding took too long – try smaller files.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def run_decode(self):
        mp3 = self.mp3_var.get().strip()
        pwd = self.pwd_extract_var.get().strip()
        if not mp3 or not pwd:
            messagebox.showerror("Missing Info", "Select MP3 file and enter password!")
            return
        command = f'.\\Decode.exe -X -P "{pwd}" "{mp3}"'
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True,
                                    cwd=TOOL_FOLDER_MP3STEGO, timeout=120)
            if result.returncode != 0 or "wrong password" in result.stderr.lower():
                messagebox.showerror("Failed", "Wrong password or no hidden data!")
                return
            possible = [
                os.path.splitext(mp3)[0] + "_message.txt",
                os.path.splitext(mp3)[0] + ".txt"
            ]
            found = next((f for f in possible if os.path.exists(f)), None)
            if found:
                messagebox.showinfo("Success", f"Message extracted!\n\nSaved as:\n{found}")
                os.startfile(found)
            else:
                messagebox.showinfo("Empty", "Extraction finished – message was empty or not found.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ========================= BACK TAB =========================
    def setup_back_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  Back  ")
        ttk.Label(tab, text="Thank You!", font=("Arial", 26, "bold"), foreground="#1e40af").pack(pady=100)
        ttk.Label(tab, text="Return to Project Main Page", font=("Arial", 14)).pack(pady=20)
        ttk.Button(tab, text="Go Back to Main Page", command=self.go_back,
                   style="Accent.TButton", width=30).pack(pady=30)

    def go_back(self):
     if os.path.exists(MAIN_PAGE_PATH):
        try:
            
            subprocess.Popen([sys.executable, MAIN_PAGE_PATH])
        except Exception as e:
            messagebox.showerror("Error", f"Could not open main page:\n{e}")
     else:
        messagebox.showwarning("Not Found", f"Main page not found:\n{MAIN_PAGE_PATH}")
    
     self.root.destroy()  

# ========================= RUN =========================
if __name__ == "__main__":
    root = tk.Tk()
    app = MP3StegoApp(root)
    root.mainloop()
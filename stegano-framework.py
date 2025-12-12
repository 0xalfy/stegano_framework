import tkinter as tk
from tkinter import font
import subprocess





class App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Setgano-Framework")
        self.geometry("700x450")
        self.configure(bg="#1E1E1E")   # Professional dark background
        self.resizable(False, False)

        self.build_ui()

    def build_ui(self):

        # ---------------- HEADER ----------------
        header = tk.Frame(self, bg="#2D2D2D", height=80)
        header.pack(fill="x")

        title_font = font.Font(size=26, weight="bold")
        title_label = tk.Label(
            header,
            text="Setgano-Framework",
            font=title_font,
            fg="white",
            bg="#2D2D2D"
        )
        title_label.pack(pady=15)   # Centered at top

        # ---------------- MAIN CONTENT ----------------
        main_frame = tk.Frame(self, bg="#1E1E1E")
        main_frame.pack(expand=True)

        button_style = {
            "bg": "#3A3A3A",
            "fg": "white",
            "activebackground": "#505050",
            "activeforeground": "white",
            "width": 20,
            "height": 2,
            "bd": 0,
            "font": ("Arial", 12)
        }

        # Four buttons renamed
        btn1 = tk.Button(main_frame, text="Image", **button_style,
                         command=self.open_image_page)
        btn2 = tk.Button(main_frame, text="Audio", **button_style,
                         command=self.open_audio_page)
        btn3 = tk.Button(main_frame, text="Video", **button_style,
                         command=self.open_video_page)
        btn4 = tk.Button(main_frame, text="Text", **button_style,
                         command=self.open_text_page)

        btn1.pack(pady=10)
        btn2.pack(pady=10)
        btn3.pack(pady=10)
        btn4.pack(pady=10)



    def open_image_page(self):
        subprocess.Popen(["python", r"D:\BFCAI\4th\Semester 7\Steganography\stegano_framework\Image\img-stegano2.py"])
        self.destroy()


    def open_audio_page(self):
        subprocess.Popen(["python", r"D:\BFCAI\4th\Semester 7\Steganography\stegano_framework\Audio\audio-steg.py"])
        self.destroy()

    def open_video_page(self):
        subprocess.Popen(["python", r"D:\BFCAI\4th\Semester 7\Steganography\stegano_framework\video\stego_video.py"])
        self.destroy()

    def open_text_page(self):
        subprocess.Popen(["python", r"D:\BFCAI\4th\Semester 7\Steganography\stegano_framework\TXT-Stegano\TXT-Stegano.py"])
        self.destroy()


if __name__ == "__main__":
    app = App()
    app.mainloop()

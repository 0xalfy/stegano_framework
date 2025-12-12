import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pikepdf
import os
import base64
from PIL import Image
import numpy as np


class SteganographyApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Steganography Tools")
        self.geometry("800x600")
        self._build_ui()

    def _build_ui(self):
        container = ttk.Frame(self)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        # Create notebook (tabs)
        notebook = ttk.Notebook(container)
        notebook.pack(fill="both", expand=True)

        # Create tabs for PDF, HTML, and LSB
        self.pdf_tab = ttk.Frame(notebook)
        self.html_tab = ttk.Frame(notebook)
        self.lsb_tab = ttk.Frame(notebook)

        notebook.add(self.pdf_tab, text="PDF Steganography")
        notebook.add(self.html_tab, text="HTML Steganography")
        notebook.add(self.lsb_tab, text="LSB Steganography")

        # Add PDF Steganography UI to the pdf_tab
        self._build_pdf_ui(self.pdf_tab)

        # Add HTML Steganography UI to the html_tab
        self._build_html_ui(self.html_tab)

        # Add LSB Steganography UI to the lsb_tab
        self._build_lsb_ui(self.lsb_tab)

    # --- PDF Steganography UI ---
    def _build_pdf_ui(self, parent):
        hide_frame = ttk.LabelFrame(parent, text="Hide Secret File", padding=(10, 10))
        hide_frame.pack(fill="x", padx=4, pady=(0, 8))

        ttk.Label(hide_frame, text="Select PDF file (cover):").grid(row=0, column=0, sticky="w")
        self.pdf_in_var = tk.StringVar()
        ttk.Entry(hide_frame, textvariable=self.pdf_in_var, width=50).grid(row=0, column=1, padx=6)
        ttk.Button(hide_frame, text="Browse", command=self._browse_pdf_in).grid(row=0, column=2)

        ttk.Label(hide_frame, text="Select Secret File:").grid(row=1, column=0, sticky="w", pady=(8, 0))
        self.secret_file_var = tk.StringVar()
        ttk.Entry(hide_frame, textvariable=self.secret_file_var, width=50).grid(row=1, column=1, padx=6, pady=(8, 0))
        ttk.Button(hide_frame, text="Browse", command=self._browse_secret_file).grid(row=1, column=2, pady=(8, 0))

        ttk.Label(hide_frame, text="Save Stego PDF As:").grid(row=2, column=0, sticky="w", pady=(8, 0))
        self.pdf_out_var = tk.StringVar()
        ttk.Entry(hide_frame, textvariable=self.pdf_out_var, width=50).grid(row=2, column=1, padx=6)
        ttk.Button(hide_frame, text="Save As", command=self._save_pdf_out).grid(row=2, column=2)

        ttk.Button(hide_frame, text="HIDE FILE", command=self._hide_pdf_data).grid(row=3, column=0, columnspan=3, pady=(10, 0))

        self.hide_log_pdf = ttk.Label(hide_frame, text="", foreground="green")
        self.hide_log_pdf.grid(row=4, column=0, columnspan=3, pady=(8, 0))

        # Extraction UI for PDF
        extract_frame = ttk.LabelFrame(parent, text="Extract Hidden File", padding=(10, 10))
        extract_frame.pack(fill="x", padx=4, pady=(8, 0))

        ttk.Label(extract_frame, text="Select PDF to Extract File:").grid(row=0, column=0, sticky="w")
        self.pdf_extract_var = tk.StringVar()
        ttk.Entry(extract_frame, textvariable=self.pdf_extract_var, width=50).grid(row=0, column=1, padx=6)
        ttk.Button(extract_frame, text="Browse", command=self._browse_pdf_extract).grid(row=0, column=2)

        ttk.Button(extract_frame, text="EXTRACT FILE", command=self._extract_pdf_data).grid(row=1, column=0, columnspan=3, pady=(10, 0))

        self.extract_log_pdf = ttk.Label(extract_frame, text="", foreground="green")
        self.extract_log_pdf.grid(row=2, column=0, columnspan=3, pady=(8, 0))

    def _browse_pdf_in(self):
        p = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if p:
            self.pdf_in_var.set(p)

    def _browse_secret_file(self):
        p = filedialog.askopenfilename(filetypes=[("All Files", "*.*")])
        if p:
            self.secret_file_var.set(p)

    def _save_pdf_out(self):
        p = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if p:
            self.pdf_out_var.set(p)

    def _browse_pdf_extract(self):
        p = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if p:
            self.pdf_extract_var.set(p)

    def _hide_pdf_data(self):
        in_pdf = self.pdf_in_var.get().strip()
        secret_file = self.secret_file_var.get().strip()
        out_pdf = self.pdf_out_var.get().strip()

        if not in_pdf or not secret_file or not out_pdf:
            messagebox.showerror("Error", "Please select input PDF, secret file, and output PDF.")
            return

        try:
            # open source PDF
            pdf = pikepdf.open(in_pdf)

            # read secret bytes
            with open(secret_file, "rb") as f:
                data = f.read()

            filename_only = os.path.basename(secret_file)

            # create a stream with the file bytes
            file_stream = pikepdf.Stream(pdf, data)

            # create a Filespec dictionary (indirect)
            filespec_dict = pdf.make_indirect({
                "/Type": "/Filespec",
                "/F": filename_only,
                "/EF": {"/F": file_stream}
            })

            # ensure /Names and /EmbeddedFiles exist
            if "/Names" not in pdf.Root:
                pdf.Root["/Names"] = pdf.make_indirect({})

            names_root = pdf.Root["/Names"]

            if "/EmbeddedFiles" not in names_root:
                names_root["/EmbeddedFiles"] = pdf.make_indirect({"/Names": []})

            emb_names = names_root["/EmbeddedFiles"]["/Names"]

            # append filename and filespec (PDF requires [ name1 obj1 name2 obj2 ... ])
            emb_names.append(filename_only)
            emb_names.append(filespec_dict)

            # save output
            pdf.save(out_pdf)
            pdf.close()

            self.hide_log_pdf.config(text=f"File hidden successfully → {out_pdf}", foreground="green")
            messagebox.showinfo("Success", "File hidden successfully!")

        except Exception as e:
            self.hide_log_pdf.config(text=f"Error: {e}", foreground="red")
            messagebox.showerror("Error", str(e))

    def _extract_pdf_data(self):
        pdf_path = self.pdf_extract_var.get().strip()
        if not pdf_path:
            messagebox.showerror("Error", "Select a PDF file first.")
            return

        try:
            pdf = pikepdf.open(pdf_path)

            if "/Names" not in pdf.Root or "/EmbeddedFiles" not in pdf.Root["/Names"]:
                messagebox.showinfo("Info", "No hidden file found in this PDF.")
                pdf.close()
                return

            names_array = pdf.Root["/Names"]["/EmbeddedFiles"]["/Names"]

            if not names_array:
                messagebox.showinfo("Info", "No hidden file found in this PDF.")
                pdf.close()
                return

            # Ask for save directory
            out_dir = filedialog.askdirectory()
            if not out_dir:
                pdf.close()
                return

            # names_array is [name, filespec, name, filespec, ...]
            for i in range(0, len(names_array), 2):
                name_obj = names_array[i]
                filespec = names_array[i+1]

                # filespec should have /EF /F stream
                if "/EF" in filespec and "/F" in filespec["/EF"]:
                    stream_obj = filespec["/EF"]["/F"]
                    # read bytes from stream
                    try:
                        content = stream_obj.read_bytes()
                    except Exception:
                        # fallback: try converting to bytes using .get_stream() if needed
                        content = bytes(stream_obj)

                    save_path = os.path.join(out_dir, name_obj if isinstance(name_obj, str) else str(name_obj))
                    with open(save_path, "wb") as out_f:
                        out_f.write(content)

            pdf.close()
            self.extract_log_pdf.config(text=f"Extracted to: {out_dir}", foreground="green")
            messagebox.showinfo("Success", "File extracted successfully!")

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # --- HTML Steganography UI ---
    def _build_html_ui(self, parent):
        hide_frame = ttk.LabelFrame(parent, text="Hide Secret File", padding=(10, 10))
        hide_frame.pack(fill="x", padx=4, pady=(0, 8))

        ttk.Label(hide_frame, text="Select HTML file (cover):").grid(row=0, column=0, sticky="w")
        self.html_in_var = tk.StringVar()
        ttk.Entry(hide_frame, textvariable=self.html_in_var, width=50).grid(row=0, column=1, padx=6)
        ttk.Button(hide_frame, text="Browse", command=self._browse_html_in).grid(row=0, column=2)

        ttk.Label(hide_frame, text="Select Secret File:").grid(row=1, column=0, sticky="w", pady=(8, 0))
        self.secret_file_html_var = tk.StringVar()
        ttk.Entry(hide_frame, textvariable=self.secret_file_html_var, width=50).grid(row=1, column=1, padx=6, pady=(8, 0))
        ttk.Button(hide_frame, text="Browse", command=self._browse_secret_html_file).grid(row=1, column=2, pady=(8, 0))

        ttk.Label(hide_frame, text="Save Stego HTML As:").grid(row=2, column=0, sticky="w", pady=(8, 0))
        self.html_out_var = tk.StringVar()
        ttk.Entry(hide_frame, textvariable=self.html_out_var, width=50).grid(row=2, column=1, padx=6)
        ttk.Button(hide_frame, text="Save As", command=self._save_html_out).grid(row=2, column=2)

        ttk.Button(hide_frame, text="HIDE FILE", command=self._hide_html_data).grid(row=3, column=0, columnspan=3, pady=(10, 0))

        self.hide_log_html = ttk.Label(hide_frame, text="", foreground="green")
        self.hide_log_html.grid(row=4, column=0, columnspan=3, pady=(8, 0))

        # Extraction UI for HTML
        extract_frame = ttk.LabelFrame(parent, text="Extract Hidden File", padding=(10, 10))
        extract_frame.pack(fill="x", padx=4, pady=(8, 0))

        ttk.Label(extract_frame, text="Select HTML file to Extract File:").grid(row=0, column=0, sticky="w")
        self.html_extract_var = tk.StringVar()
        ttk.Entry(extract_frame, textvariable=self.html_extract_var, width=50).grid(row=0, column=1, padx=6)
        ttk.Button(extract_frame, text="Browse", command=self._browse_html_extract).grid(row=0, column=2)

        ttk.Button(extract_frame, text="EXTRACT FILE", command=self._extract_html_data).grid(row=1, column=0, columnspan=3, pady=(10, 0))

        self.extract_log_html = ttk.Label(extract_frame, text="", foreground="green")
        self.extract_log_html.grid(row=2, column=0, columnspan=3, pady=(8, 0))

    def _browse_html_in(self):
        p = filedialog.askopenfilename(filetypes=[("HTML Files", "*.html;*.htm")])
        if p:
            self.html_in_var.set(p)

    def _browse_secret_html_file(self):
        p = filedialog.askopenfilename(filetypes=[("All Files", "*.*")])
        if p:
            self.secret_file_html_var.set(p)

    def _save_html_out(self):
        p = filedialog.asksaveasfilename(defaultextension=".html", filetypes=[("HTML", "*.html")])
        if p:
            self.html_out_var.set(p)

    def _browse_html_extract(self):
        p = filedialog.askopenfilename(filetypes=[("HTML Files", "*.html;*.htm")])
        if p:
            self.html_extract_var.set(p)

    def _hide_html_data(self):
        in_html = self.html_in_var.get().strip()
        secret_file = self.secret_file_html_var.get().strip()
        out_html = self.html_out_var.get().strip()

        if not in_html or not secret_file or not out_html:
            messagebox.showerror("Error", "Please select input HTML, secret file, and output HTML.")
            return

        try:
            with open(secret_file, "rb") as f:
                encoded = base64.b64encode(f.read()).decode("utf-8")

            filename_only = os.path.basename(secret_file)

            with open(in_html, "r", encoding="utf-8") as html_file:
                html_content = html_file.read()

            stego_html = f'<!-- HiddenFile:{encoded} -->\n' + html_content

            with open(out_html, "w", encoding="utf-8") as f:
                f.write(stego_html)

            self.hide_log_html.config(text=f"File hidden successfully → {out_html}", foreground="green")
            messagebox.showinfo("Success", "File hidden successfully!")

        except Exception as e:
            self.hide_log_html.config(text=f"Error: {e}", foreground="red")
            messagebox.showerror("Error", str(e))

    def _extract_html_data(self):
        html_path = self.html_extract_var.get().strip()
        if not html_path:
            messagebox.showerror("Error", "Select an HTML file first.")
            return

        try:
            with open(html_path, "r", encoding="utf-8") as f:
                html_content = f.read()

            start_index = html_content.find("<!-- HiddenFile:")
            if start_index == -1:
                messagebox.showinfo("Info", "No hidden file found in this HTML.")
                return

            start_index += len("<!-- HiddenFile:")
            end_index = html_content.find("-->", start_index)

            if end_index == -1:
                messagebox.showinfo("Info", "No hidden file found in this HTML.")
                return

            encoded = html_content[start_index:end_index].strip()
            filename = "extracted_file"

            if encoded:
                data = base64.b64decode(encoded)

                save_path = filedialog.asksaveasfilename(initialfile=filename)

                if save_path:
                    with open(save_path, "wb") as f:
                        f.write(data)

                    self.extract_log_html.config(text=f"Extracted to: {save_path}", foreground="green")
                    messagebox.showinfo("Success", "File extracted successfully!")

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # --- LSB Steganography UI ---
    def _build_lsb_ui(self, parent):
        hide_frame = ttk.LabelFrame(parent, text="Hide Message in Image", padding=(10, 10))
        hide_frame.pack(fill="x", padx=20, pady=(10, 5))

        ttk.Label(hide_frame, text="Select Image:").grid(row=0, column=0, sticky="w", padx=(5, 10))
        self.image_path_var = tk.StringVar()
        image_entry = ttk.Entry(hide_frame, textvariable=self.image_path_var, width=40)
        image_entry.grid(row=0, column=1, padx=6)
        ttk.Button(hide_frame, text="Browse", command=self._browse_image, width=10).grid(row=0, column=2)

        ttk.Label(hide_frame, text="Enter Message to Hide:").grid(row=1, column=0, sticky="w", pady=(8, 0))
        self.message_var = tk.StringVar()
        message_entry = ttk.Entry(hide_frame, textvariable=self.message_var, width=40)
        message_entry.grid(row=1, column=1, padx=6, pady=(8, 0))

        ttk.Button(hide_frame, text="HIDE MESSAGE", command=self._hide_message, width=20).grid(
            row=2, column=0, columnspan=3, pady=(10, 0)
        )

        # Log message for hide action
        self.hide_log_lsb = ttk.Label(hide_frame, text="", foreground="green")
        self.hide_log_lsb.grid(row=3, column=0, columnspan=3, pady=(8, 0))

        # Frame for extracting message
        extract_frame = ttk.LabelFrame(parent, text="Extract Message from Image", padding=(10, 10))
        extract_frame.pack(fill="x", padx=20, pady=(15, 5))

        ttk.Label(extract_frame, text="Select Image to Extract Message:").grid(row=0, column=0, sticky="w", padx=(5, 10))
        self.extract_image_var = tk.StringVar()
        extract_entry = ttk.Entry(extract_frame, textvariable=self.extract_image_var, width=40)
        extract_entry.grid(row=0, column=1, padx=6)
        ttk.Button(extract_frame, text="Browse", command=self._browse_extract_image, width=10).grid(row=0, column=2)

        ttk.Button(extract_frame, text="EXTRACT MESSAGE", command=self._extract_message, width=20).grid(
            row=1, column=0, columnspan=3, pady=(10, 0)
        )

        # Log message for extract action
        self.extract_log_lsb = ttk.Label(extract_frame, text="", foreground="green")
        self.extract_log_lsb.grid(row=2, column=0, columnspan=3, pady=(8, 0))

    def _browse_image(self):
        p = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg")])
        if p:
            self.image_path_var.set(p)

    def _browse_extract_image(self):
        p = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg")])
        if p:
            self.extract_image_var.set(p)

    def _hide_message(self):
        image_path = self.image_path_var.get().strip()
        message = self.message_var.get().strip()

        if not image_path or not message:
            messagebox.showerror("Error", "Please select an image and enter a message to hide.")
            return

        try:
            # Add a special end marker (e.g., '\0') to the message to signify the end
            message += '\0'  # Using null character as delimiter
            message_bits = ''.join(format(ord(char), '08b') for char in message)
            
            image = Image.open(image_path)
            img_array = np.array(image)

            # Check if the image can hold the message
            if len(message_bits) > img_array.size:
                messagebox.showerror("Error", "Message is too large to hide in this image.")
                return

            message_index = 0
            for i in range(img_array.shape[0]):
                for j in range(img_array.shape[1]):
                    for k in range(img_array.shape[2]):
                        if message_index < len(message_bits):
                            img_array[i, j, k] = (img_array[i, j, k] & 0xFE) | int(message_bits[message_index])
                            message_index += 1

            output_image_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")])
            if output_image_path:
                output_image = Image.fromarray(img_array)
                output_image.save(output_image_path)
                self.hide_log_lsb.config(text=f"Message hidden successfully → {output_image_path}", foreground="green")
                messagebox.showinfo("Success", "Message hidden successfully!")

        except Exception as e:
            self.hide_log_lsb.config(text=f"Error: {e}", foreground="red")
            messagebox.showerror("Error", str(e))

    def _extract_message(self):
        image_path = self.extract_image_var.get().strip()
        if not image_path:
            messagebox.showerror("Error", "Please select an image to extract the message from.")
            return

        try:
            image = Image.open(image_path)
            img_array = np.array(image)

            # Extract the binary bits from the image
            message_bits = []
            for i in range(img_array.shape[0]):
                for j in range(img_array.shape[1]):
                    for k in range(img_array.shape[2]):
                        message_bits.append(str(img_array[i, j, k] & 1))

            # Convert the binary bits back to a string
            message = ''.join(message_bits)
            byte_array = [message[i:i+8] for i in range(0, len(message), 8)]
            extracted_message = ''.join([chr(int(byte, 2)) for byte in byte_array])

            # Remove padding (e.g., null character) and stop at the first \0
            extracted_message = extracted_message.split('\0')[0]

            if extracted_message:
                self.extract_log_lsb.config(text=f"Extracted Message: {extracted_message}", foreground="green")
                messagebox.showinfo("Success", f"Extracted Message: {extracted_message}")
            else:
                self.extract_log_lsb.config(text="No hidden message found.", foreground="red")
                messagebox.showinfo("Info", "No hidden message found in the selected image.")

        except Exception as e:
            self.extract_log_lsb.config(text=f"Error: {e}", foreground="red")
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    app = SteganographyApp()
    app.mainloop()

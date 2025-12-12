Steganography Tools - README

This repository contains three steganography tools that allow you to hide and extract files or messages in/from PDF, HTML, and Image files. These tools come with simple graphical user interfaces (GUIs) built using Python and Tkinter.

1. PDF Steganography Tool

Functionality:
This tool lets you hide a secret file (e.g., images, documents) inside a PDF file. You can later extract the hidden file from the PDF.

How to Use:

Hide File:
Select the PDF you want to use as a cover, choose the secret file you want to hide, and save the new PDF that contains the hidden file.

Extract File:
Select a PDF containing the hidden file and extract it to your desired location.

2. HTML Steganography Tool

Functionality:
This tool allows you to hide any file inside an HTML file by encoding it as a base64 string and embedding it within HTML comments. You can later extract the file from the HTML.

How to Use:

Hide File:
Choose an HTML file, select the secret file to hide, and save the output HTML with the embedded file.

Extract File:
Select the HTML file with the hidden file, and extract it to your chosen location.

3. LSB Steganography Tool

Functionality:
This tool lets you hide text messages inside an image using the Least Significant Bit (LSB) method. The hidden message can later be extracted from the image.

4. 📝 ZW Steganography Tool (Zero-Width Text)
Functionality: This tool enables you to hide an entire file (image, document, ZIP, etc.) within ordinary plain text. It utilizes Zero-Width Characters (invisible Unicode characters) to represent the binary data of the secret file, embedding this sequence into the cover text.

Key Feature: It provides a high level of concealment as no visible changes or extra spaces appear in the text.

How to Use:

Hide File: Input the cover text, select the secret file, and save the stego text to a new TXT file.

Extract File: Paste the stego text (the text containing the hidden file) into the extraction field. The tool will decode the invisible characters and save the original file at your chosen location.

How to Use:

Hide Message:
Select an image, input the message you want to hide, and save the image with the embedded message.

Extract Message:
Choose an image containing a hidden message and extract the message from it.

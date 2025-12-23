import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk, ImageEnhance, ImageOps
import numpy as np
import time


class PixelLabApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Laboratorium Pixel")
        self.root.attributes("-fullscreen", True)
        self.root.bind("<Escape>", lambda e: self.root.attributes("-fullscreen", False))
        self.root.configure(bg="white")

        # ===== FONT =====
        self.TITLE_FONT = ("Segoe UI", 22, "bold")
        self.SUB_FONT = ("Segoe UI", 10)
        self.SECTION_FONT = ("Segoe UI", 13, "bold")
        self.LABEL_FONT = ("Segoe UI", 10)
        self.IMAGE_TITLE_FONT = ("Segoe UI", 15, "bold")

        self.original_image = None
        self.processed_image = None

        self.create_ui()

    # ======================================================
    # UI
    # ======================================================
    def create_ui(self):
        # ===== HEADER =====
        header = tk.Frame(self.root, bg="white")
        header.pack(fill="x", pady=(10, 0))

        tk.Label(header, text="Laboratorium Pixel",
                font=self.TITLE_FONT, bg="white").pack()

        tk.Label(
            header,
            text="Unggah citra dan atur parameter untuk melihat hasil transformasi secara real-time",
            font=self.SUB_FONT, fg="#555", bg="white"
        ).pack(pady=(0, 15))

        # ===== MAIN =====
        main = tk.Frame(self.root, bg="white")
        main.pack(expand=True, fill="both")

        # ===== SIDEBAR =====
        left = tk.Frame(main, width=320, bg="#f5f7fa")
        left.pack(side="left", fill="y")

        # Input
        tk.Label(left, text="Input Citra",
                font=self.SECTION_FONT, bg="#f5f7fa").pack(pady=(20, 5))

        tk.Button(left, text="Unggah Gambar",
                width=22, command=self.load_image).pack(pady=5)
        # Kontrol
        tk.Label(left, text="Kontrol Operasi",
                font=self.SECTION_FONT, bg="#f5f7fa").pack(pady=(20, 10))

        # Brightness
        tk.Label(left, text="Kecerahan (Brightness)",
                font=self.LABEL_FONT, bg="#f5f7fa").pack(anchor="w", padx=15)
        self.brightness = tk.Scale(
            left, from_=0.5, to=2.0, resolution=0.1,
            orient="horizontal", command=self.apply_operations
        )
        self.brightness.set(1.0)
        self.brightness.pack(fill="x", padx=15)

        # Contrast
        tk.Label(left, text="Kontras (Contrast)",
                font=self.LABEL_FONT, bg="#f5f7fa").pack(anchor="w", padx=15, pady=(10, 0))
        self.contrast = tk.Scale(
            left, from_=0.5, to=2.0, resolution=0.1,
            orient="horizontal", command=self.apply_operations
        )
        self.contrast.set(1.0)
        self.contrast.pack(fill="x", padx=15)

        # Mode
        tk.Label(left, text="Mode Citra",
                font=self.SECTION_FONT, bg="#f5f7fa").pack(pady=10)

        self.mode = tk.StringVar(value="none")

        for text, val in [
            ("Grayscale (Abu-abu)", "grayscale"),
            ("Invert (Negatif)", "invert"),
            ("Thresholding (Biner)", "threshold")
        ]:
            tk.Radiobutton(
                left, text=text, value=val,
                variable=self.mode, bg="#f5f7fa",
                command=self.apply_operations
            ).pack(anchor="w", padx=25)

        self.threshold_entry = tk.Entry(left)
        self.threshold_entry.insert(0, "128")
        self.threshold_entry.pack(padx=25, pady=5)

        tk.Button(left, text="Reset",
                width=12, command=self.reset).pack(pady=20)

        # ===== CONTENT =====
        right = tk.Frame(main, bg="white")
        right.pack(side="right", expand=True, fill="both")

        image_frame = tk.Frame(right, bg="white")
        image_frame.pack(expand=True)

        # ===== ORIGINAL IMAGE =====
        left_img = tk.Frame(image_frame, bg="white")
        left_img.pack(side="left", padx=60)

        tk.Label(left_img, text="Citra Asli (Original)",
                font=self.IMAGE_TITLE_FONT, bg="white").pack(pady=10)

        self.original_canvas = tk.Label(
            left_img, bg="white", bd=1, relief="solid"
        )
        self.original_canvas.pack()

        # Info Citra Asli
        self.time_label = tk.Label(
            left_img, text="Waktu Proses: -",
            font=self.LABEL_FONT, bg="white"
        )
        self.time_label.pack(pady=(8, 0))

        self.pixel_label = tk.Label(
            left_img, text="Pixel Total: -",
            font=self.LABEL_FONT, bg="white"
        )
        self.pixel_label.pack()

        # ===== OUTPUT IMAGE =====
        right_img = tk.Frame(image_frame, bg="white")
        right_img.pack(side="right", padx=60)

        tk.Label(right_img, text="Hasil Proses (Output)",
                font=self.IMAGE_TITLE_FONT, bg="white").pack(pady=10)

        self.processed_canvas = tk.Label(
            right_img, bg="white", bd=1, relief="solid"
        )
        self.processed_canvas.pack()

        # Info Hasil Proses
        self.mode_label = tk.Label(
            right_img, text="Mode Warna: -",
            font=self.LABEL_FONT, bg="white"
        )
        self.mode_label.pack(pady=(8, 0))

        self.intensity_label = tk.Label(
            right_img, text="Intensitas Rata-rata: -",
            font=self.LABEL_FONT, bg="white"
        )
        self.intensity_label.pack()

    # ======================================================
    # LOAD IMAGE
    # ======================================================
    def load_image(self):
        path = filedialog.askopenfilename(
            filetypes=[("Image Files", "*.jpg *.png *.jpeg")]
        )
        if path:
            self.original_image = Image.open(path).resize((400, 300))
            self.processed_image = self.original_image.copy()
            self.apply_operations()

    # ======================================================
    # IMAGE PROCESSING
    # ======================================================
    def apply_operations(self, event=None):
        if self.original_image is None:
            return

        start = time.time()
        img = self.original_image.copy()

        # Brightness & Contrast
        img = ImageEnhance.Brightness(img).enhance(self.brightness.get())
        img = ImageEnhance.Contrast(img).enhance(self.contrast.get())

        mode_text = "RGB"

        if self.mode.get() == "grayscale":
            img = ImageOps.grayscale(img)
            mode_text = "Grayscale"
        elif self.mode.get() == "invert":
            img = ImageOps.invert(img.convert("RGB"))
            mode_text = "RGB (Inverted)"
        elif self.mode.get() == "threshold":
            gray = ImageOps.grayscale(img)
            t = int(self.threshold_entry.get())
            img = gray.point(lambda p: 255 if p > t else 0)
            mode_text = "Binary"

        end = time.time()

        arr = np.array(img)
        intensity = int(arr.mean())
        pixels = arr.shape[0] * arr.shape[1]

        # Update Info
        self.time_label.config(
            text=f"Waktu Proses: {int((end - start) * 1000)} ms"
        )
        self.pixel_label.config(
            text=f"Pixel Total: {pixels:,}"
        )
        self.mode_label.config(
            text=f"Mode Warna: {mode_text}"
        )
        self.intensity_label.config(
            text=f"Intensitas Rata-rata: {intensity}"
        )

        self.processed_image = img
        self.show_images()

    # ======================================================
    # DISPLAY
    # ======================================================
    def show_images(self):
        o = ImageTk.PhotoImage(self.original_image)
        p = ImageTk.PhotoImage(self.processed_image)

        self.original_canvas.config(image=o)
        self.original_canvas.image = o

        self.processed_canvas.config(image=p)
        self.processed_canvas.image = p

    # ======================================================
    # RESET
    # ======================================================
    def reset(self):
        self.brightness.set(1.0)
        self.contrast.set(1.0)
        self.mode.set("none")
        self.threshold_entry.delete(0, tk.END)
        self.threshold_entry.insert(0, "128")
        self.processed_image = self.original_image
        self.apply_operations()


# ======================================================
# RUN
# ======================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = PixelLabApp(root)
    root.mainloop()

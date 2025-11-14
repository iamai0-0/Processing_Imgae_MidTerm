import cv2
import numpy as np
import tkinter as tk
from tkinter import filedialog, ttk, Label, Entry, LEFT, RIGHT, BOTH, X, Y, VERTICAL, HORIZONTAL, END
from PIL import Image, ImageTk

# ========================================
# CÀI ĐẶT CHUNG
# ========================================
root = tk.Tk()
root.title("Advanced Image Editor Pro")
root.geometry("1400x900")
root.configure(bg="#f4f4f4")

original_image = None
processed_image = None

# KÍCH THƯỚC HIỂN THỊ ẢNH (pixel)
DISPLAY_WIDTH = 520
DISPLAY_HEIGHT = 420

# ========================================
# CANVAS + SCROLLBAR
# ========================================
canvas = tk.Canvas(root)
scrollbar = ttk.Scrollbar(root, orient="vertical", command=canvas.yview)
canvas.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)

main_frame = ttk.Frame(canvas)
canvas.create_window((0, 0), window=main_frame, anchor="nw")
main_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

# ========================================
# HÀM HỖ TRỢ
# ========================================
def load_image():
    global original_image, processed_image
    path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp")])
    if path:
        original_image = cv2.imread(path)
        if original_image is not None:
            processed_image = original_image.copy()
            update_displays()

def update_displays():
    if original_image is None: return

    def show(img, label):
        h, w = img.shape[:2]
        scale = min(DISPLAY_WIDTH / w, DISPLAY_HEIGHT / h)
        new_w, new_h = int(w * scale), int(h * scale)
        if new_w > 0 and new_h > 0:
            resized = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
            rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
            pil = Image.fromarray(rgb)
            tk_img = ImageTk.PhotoImage(pil)
            label.config(image=tk_img)
            label.image = tk_img

    show(original_image, label_original)
    show(processed_image, label_processed)

def save_image():
    if processed_image is not None:
        path = filedialog.asksaveasfilename(defaultextension=".png")
        if path: cv2.imwrite(path, processed_image)

# ========================================
# XỬ LÝ ẢNH
# ========================================
def grayscale():
    global processed_image
    processed_image = cv2.cvtColor(cv2.cvtColor(original_image, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    update_displays()

def edge_detection(t1, t2):
    try: t1, t2 = int(t1.get()), int(t2.get())
    except: t1, t2 = 100, 200
    gray = cv2.cvtColor(original_image, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, max(0, t1), max(0, t2))
    global processed_image
    processed_image = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    update_displays()

def gaussian_blur(k_entry):
    try: k = int(k_entry.get())
    except: k = 15
    k = k if k % 2 == 1 else k + 1
    if k < 1: k = 1
    global processed_image
    processed_image = cv2.GaussianBlur(original_image, (k, k), 0)
    update_displays()

def median_blur(k_entry):
    try: k = int(k_entry.get())
    except: k = 15
    k = k if k % 2 == 1 else k + 1
    if k < 1: k = 1
    global processed_image
    processed_image = cv2.medianBlur(original_image, k)
    update_displays()

def apply_sepia():
    sepia = np.array([[0.272, 0.534, 0.131], [0.349, 0.686, 0.168], [0.393, 0.769, 0.189]])
    global processed_image
    processed_image = cv2.transform(original_image, sepia)
    processed_image = np.clip(processed_image, 0, 255).astype(np.uint8)
    update_displays()

def flip_image(dir):
    global processed_image
    code = 1 if dir == "horizontal" else 0
    processed_image = cv2.flip(processed_image, code)
    update_displays()

def rotate_image(angle_entry):
    try: angle = float(angle_entry.get())
    except: angle = 0
    h, w = processed_image.shape[:2]
    M = cv2.getRotationMatrix2D((w//2, h//2), angle, 1.0)
    global processed_image
    processed_image = cv2.warpAffine(processed_image, M, (w, h))
    update_displays()

def adjust_brightness(v): 
    global processed_image
    processed_image = cv2.convertScaleAbs(original_image, beta=int(v)-50)
    update_displays()

def adjust_contrast(v): 
    global processed_image
    processed_image = cv2.convertScaleAbs(original_image, alpha=float(v)/50)
    update_displays()

def adjust_saturation(v):
    hsv = cv2.cvtColor(original_image, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:,:,1] *= (int(v)/50)
    hsv[:,:,1] = np.clip(hsv[:,:,1], 0, 255)
    global processed_image
    processed_image = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    update_displays()

def resize_image(v):
    scale = int(v) / 100.0
    w, h = int(original_image.shape[1] * scale), int(original_image.shape[0] * scale)
    if w > 0 and h > 0:
        global processed_image
        processed_image = cv2.resize(original_image, (w, h))
    update_displays()

# ========================================
# GIAO DIỆN
# ========================================
style = ttk.Style(); style.theme_use('clam')

# Tiêu đề
ttk.Label(main_frame, text="Advanced Image Editor Pro", font=("Helvetica", 20, "bold")).pack(pady=15)

content = ttk.Frame(main_frame); content.pack(pady=10, padx=20, fill=X)

# === CONTROLS ===
left = ttk.LabelFrame(content, text=" Controls ", padding=10)
left.pack(side=LEFT, padx=10, fill=Y)
for text, cmd in [("Load Image", load_image), ("Save Image", save_image), ("Grayscale", grayscale), ("Sepia Filter", apply_sepia)]:
    ttk.Button(left, text=text, command=cmd, width=18).pack(pady=4)

# === ẢNH (ĐÃ SỬA LỖI) ===
img_box = ttk.Frame(content); img_box.pack(side=LEFT, padx=10)

# Ảnh gốc
orig = ttk.LabelFrame(img_box, text=" Original Image ", padding=10)
orig.pack(side=LEFT, padx=10)
label_original = Label(orig, bg="white")  # XÓA width, height
label_original.pack(expand=True, fill=BOTH)  # TỰ ĐỘNG CO GIÃN

# Ảnh xử lý
proc = ttk.LabelFrame(img_box, text=" Processed Image ", padding=10)
proc.pack(side=LEFT, padx=10)
label_processed = Label(proc, bg="white")  # XÓA width, height
label_processed.pack(expand=True, fill=BOTH)  # TỰ ĐỘNG CO GIÃN

# === BỘ LỌC ===
filters = ttk.LabelFrame(main_frame, text=" Advanced Filters ", padding=15)
filters.pack(pady=15, fill=X, padx=20)

# Canny
r1 = ttk.Frame(filters); r1.pack(fill=X, pady=4)
ttk.Label(r1, text="Canny:", width=15).pack(side=LEFT)
e1 = ttk.Entry(r1, width=5); e1.insert(0,"100"); e1.pack(side=LEFT, padx=2)
ttk.Label(r1, text="-").pack(side=LEFT)
e2 = ttk.Entry(r1, width=5); e2.insert(0,"200"); e2.pack(side=LEFT, padx=2)
ttk.Button(r1, text="Apply", command=lambda: edge_detection(e1,e2)).pack(side=LEFT, padx=5)

# Gaussian
r2 = ttk.Frame(filters); r2.pack(fill=X, pady=4)
ttk.Label(r2, text="Gaussian:", width=15).pack(side=LEFT)
eg = ttk.Entry(r2, width=5); eg.insert(0,"15"); eg.pack(side=LEFT, padx=2)
ttk.Button(r2, text="Apply", command=lambda: gaussian_blur(eg)).pack(side=LEFT, padx=5)

# Median
r3 = ttk.Frame(filters); r3.pack(fill=X, pady=4)
ttk.Label(r3, text="Median:", width=15).pack(side=LEFT)
em = ttk.Entry(r3, width=5); em.insert(0,"15"); em.pack(side=LEFT, padx=2)
ttk.Button(r3, text="Apply", command=lambda: median_blur(em)).pack(side=LEFT, padx=5)

# === ĐIỀU CHỈNH ===
adj = ttk.LabelFrame(main_frame, text=" Adjustments ", padding=15)
adj.pack(pady=15, fill=X, padx=20)

for name, mn, mx, df, cmd in [
    ("Brightness", 0, 100, 50, adjust_brightness),
    ("Contrast", 10, 100, 50, adjust_contrast),
    ("Saturation", 0, 100, 50, adjust_saturation),
    ("Resize (%)", 10, 200, 100, resize_image)
]:
    r = ttk.Frame(adj); r.pack(fill=X, pady=5)
    ttk.Label(r, text=name+":", width=15).pack(side=LEFT)
    s = ttk.Scale(r, from_=mn, to=mx, command=cmd); s.set(df); s.pack(side=LEFT, fill=X, expand=True, padx=5)
    l = ttk.Label(r, text=str(df), width=5); l.pack(side=RIGHT)
    s.config(command=lambda v, lbl=l, c=cmd: [lbl.config(text=str(int(float(v)))), c(v)])

# Rotate
rr = ttk.Frame(adj); rr.pack(fill=X, pady=8)
ttk.Label(rr, text="Rotate (°):", width=15).pack(side=LEFT)
er = ttk.Entry(rr, width=8); er.insert(0,"0"); er.pack(side=LEFT, padx=5)
ttk.Button(rr, text="Apply", command=lambda: rotate_image(er)).pack(side=LEFT)

# Flip
rf = ttk.Frame(adj); rf.pack(pady=10)
ttk.Button(rf, text="Flip H", command=lambda: flip_image("horizontal")).pack(side=LEFT, padx=8)
ttk.Button(rf, text="Flip V", command=lambda: flip_image("vertical")).pack(side=LEFT, padx=8)

# ========================================
root.mainloop()
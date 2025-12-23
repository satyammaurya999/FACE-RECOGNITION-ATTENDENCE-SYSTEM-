import tkinter as tk
from tkinter import ttk, messagebox
import os

# ================= COLORS =================
BLUE = "#003663"
LIGHT_GREY = "#dddddd"
WHITE = "#ffffff"
ORANGE = "#ff6633"
GREEN = "#6cc070"
BORDER_GREY = "#bbbbbb"

# ================= WINDOW =================
root = tk.Tk()
root.title("Face Recognition Attendance System")
root.state("zoomed")
root.resizable(True, True)
root.configure(bg=LIGHT_GREY)

# ================= HEADER =================
header = tk.Frame(root, bg=BLUE)
header.pack(fill="x")

tk.Label(
    header,
    text="Face Recognition Attendance System",
    bg=BLUE,
    fg=WHITE,
    font=("Segoe UI", 22, "bold")
).pack(pady=18)

# ================= MAIN AREA =================
main = tk.Frame(root, bg=LIGHT_GREY)
main.pack(expand=True, fill="both", padx=60, pady=30)

main.grid_columnconfigure(0, weight=1)
main.grid_columnconfigure(1, weight=1)
main.grid_rowconfigure(0, weight=1)

# ================= SHADOW FRAME =================
def shadow_frame(parent):
    shadow = tk.Frame(parent, bg="#aaaaaa")
    shadow.place(relx=0.02, rely=0.02, relwidth=0.96, relheight=0.96)

    frame = tk.Frame(parent, bg=WHITE)
    frame.place(relx=0, rely=0, relwidth=0.96, relheight=0.96)

    frame.pack_propagate(False)
    return frame

# ================= PILL TITLE =================
def pill_title(parent, text):
    canvas = tk.Canvas(parent, bg=WHITE, highlightthickness=0)
    canvas.pack(pady=35)

    font = ("Segoe UI", 18, "bold")
    tmp = canvas.create_text(0, 0, text=text, font=font, anchor="nw")
    bbox = canvas.bbox(tmp)
    canvas.delete(tmp)

    pad_x, pad_y = 28, 14
    w = bbox[2] - bbox[0] + pad_x * 2
    h = bbox[3] - bbox[1] + pad_y * 2
    r = h // 2

    canvas.config(width=w, height=h)

    canvas.create_arc(0, 0, h, h, start=90, extent=180, fill=BLUE, outline=BLUE)
    canvas.create_arc(w - h, 0, w, h, start=-90, extent=180, fill=BLUE, outline=BLUE)
    canvas.create_rectangle(r, 0, w - r, h, fill=BLUE, outline=BLUE)

    canvas.create_text(w // 2, h // 2, text=text, fill=WHITE, font=font)

# ================= LEFT PANEL =================
left_container = tk.Frame(main, bg=LIGHT_GREY)
left_container.grid(row=0, column=0, sticky="nsew", padx=40)

left = shadow_frame(left_container)
pill_title(left, "Already Registered Student")

def start_attendance():
    os.system("python recognize_face.py")

ttk.Style().configure(
    "Attend.TButton",
    font=("Segoe UI", 16, "bold"),
    padding=15
)

ttk.Button(
    left,
    text="▶  Take Attendance",
    style="Attend.TButton",
    command=start_attendance
).pack(pady=120)

# ================= RIGHT PANEL =================
right_container = tk.Frame(main, bg=LIGHT_GREY)
right_container.grid(row=0, column=1, sticky="nsew", padx=40)

right = shadow_frame(right_container)
pill_title(right, "New Student Registration")

# ================= FORM ROW (ENTRY HOVER GLOW) =================
def form_row(parent, label_text):
    row = tk.Frame(parent, bg=WHITE)
    row.pack(pady=12, padx=40, fill="x")

    tk.Label(
        row,
        text=label_text,
        bg=WHITE,
        fg=BLUE,
        font=("Segoe UI", 12, "bold"),
        width=12,
        anchor="w"
    ).pack(side="left")

    border = tk.Frame(row, bg=BORDER_GREY, padx=1.5, pady=1.5)
    border.pack(side="right", fill="x", expand=True)

    entry = tk.Entry(
        border,
        font=("Segoe UI", 12),
        relief="flat"
    )
    entry.pack(fill="x")

    # 🔥 Hover + Focus Glow
    border.bind("<Enter>", lambda e: border.config(bg=BLUE))
    border.bind("<Leave>", lambda e: border.config(bg=BORDER_GREY))
    entry.bind("<FocusIn>", lambda e: border.config(bg=GREEN))
    entry.bind("<FocusOut>", lambda e: border.config(bg=BORDER_GREY))

    return entry

name_e = form_row(right, "Name")
roll_e = form_row(right, "Roll No")
branch_e = form_row(right, "Branch")
section_e = form_row(right, "Section")

# ================= REGISTER ACTION =================
def register_student():
    if not all([name_e.get(), roll_e.get(), branch_e.get(), section_e.get()]):
        messagebox.showerror("Error", "All fields required")
        return

    os.environ["STU_NAME"] = name_e.get()
    os.environ["STU_ROLL"] = roll_e.get()
    os.environ["STU_BRANCH"] = branch_e.get()
    os.environ["STU_SECTION"] = section_e.get()

    os.system("python register_face.py")

ttk.Style().configure(
    "Register.TButton",
    font=("Segoe UI", 14, "bold"),
    padding=12
)

ttk.Button(
    right,
    text="➕  Register & Capture Face",
    style="Register.TButton",
    command=register_student
).pack(pady=35)

# ================= FOOTER =================
footer = tk.Frame(root, bg=BLUE)
footer.pack(fill="x")

tk.Label(
    footer,
    text="Status : Ready",
    bg=BLUE,
    fg=WHITE,
    font=("Segoe UI", 10),
    anchor="w",
    padx=15
).pack(fill="x", pady=6)

root.mainloop()

import cv2
import os
from datetime import datetime
import numpy as np

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

# ================== LOAD HAAR CASCADES ==================
face_cascade = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")
eye_cascade  = cv2.CascadeClassifier("haarcascade_eye.xml")

# ================== LBPH RECOGNIZER ==================
recognizer = cv2.face.LBPHFaceRecognizer_create()

faces = []
labels = []
label_map = {}
student_info = {}
label_id = 0

dataset = "dataset"

# ================== LOAD DATASET ==================
for person in os.listdir(dataset):
    person_path = os.path.join(dataset, person)

    with open(os.path.join(person_path, "info.txt")) as f:
        name, roll, branch, section = f.read().splitlines()

    label_map[label_id] = name
    student_info[name] = {
        "roll": roll,
        "branch": branch,
        "section": section
    }

    for img in os.listdir(person_path):
        if img.endswith(".jpg"):
            img_path = os.path.join(person_path, img)
            img_gray = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
            img_gray = cv2.resize(img_gray, (200, 200))
            faces.append(img_gray)
            labels.append(label_id)

    label_id += 1

recognizer.train(faces, np.array(labels))

# ================== EXCEL ==================
FILE_NAME = "attendance.xlsx"

def ensure_excel():
    if not os.path.exists(FILE_NAME):
        wb = Workbook()
        ws = wb.active
        ws.title = "Attendance"

        headers = ["Name", "Roll", "Branch", "Section", "Date", "Time"]
        ws.append(headers)

        for col in range(1, 7):
            cell = ws.cell(row=1, column=col)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="4F81BD")
            cell.alignment = Alignment(horizontal="center")

        wb.save(FILE_NAME)
        wb.close()

def can_mark_attendance(name):
    wb = load_workbook(FILE_NAME)
    ws = wb.active

    times = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] == name:
            dt = datetime.strptime(row[4] + " " + row[5], "%Y-%m-%d %H:%M:%S")
            times.append(dt)

    wb.close()

    if len(times) == 0:
        return True

    last_time = max(times)
    diff_hours = (datetime.now() - last_time).total_seconds() / 3600
    return diff_hours >= 12

def mark_attendance(name):
    now = datetime.now()

    wb = load_workbook(FILE_NAME)
    ws = wb.active
    row = ws.max_row + 1

    ws.append([
        name,
        student_info[name]["roll"],
        student_info[name]["branch"],
        student_info[name]["section"],
        now.strftime("%Y-%m-%d"),
        now.strftime("%H:%M:%S")
    ])

    for col in range(1, 7):
        cell = ws.cell(row=row, column=col)
        cell.alignment = Alignment(horizontal="center")
        if row % 2 == 0:
            cell.fill = PatternFill("solid", fgColor="EAF1FB")

    for col in ws.columns:
        max_len = max(len(str(c.value)) if c.value else 0 for c in col)
        ws.column_dimensions[col[0].column_letter].width = max_len + 4

    wb.save(FILE_NAME)
    wb.close()

# ================== CAMERA ==================
cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)
ensure_excel()

prev_x = None

print("Blink + Head Move | 12-hour rule ACTIVE")

# ================== MAIN LOOP ==================
while True:
    ret, frame = cam.read()
    if not ret:
        continue

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces_detected = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces_detected:
        roi_gray = gray[y:y+h, x:x+w]
        roi_face = cv2.resize(roi_gray, (200, 200))

        blink = False
        head_move = False

        # --------- BLINK ---------
        eyes = eye_cascade.detectMultiScale(roi_gray, 1.3, 5)
        if len(eyes) <= 1:
            blink = True

        # --------- HEAD MOVE ---------
        if prev_x is not None and abs(prev_x - x) > 10:
            head_move = True
        prev_x = x

        label, confidence = recognizer.predict(roi_face)

        if confidence < 60:
            name = label_map[label]
            print("blink:", blink, "head_move:", head_move)

            if blink and can_mark_attendance(name):
                print("MARKING ATTENDANCE FOR:", name)
                mark_attendance(name)
                cam.release()
                cv2.destroyAllWindows()
                exit(0)
        else:
            name = "Unknown"

        cv2.rectangle(frame, (x, y), (x+w, y+h), (0,255,0), 2)
        cv2.putText(frame, name, (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,0,255), 2)

    cv2.imshow("Face Recognition Attendance", frame)

    if cv2.waitKey(30) & 0xFF == 27:
        break

cam.release()
cv2.destroyAllWindows()

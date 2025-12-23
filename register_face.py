import cv2
import os

# ================== GET DATA FROM GUI ==================
name = os.environ.get("STU_NAME")
roll = os.environ.get("STU_ROLL")
branch = os.environ.get("STU_BRANCH")
section = os.environ.get("STU_SECTION")

if not name or not roll or not branch or not section:
    print("Student details missing!")
    exit()

dataset_path = "dataset"
person_path = os.path.join(dataset_path, name)
os.makedirs(person_path, exist_ok=True)

# ================== SAVE STUDENT INFO ==================
with open(os.path.join(person_path, "info.txt"), "w") as f:
    f.write(f"{name}\n{roll}\n{branch}\n{section}")

# ================== LOAD HAAR CASCADE ==================
face_cascade = cv2.CascadeClassifier(
    "haarcascade_frontalface_default.xml"
)

# ================== CAMERA ==================
cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)
count = 0

print("Camera ON | Collecting face samples...")

while True:
    ret, frame = cam.read()
    if not ret:
        continue

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        count += 1
        face = gray[y:y+h, x:x+w]
        face = cv2.resize(face, (200, 200))

        cv2.imwrite(f"{person_path}/{count}.jpg", face)
        cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)

        print(f"Saved image {count}")

    cv2.imshow("Register Face", frame)

    if cv2.waitKey(1) == ord('q') or count >= 20:
        break

cam.release()
cv2.destroyAllWindows()
print("Face registration done!")

import cv2
import time

cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)
time.sleep(2)

while True:
    ret, frame = cam.read()
    if not ret:
        continue

    cv2.imshow("Camera Test", frame)

    if cv2.waitKey(30) & 0xFF == 27:
        break

cam.release()
cv2.destroyAllWindows()

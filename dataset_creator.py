import argparse
import cv2
import os
from camera_utils import open_camera


def parse_args():
    parser = argparse.ArgumentParser(description="Create face dataset images from a selected webcam.")
    parser.add_argument(
        "-d",
        "--device",
        type=int,
        default=0,
        help="Preferred camera device index (default 0).",
    )
    parser.add_argument(
        "-m",
        "--max-devices",
        type=int,
        default=4,
        help="Maximum camera index to scan for a working device.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    face_id = input("Enter numeric ID (ex: 1,2,3): ")

    path = "dataset"
    if not os.path.exists(path):
        os.mkdir(path)

    cam, used_device = open_camera(args.device, args.max_devices)
    if cam is None:
        print(f"Unable to open any camera. Tried device indexes 0 through {args.max_devices}.")
        return 1

    print(f"Using camera device {used_device}")

    face_detector = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    count = 0

    while True:
        ret, img = cam.read()
        if not ret:
            continue

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_detector.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            count += 1
            cv2.imwrite(f"{path}/{face_id}.{count}.jpg", gray[y:y+h, x:x+w])
            cv2.rectangle(img, (x, y), (x+w, y+h), (255, 0, 0), 2)

        cv2.imshow('Dataset Creator', img)

        if cv2.waitKey(1) == ord('q') or count >= 50:
            break

    cam.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
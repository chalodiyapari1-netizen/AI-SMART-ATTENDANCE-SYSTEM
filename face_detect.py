import argparse
import cv2
from camera_utils import open_camera

# Load face detection model
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)


def parse_args():
    parser = argparse.ArgumentParser(description="Run face detection with a selected webcam.")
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
    cap, used_device = open_camera(args.device, args.max_devices)
    if cap is None:
        print(f"Unable to open any camera. Tried device indexes 0 through {args.max_devices}.")
        return 1

    print(f"Using camera device {used_device}")

    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

        cv2.imshow("Face Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
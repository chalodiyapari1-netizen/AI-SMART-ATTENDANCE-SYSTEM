import argparse
import cv2
from camera_utils import open_camera


def parse_args():
    parser = argparse.ArgumentParser(description="Open a webcam and show the live feed.")
    parser.add_argument(
        "-d",
        "--device",
        type=int,
        default=0,
        help="Preferred camera device index (default: 0).",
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
    cam, used_device = open_camera(args.device, args.max_devices)
    if cam is None:
        print(
            f"Unable to open any camera. Tried device indexes 0 through {args.max_devices}."
        )
        return 1

    print(f"Using camera device {used_device}")

    while True:
        ret, frame = cam.read()
        if not ret:
            continue

        cv2.imshow("Camera", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cam.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

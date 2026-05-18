import cv2
from typing import List, Optional, Tuple


def open_camera(device_id: int = 0, max_devices: int = 5, backend: int = cv2.CAP_DSHOW) -> Tuple[Optional[cv2.VideoCapture], Optional[int]]:
    """Open a working camera device by index.

    Attempts the preferred device first, then searches other camera indexes.
    Returns the opened VideoCapture and the index used.
    """
    candidate_indexes = [device_id] + [i for i in range(max_devices + 1) if i != device_id]

    for index in candidate_indexes:
        cap = cv2.VideoCapture(index, backend)
        if not cap.isOpened():
            cap.release()
            continue

        ret, _ = cap.read()
        if ret:
            return cap, index

        cap.release()

    return None, None


def list_available_cameras(max_devices: int = 5, backend: int = cv2.CAP_DSHOW) -> List[int]:
    available = []
    for index in range(max_devices + 1):
        cap = cv2.VideoCapture(index, backend)
        if cap.isOpened():
            ret, _ = cap.read()
            if ret:
                available.append(index)
        cap.release()
    return available

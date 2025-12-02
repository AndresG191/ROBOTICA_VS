import cv2
import time


"""This class provides functionality for taking photos using a camera.
"""
class PhotoTaker:
    def __init__(self, camera_index=0,target:int=500,person_name:str=""):
        self.person_name = person_name
        self.camera_index = camera_index
        self.cap = cv2.VideoCapture(camera_index)  # or cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)

    """Starts the photo-taking process."""
    def start(self):
        print("OpenCV:", cv2.__version__)

        if not self.cap.isOpened():
            print("ERROR: camera failed to open. Try a different index or close other apps using the camera.")
            return

        captured = 0
        target =  700 # how many frames/photos you want to capture

        while captured < target:
            ret, frame = self.cap.read()
            if not ret:
                print("failed to grab frame — retrying in 0.5s")
                time.sleep(0.01)
                continue

            captured += 1
            filename = f"photo_{self.person_name}{captured:04d}.jpg"
            cv2.imwrite(filename, frame)
            print("Captured", captured, "photos ->", filename)


            cv2.imshow("preview", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
            time.sleep(0.5)

        self.cap.release()
        cv2.destroyAllWindows()
        print("Done. Total captured:", captured)

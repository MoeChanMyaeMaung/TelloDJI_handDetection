import time, cv2
from threading import Thread
from djitellopy import Tello

tello = Tello()

tello.connect()

keepRecording = True
tello.streamon()
frame_read = tello.get_frame_read()

def videoRecorder():
    # create a VideoWrite object, recoring to ./video.avi
    # 创建一个VideoWrite对象，存储画面至./video.avi
    height, width, _ = frame_read.frame.shape
    video = cv2.VideoWriter('mission1.avi', cv2.VideoWriter_fourcc(*'XVID'), 30, (width, height))

    while keepRecording:
        video.write(frame_read.frame)
        time.sleep(1 / 30)

    video.release()

# we need to run the recorder in a seperate thread, otherwise blocking options
#  would prevent frames from getting added to the video

recorder = Thread(target=videoRecorder)
recorder.start()

# configure drone
tello.enable_mission_pads()
tello.set_mission_pad_detection_direction(2)  # Forward & Backward

tello.takeoff()

pad = tello.get_mission_pad_id()

while pad != 1:
    if pad == 2:
        tello.move_back(30)
        tello.rotate_clockwise(360)


    if pad == 6:
        tello.flip_back()
        tello.move_right(30)

    if pad == 5:
        tello.move_forward(30)
        tello.move_left(30)

    if pad == 7:
        tello.move_up(30)
        power = tello.get_battery()
        print("Power Level =", power, "%")
        tello.get_flight_time()

    pad = tello.get_mission_pad_id()

# termination
tello.disable_mission_pads()
tello.land()

keepRecording = False
recorder.join()

tello.end()


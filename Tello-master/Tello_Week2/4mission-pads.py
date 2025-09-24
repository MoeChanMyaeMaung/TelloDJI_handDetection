from djitellopy import Tello

# create and connect
tello = Tello()
tello.connect()

# configure drone
tello.enable_mission_pads()
tello.set_mission_pad_detection_direction(2)  # Forward & Backward

tello.takeoff()

pad = tello.get_mission_pad_id()

# detect and react to pads until we see pad #1
while pad != 1:
    if pad == 2:
        tello.move_up(30)
        tello.move_back(30)

    if pad == 3:
        power = tello.get_battery()
        print("Power Level =", power, "%")

        tello.rotate_clockwise(90)

    if pad == 6:
        tello.move_down(30)
        tello.rotate_counter_clockwise(90)

    if pad == 7:
        tello.land()

    pad = tello.get_mission_pad_id()

# termination
tello.disable_mission_pads()
tello.land()

tello.end()

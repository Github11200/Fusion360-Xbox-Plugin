# Author-
# Description-

import adsk.core, adsk.fusion, adsk.cam, traceback
import threading, random, json
import XInput

app: adsk.core.Application | None = None
ui = adsk.core.UserInterface.cast(None)
handlers = []
stopFlag = None
myCustomEvent = "MyCustomEventId"
customEvent = None
x_increment = 0

SENSITIVITY = 0.00001
ZOOM_SENSITIVITY = 10


def getThumbStickValues():
    left_stick, right_stick = XInput.get_thumb_values(XInput.get_state(0))
    lx, ly = left_stick
    rx, ry = right_stick

    return lx, ly, rx, ry


# The event handler that responds to the custom event being fired.
class ThreadEventHandler(adsk.core.CustomEventHandler):
    def __init__(self):
        super().__init__()

    def notify(self, eventArgs):
        global x_increment

        if app == None:
            return

        viewport = app.activeViewport

        camera = viewport.camera

        lx, ly, rx, ry = getThumbStickValues()
        lt, rt = XInput.get_trigger_values(XInput.get_state(0))
        buttons_pressed = XInput.get_button_values(XInput.get_state(0))

        camera_eye = adsk.core.Point3D.create(camera.eye.x, camera.eye.y, camera.eye.z)
        if rt != 0:
            camera_eye.x -= ZOOM_SENSITIVITY * rt
            camera_eye.y -= ZOOM_SENSITIVITY * rt
            camera_eye.z -= ZOOM_SENSITIVITY * rt
        if lt != 0:
            camera_eye.x += ZOOM_SENSITIVITY * lt
            camera_eye.y += ZOOM_SENSITIVITY * lt
            camera_eye.z += ZOOM_SENSITIVITY * lt

        camera.eye = camera_eye
        camera.upVector = camera.upVector

        viewport.camera = camera


# The class for the new thread.
class MyThread(threading.Thread):
    def __init__(self, event):
        threading.Thread.__init__(self)
        self.stopped = event

    def run(self):
        # Every five seconds fire a custom event, passing a random number.
        while not self.stopped.wait(1):
            args = {"Value": random.randint(1000, 10000) / 1000}
            if app != None:
                app.fireCustomEvent(myCustomEvent, json.dumps(args))


def run(context):
    global ui
    global app
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface

        # Register the custom event and connect the handler.
        global customEvent
        customEvent = app.registerCustomEvent(myCustomEvent)
        onThreadEvent = ThreadEventHandler()
        customEvent.add(onThreadEvent)
        handlers.append(onThreadEvent)

        # Create a new thread for the other processing.
        global stopFlag
        stopFlag = threading.Event()
        myThread = MyThread(stopFlag)
        myThread.start()
    except:
        if ui:
            ui.messageBox("Failed:\n{}".format(traceback.format_exc()))


def stop(context):
    try:
        if handlers.count and customEvent != None:
            customEvent.remove(handlers[0])
        if stopFlag != None:
            stopFlag.set()
        if app != None:
            app.unregisterCustomEvent(myCustomEvent)
        ui.messageBox("Stop addin")
    except:
        if ui:
            ui.messageBox("Failed:\n{}".format(traceback.format_exc()))

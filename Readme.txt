Video streaming over shared WiFi Connection.

Setup:-
Download the Stream.py and Receive.py on respective devices.
Make sure the devices have Python installed on them.
Open the Requirements.txt and run the commands on terminal to download the necessary modules.
Note: The required modules must be installed on both the devices for the program to work.
Also: Make sure both the devices are connected to the same wifi network and frequency.
For instance a network that has dual frequencies: 2.4ghz & 5ghz, the devices need to be connected to the same frequency.
2.4ghz has more range but more lag, 5ghz has less range but also lesser lag.

Run:-
To run the program you can either run it directly using Python itself or VS Code.

1. Open the Stream.py file on the device that you wish to stream the video from.
2. On the device that you wish to receive the streamed video get the ip address of the receiving device.
3. Run in Terminal: ipconfig
4. After entering the ip address in the Stream.py process, it will ask for the camera source.
   a. Enter 0 if the device has an inbuilt webcam.
   b. Enter 1 if its an external webcam.

   c. Or if you wish to stream from a mobile device using the ipWebcam application.
      Make sure the mobile device is connected to the same wifi network and frequency.
      Install the IpWebcam application from PlayStore.
      Open the app, copy the IP Stream URL onto the Stream.py process input.
   [This method is more laggy and buggy depending on network and device aswell.]

5. Open the Receive.py file on the device you wish to display the streamed video on.
[Usually do Step-1. and Step-5. simultaneously if possible].


You can change the size of the output by making changes in the Stream.py file's code.
def process_frame(self, frame: np.ndarray):
        """Process a single frame for transmission."""
        frame = cv2.resize(frame, (1920, 1080))  # Fullscreen size (optional)
In the place of (1920,1080), The pixel size can be modified.

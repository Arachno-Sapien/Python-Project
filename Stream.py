from typing import Optional, Union
import cv2
import socket
import struct
import numpy as np

class VideoStreamer:
    def __init__(self, stream_url: Union[str, int]):
        self.stream_url = stream_url
        self.capture: Optional[cv2.VideoCapture] = None
        self.socket: Optional[socket.socket] = None

    def connect(self, host: str, port: int = 5001) :
        """Establish connection to the receiver."""
        if self.socket is not None:
            self.socket.close()
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.connect((host, port))
        print(f"Connected to receiver at {host}:{port}")

    def start_capture(self):
        """Initialize video capture from the specified source."""
        if self.capture is not None:
            self.capture.release()

        self.capture = cv2.VideoCapture(self.stream_url)
        if not self.capture.isOpened():
            raise RuntimeError(f"Failed to open video stream: {self.stream_url}")
        print("Video capture initialized successfully")

    def process_frame(self, frame: np.ndarray):
        """Process a single frame for transmission."""
        frame = cv2.resize(frame, (1920, 1080))  # Fullscreen size (optional)
        success, buffer = cv2.imencode('.jpg', frame)
        if not success:
            raise ValueError("Failed to encode frame")
        return buffer.tobytes()

    def stream(self):
        """Main streaming loop."""
        if self.capture is None or self.socket is None:
            raise RuntimeError("Streamer not properly initialized")
        try:
            while True:
                ret, frame = self.capture.read()
                if not ret:
                    print("Failed to read frame")
                    break

                frame_data = self.process_frame(frame)
                self.socket.sendall(struct.pack('>I', len(frame_data)))
                self.socket.sendall(frame_data)
        except KeyboardInterrupt:
            print("Streaming interrupted by user")
        except Exception as e:
            print(f"Streaming error: {e}")
        finally:
            self.cleanup()

    def cleanup(self):
        """Release resources."""
        if self.capture and self.capture.isOpened():
            self.capture.release()
        if self.socket:
            self.socket.close()
        print("Resources cleaned up")

def main():
    try:
        # Get IP address of the receiver
        ip_address = input("Enter receiver IP address: ").strip()
        if not ip_address:
            raise ValueError("IP address cannot be empty.")

        # Get camera source
        cam_input = input("Enter camera source (0, 1, or IP stream URL): ").strip()
        if not cam_input:
            raise ValueError("Camera source cannot be empty.")

        # Convert to int if it's a number, else keep it as string
        stream_source: Union[int, str]
        if cam_input.isdigit():
            stream_source = int(cam_input)
        else:
            stream_source = cam_input

        streamer = VideoStreamer(stream_url=stream_source)
        streamer.connect(host=ip_address)
        streamer.start_capture()
        streamer.stream()
    except Exception as e:
        print(f"Fatal error: {e}")
        return 1
    return 0

if __name__ == "__main__":
    exit(main())

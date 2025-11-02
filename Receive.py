from typing import Optional, Tuple
import cv2
import socket
import struct
import numpy as np
class VideoReceiver:
    def __init__(self, port: int = 5001 ):
        self.port = port
        self.server_socket: Optional[socket.socket] = None
        self.client_socket: Optional[socket.socket] = None
        self.address: Optional[Tuple[str, int]] = None
        self._running: bool = False

    def setup_server(self) -> None:
        """Initialize server socket."""
        if self.server_socket is not None:
            self.server_socket.close()
            
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind(('0.0.0.0', self.port))
        self.server_socket.listen(1)
        print(f"Server initialized on port {self.port}")
        print(f"Server listening on port {self.port}")

    def accept_connection(self) -> None:
        """Wait for and accept client connection."""
        if self.server_socket is None:
            raise RuntimeError("Server socket not initialized")
            
        print("Waiting for connection...")
        self.client_socket, self.address = self.server_socket.accept()
        print(f"Connection accepted from {self.address}")

    def receive_frame(self) -> Optional[np.ndarray]:
        """Receive a single frame."""
        if self.client_socket is None:
            raise RuntimeError("Receiver not properly initialized")
        
        # Get frame size
        raw_size = self._receive_bytes(4)
        if not raw_size:
            return None
        frame_size = struct.unpack('>I', raw_size)[0]

        # Get frame data
        frame_data = self._receive_bytes(frame_size)
        if not frame_data:
            return None

        # Decode frame
        try:
            nparr = np.frombuffer(frame_data, dtype=np.uint8)
            return cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        except Exception as e:
            print(f"Frame decoding error: {e}")
            return None

    def _receive_bytes(self, size: int) -> Optional[bytes]:
        """Helper method to receive exact number of bytes."""
        if self.client_socket is None:
            raise RuntimeError("No client connection")
            
        data = bytearray()
        while len(data) < size:
            packet = self.client_socket.recv(size - len(data))
            if not packet:
                return None
            data.extend(packet)
        return bytes(data)

    def start(self) -> None:
        """Main receiving loop."""
        if self.client_socket is None:
            raise RuntimeError("No client connection established")
            
        self._running = True
        frame_count = 0
        try:
            while self._running:
                frame = self.receive_frame()
                if frame is None:
                    print("Failed to receive frame")
                    continue

                frame_count += 1
                if frame_count % 30 == 0:
                    print(f"Processed {frame_count} frames")

                cv2.imshow('Received Video', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

        except KeyboardInterrupt:
            print("Receiving interrupted by user")
        except Exception as e:
            print(f"Receiving error: {e}")
        finally:
            self.cleanup()

    def cleanup(self) -> None:
        """Release resources."""
        self._running = False
        if self.client_socket:
            self.client_socket.close()
        if self.server_socket:
            self.server_socket.close()
        cv2.destroyAllWindows()
        print("Resources cleaned up")

def main() -> int:
    receiver = VideoReceiver()
    try:
        receiver.setup_server()
        receiver.accept_connection()
        receiver.start()
    except Exception as e:
        print(f"Fatal error: {e}")
        return 1
    return 0

if __name__ == "__main__":
    exit(main())

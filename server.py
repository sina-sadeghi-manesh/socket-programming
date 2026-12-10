import socket
import struct

HOST = "127.0.0.1"
PORT = 9001

# The header contains 1 byte for type and 4 bytes for length.
# Both client and server must use the same format.
HEADER_FORMAT = "!BI"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)
TEXT_MESSAGE_TYPE = 1


def recv_exact(sock, size):
    # Keep receiving until we have all the requested bytes.
    data = bytearray()

    while len(data) < size:
        chunk = sock.recv(size - len(data))

        if chunk == b"":
            if len(data) == 0:
                return None

            raise ConnectionError(
                f"Connection closed after {len(data)} of {size} bytes"
            )

        data.extend(chunk)

    return bytes(data)


def receive_message(sock):
    # First, receive the complete 5-byte header.
    header = recv_exact(sock, HEADER_SIZE)

    if header is None:
        return None

    # Extract the message type and payload length from the header.
    message_type, payload_length = struct.unpack(
        HEADER_FORMAT,
        header
    )

    if message_type != TEXT_MESSAGE_TYPE:
        raise ValueError(f"Unsupported message type: {message_type}")

    # Read exactly the number of bytes specified in the header.
    payload = recv_exact(sock, payload_length)

    if payload is None:
        raise ConnectionError(
            "Connection closed before the message payload arrived"
        )

    return payload.decode("utf-8")


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1
        )

        server_socket.bind((HOST, PORT))
        server_socket.listen()

        print(f"Listening on {HOST}:{PORT}")

        conn, addr = server_socket.accept()
        print(f"Connected by {addr}")

        with conn:
            try:
                while True:
                    message = receive_message(conn)

                    if message is None:
                        print("Peer has gone away.")
                        break

                    print(f"Received: {message}")

            except ConnectionError as error:
                print(f"Incomplete message: {error}")


if __name__ == "__main__":
    main()
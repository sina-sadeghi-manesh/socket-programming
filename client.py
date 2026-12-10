import socket
import struct

HOST = "127.0.0.1"
PORT = 9001

# Header: 1 byte for message type + 4 bytes for payload length.
# ! means network byte order (big-endian).
HEADER_FORMAT = "!BI"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)
TEXT_MESSAGE_TYPE = 1


def send_message(sock, message):
    payload = message.encode("utf-8")

    header = struct.pack(
        HEADER_FORMAT,
        TEXT_MESSAGE_TYPE,
        len(payload)
    )

    sock.sendall(header)
    sock.sendall(payload)


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect((HOST, PORT))

        message = input("Enter a message to send: ")

        send_message(client_socket, message + "1")
        send_message(client_socket, message + "2")


if __name__ == "__main__":
    main()
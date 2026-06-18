import io
import unittest

from discord_rpc_switcher.protocol import OP_FRAME, build_set_activity, decode_frame, encode_frame, read_frame, write_frame


class ProtocolTests(unittest.TestCase):
    def test_frame_round_trip(self) -> None:
        payload = {"cmd": "PING", "nonce": "1"}
        frame = decode_frame(encode_frame(OP_FRAME, payload))

        self.assertEqual(frame.opcode, OP_FRAME)
        self.assertEqual(frame.payload, payload)

    def test_stream_round_trip(self) -> None:
        stream = io.BytesIO()
        write_frame(stream, OP_FRAME, {"evt": "READY"})
        stream.seek(0)

        frame = read_frame(stream)

        self.assertEqual(frame.payload["evt"], "READY")

    def test_set_activity_contains_required_shape(self) -> None:
        payload = build_set_activity(123, {"details": "Debugging"})

        self.assertEqual(payload["cmd"], "SET_ACTIVITY")
        self.assertEqual(payload["args"]["pid"], 123)
        self.assertEqual(payload["args"]["activity"]["details"], "Debugging")
        self.assertIn("nonce", payload)


if __name__ == "__main__":
    unittest.main()

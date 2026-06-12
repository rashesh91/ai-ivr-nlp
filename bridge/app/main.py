"""
FreeSWITCH ESL inbound bridge.

Connects to FreeSWITCH via ESL, subscribes to CHANNEL_ANSWER events,
and routes each call through the NLP detection pipeline.

When FREESWITCH_HOST is not reachable, the bridge starts in stub mode —
useful for local development and CI validation.
"""
import logging
import os
import signal
import threading

log = logging.getLogger("bridge")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")

FREESWITCH_HOST = os.environ.get("FREESWITCH_HOST", "127.0.0.1")
FREESWITCH_PORT = int(os.environ.get("FREESWITCH_PORT", "8021"))
FREESWITCH_PASSWORD = os.environ.get("FREESWITCH_PASSWORD", "ClueCon")

try:
    import greenswitch
    _HAS_ESL = True
except ImportError:
    _HAS_ESL = False


def _on_channel_answer(event):
    """Dispatch incoming call to NLP handler in a background thread."""
    from .esl_handler import handle_call
    import asyncio

    call_uuid = event.headers.get("Unique-ID", "unknown")
    log.info("CHANNEL_ANSWER: %s", call_uuid)

    def _run():
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(handle_call(call_uuid, _fs_conn))
        finally:
            loop.close()

    threading.Thread(target=_run, daemon=True).start()


_fs_conn = None


def main():
    global _fs_conn

    if not _HAS_ESL:
        log.info(
            "greenswitch not installed — running in stub mode. "
            "Install with: pip install greenswitch"
        )
        log.info(
            "NLP bridge ready. Connect FreeSWITCH at %s:%d to enable live call routing.",
            FREESWITCH_HOST, FREESWITCH_PORT,
        )
        signal.pause()
        return

    log.info("Connecting to FreeSWITCH at %s:%d ...", FREESWITCH_HOST, FREESWITCH_PORT)
    try:
        _fs_conn = greenswitch.InboundESL(
            host=FREESWITCH_HOST,
            port=FREESWITCH_PORT,
            password=FREESWITCH_PASSWORD,
        )
        _fs_conn.connect()
        _fs_conn.events("plain", "CHANNEL_ANSWER")
        _fs_conn.register_handle("CHANNEL_ANSWER", _on_channel_answer)
        log.info("Connected — listening for incoming calls")
        _fs_conn.run()
    except ConnectionRefusedError:
        log.warning(
            "FreeSWITCH not reachable at %s:%d — running in stub mode",
            FREESWITCH_HOST, FREESWITCH_PORT,
        )
        signal.pause()


if __name__ == "__main__":
    main()

import sys
from types import SimpleNamespace

from cosim_tcp import wire
from cosim_tcp.device import Device, Session


GPIO_PIN = 25


class GpioObserver(Device):
    def __init__(self, args):
        super().__init__(args)

    def claims(self):
        # Drive mask = 0; watch mask = GPIO25.
        return [wire.gpio_claim(0, 1 << GPIO_PIN)]

    def attached(self, ack):
        levels = wire.pin_levels(ack)
        initial_level = bool(levels & (1 << GPIO_PIN))
        print(
            f"GPIO{GPIO_PIN} initial level: "
            f"{'HIGH' if initial_level else 'LOW'}",
            flush=True,
        )

    def gpio(self, pin, level):
        if pin == GPIO_PIN:
            print(
                f"GPIO{pin} changed: {'HIGH' if level else 'LOW'}",
                flush=True,
            )


if __name__ == "__main__":
    observer = GpioObserver(SimpleNamespace())

    print(f"Connecting to ESP-EMU on 127.0.0.1:5590...", flush=True)

    session = Session(
        5590,
        [observer],
        host="127.0.0.1",
        name="gpio25-observer",
    )

    errors = session.run()

    for error in errors:
        print(error, file=sys.stderr)

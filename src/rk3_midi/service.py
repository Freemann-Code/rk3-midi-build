# bei den Imports
from .midi_input import MidiInput

# in __init__
        self.feedback: MidiInput | None = None
        self._next_feedback_try = 0.0

# neue Methode vor run()
    def _poll_feedback(self, device: RK3USB) -> None:
        """Apply CC messages from the host: value >= 64 means on."""
        if self.config.midi_input is None:
            return
        if self.feedback is None:
            now = time.monotonic()
            if now < self._next_feedback_try:
                return
            self._next_feedback_try = now + 2.0
            try:
                self.feedback = MidiInput(self.config.midi_input)
            except MidiPortError as error:
                LOGGER.debug("%s", error)
                return
            LOGGER.info("opened MIDI input %s", self.feedback.port_name)
        changed = False
        for message in self.feedback.pending():
            if len(message) != 3 or message[0] & 0xF0 != 0xB0:
                continue
            status, number, value = message
            for name, button in self.config.buttons.items():
                if (
                    button.led_mode == "host"
                    and button.mode != "note"
                    and button.channel == (status & 0x0F) + 1
                    and button.number == number
                ):
                    enabled = value >= 64
                    self.mapping.set_toggle_state(name, enabled)
                    if button.led is not None:
                        changed |= self.lights.set(button.led, enabled)
                    LOGGER.debug("feedback %s -> %s", name, "on" if enabled else "off")
        if changed:
            device.write(self.lights.packet())

# in run(), im letzten finally nach self._close_midi()
            if self.feedback is not None:
                self.feedback.close()
                self.feedback = None

# in _connected_loop(), direkt vor packet = device.read(...)
            self._poll_feedback(device)

# in _update_light() die Abfrage "if led is None" ersetzen
        if led is None or button.led_mode == "host":
            return

# in _update_light(), in der exclusive-Schleife die if-Bedingung ersetzen
                if (
                    peer.led is not None
                    and peer.led_mode != "host"
                    and peer.led_group == button.led_group
                ):

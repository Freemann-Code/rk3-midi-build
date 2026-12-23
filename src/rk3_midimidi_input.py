"""LED feedback from the host: a polled python-rtmidi input."""

from __future__ import annotations

import rtmidi

from .midi_output import MidiPortError, resolve_port


class MidiInput:
    def __init__(self, port_query: str) -> None:
        self._input = rtmidi.MidiIn()
        index, self.port_name = resolve_port(port_query, list(self._input.get_ports()))
        try:
            self._input.open_port(index)
        except Exception as error:
            raise MidiPortError(
                f"could not open MIDI input {self.port_name!r}: {error}"
            ) from error

    def pending(self) -> list[list[int]]:
        messages = []
        while (item := self._input.get_message()) is not None:
            messages.append(item[0])
        return messages

    def close(self) -> None:
        self._input.close_port()

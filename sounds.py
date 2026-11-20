"""Tiny sound effects for the Snake game.

The WAVs in sounds/ were generated with only the standard library
(see scripts/make_sounds.py). Playback is best-effort: if the mixer
cannot start — some systems, some browser builds — the game simply
runs silently instead of crashing.
"""

import os

import pygame

_SOUNDS = ("eat", "gameover", "win")


class SoundManager:
    def __init__(self, volume=0.5):
        self.muted = False
        self._volume = volume
        self._clips = {}
        self._ready = False
        self._init_mixer()

    def _init_mixer(self):
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1)
        except pygame.error:
            return
        base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")
        for name in _SOUNDS:
            try:
                clip = pygame.mixer.Sound(os.path.join(base, f"{name}.wav"))
                clip.set_volume(self._volume)
                self._clips[name] = clip
            except (pygame.error, OSError):
                continue
        self._ready = True

    def play(self, name):
        if self.muted or not self._ready:
            return
        clip = self._clips.get(name)
        if clip is not None:
            try:
                clip.play()
            except pygame.error:
                pass

    def toggle(self):
        self.muted = not self.muted
        return self.muted

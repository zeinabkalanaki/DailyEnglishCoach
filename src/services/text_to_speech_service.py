"""Adapted from Dariush Tasdighi's edge-tts async examples."""
from __future__ import annotations

import asyncio
import re
from dataclasses import dataclass
from edge_tts import Communicate


@dataclass(frozen=True, slots=True)
class WordTiming:
    start: float
    end: float
    text: str
    char_start: int
    char_end: int


@dataclass(frozen=True, slots=True)
class SpeechResult:
    text: str
    audio: bytes
    words: tuple[WordTiming, ...]


class TextToSpeechService:
    @staticmethod
    async def synthesize_async(text: str, voice: str = 'en-GB-SoniaNeural') -> SpeechResult:
        text = text.strip()
        if not text:
            raise ValueError('Text cannot be empty.')
        communicate = Communicate(text=text, voice=voice, rate='-5%', pitch='+0Hz', volume='+0%', boundary='WordBoundary')
        audio = bytearray()
        words = []
        cursor = 0
        async for chunk in communicate.stream():
            if chunk['type'] == 'audio':
                audio.extend(chunk['data'])
            elif chunk['type'] == 'WordBoundary':
                word = chunk['text']
                # Match sequentially; never highlight a guessed location.
                match = re.search(re.escape(word), text[cursor:], re.IGNORECASE)
                if match is None:
                    continue
                left, right = cursor + match.start(), cursor + match.end()
                if any(c.isalnum() for c in text[cursor:left]):
                    continue
                start = chunk['offset'] / 10_000_000
                end = start + chunk['duration'] / 10_000_000
                words.append(WordTiming(start, end, word, left, right))
                cursor = right
        if not audio:
            raise RuntimeError('No audio received.')
        return SpeechResult(text, bytes(audio), tuple(words))

    @staticmethod
    def synthesize(text: str, voice: str = 'en-GB-SoniaNeural') -> SpeechResult:
        return asyncio.run(TextToSpeechService.synthesize_async(text, voice))

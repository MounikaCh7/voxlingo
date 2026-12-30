def map_speakers_to_segments(whisper_segments, speaker_segments, voice_mapping):

    mapped_segments = []

    for segment in whisper_segments:

        whisper_start = segment["start"]
        whisper_end = segment["end"]

        best_speaker = None
        maximum_overlap = 0

        for speaker_segment in speaker_segments:

            speaker_start = speaker_segment["start"]
            speaker_end = speaker_segment["end"]

            overlap = max(
                0,
                min(whisper_end, speaker_end)
                - max(whisper_start, speaker_start)
            )

            if overlap > maximum_overlap:
                maximum_overlap = overlap
                best_speaker = speaker_segment["speaker"]

        mapped_segment = segment.copy()
        mapped_segment["duration"] = (
        whisper_end - whisper_start)
                                   

        if best_speaker is not None:

            mapped_segment["speaker"] = best_speaker

            mapped_segment["voice_type"] = (
                voice_mapping[best_speaker]["voice_type"]
            )

            mapped_segment["tts_voice"] = (
                voice_mapping[best_speaker]["tts_voice"]
            )

        else:

            mapped_segment["speaker"] = None
            mapped_segment["voice_type"] = None
            mapped_segment["tts_voice"] = None

        mapped_segments.append(mapped_segment)

    return mapped_segments
from utils.validators import extract_youtube_id, validate_video_file


def test_extract_standard_youtube_url():
    assert extract_youtube_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_extract_short_youtube_url():
    assert extract_youtube_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_reject_invalid_youtube_url():
    assert extract_youtube_id("https://example.com/watch?v=dQw4w9WgXcQ") is None


def test_supported_video():
    assert validate_video_file("lecture.mp4", 1024)[0]


def test_reject_supported_video_size():
    assert not validate_video_file("lecture.mp4", 0)[0]

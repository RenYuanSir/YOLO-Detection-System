from unittest.mock import MagicMock
import numpy as np
from app.core.counter import ObjectCounter


def _make_mock_results(boxes_data, cls_data, track_ids=None):
    mock_results = MagicMock()
    mock_results.boxes = MagicMock()
    mock_results.boxes.xyxy.cpu.return_value.numpy.return_value = np.array(boxes_data)
    mock_results.boxes.cls.cpu.return_value.numpy.return_value = np.array(cls_data)
    if track_ids is not None:
        mock_results.boxes.id = MagicMock()
        mock_results.boxes.id.cpu.return_value.numpy.return_value = np.array(track_ids)
    else:
        mock_results.boxes.id = None
    return mock_results


def test_counter_update_with_tracking():
    counter = ObjectCounter({0: "ripe", 1: "green"})
    results = _make_mock_results([[10, 10, 50, 50]], [0], [1])

    counts = counter.update(results)
    assert counts == {"ripe": 1}
    assert counter.get_summary() == {"ripe": 1}


def test_counter_update_without_tracking():
    counter = ObjectCounter({0: "ripe"})
    results = _make_mock_results([[10, 10, 50, 50]], [0], None)

    counts = counter.update(results)
    assert counts == {"ripe": 1}
    assert counter.get_summary() == {"ripe": 1}


def test_counter_cleanup_missing_frames():
    counter = ObjectCounter({0: "ripe"})
    counter.max_frames_missing = 2

    # First appearance
    counter.update(_make_mock_results([[10, 10, 50, 50]], [0], [1]))
    assert counter.get_summary() == {"ripe": 1}

    # Missing for 1 frame
    counter.update(_make_mock_results([], [], []))
    assert 1 in counter.tracked_objects

    # Missing for 2 frames
    counter.update(_make_mock_results([], [], []))
    assert 1 not in counter.tracked_objects


def test_counter_reset():
    counter = ObjectCounter({0: "ripe"})
    counter.update(_make_mock_results([[10, 10, 50, 50]], [0], [1]))
    counter.reset()
    assert counter.tracked_objects == {}
    assert counter.classwise_counts == {}
    assert counter.get_summary() == {}

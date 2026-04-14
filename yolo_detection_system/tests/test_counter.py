from unittest.mock import MagicMock
import numpy as np
from app.core.counter import ObjectCounter


def test_counter_update_with_tracking():
    counter = ObjectCounter({0: "ripe", 1: "green"})

    mock_results = MagicMock()
    mock_results.boxes = MagicMock()
    mock_results.boxes.xyxy.cpu.return_value = MagicMock()
    mock_results.boxes.xyxy.cpu.return_value.numpy.return_value = np.array([[10, 10, 50, 50]])
    mock_results.boxes.cls.cpu.return_value = MagicMock()
    mock_results.boxes.cls.cpu.return_value.numpy.return_value = np.array([0])
    mock_results.boxes.id.cpu.return_value = MagicMock()
    mock_results.boxes.id.cpu.return_value.numpy.return_value = np.array([1])

    counts = counter.update(mock_results)
    assert counts == {"ripe": 1}
    assert counter.get_summary() == {"ripe": 1}


def test_counter_reset():
    counter = ObjectCounter({0: "ripe"})
    counter.reset()
    assert counter.tracked_objects == {}
    assert counter.get_summary() == {}

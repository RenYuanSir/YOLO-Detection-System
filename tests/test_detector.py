import sys
from pathlib import Path
from unittest.mock import MagicMock

sys.modules["torch"] = MagicMock()
sys.modules["ultralytics"] = MagicMock()

import numpy as np
from unittest.mock import patch

from app.core.detector import ObjectDetector

FAKE_MODEL = str(Path(__file__).parent.parent / "fake.pt")


@patch("app.core.detector.YOLO")
def test_detector_loads_model(mock_yolo):
    mock_model = MagicMock()
    mock_model.names = {"0": "person"}
    mock_yolo.return_value = mock_model

    det = ObjectDetector(model_path=FAKE_MODEL)
    assert det.class_names == {"0": "person"}
    mock_yolo.assert_called_once_with(FAKE_MODEL)


@patch("app.core.detector.YOLO")
def test_detector_detect_calls_track(mock_yolo):
    mock_model = MagicMock()
    mock_model.names = {"0": "person"}
    mock_result = MagicMock()
    mock_model.track.return_value = [mock_result]
    mock_yolo.return_value = mock_model

    det = ObjectDetector(model_path=FAKE_MODEL)
    frame = np.zeros((640, 640, 3), dtype=np.uint8)
    result = det.detect(frame)

    assert result is mock_result
    mock_model.track.assert_called_once()
    _, kwargs = mock_model.track.call_args
    assert kwargs.get("persist") is True
    assert kwargs.get("verbose") is False

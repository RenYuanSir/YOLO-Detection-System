import pytest
from unittest.mock import MagicMock, patch

import builtins
_real_import = builtins.__import__


@patch("builtins.__import__")
def test_detector_loads_model(mock_import):
    mock_torch = MagicMock()
    mock_torch.cuda.is_available.return_value = False
    mock_ultralytics = MagicMock()
    mock_model = MagicMock()
    mock_model.names = {"0": "person"}
    mock_ultralytics.YOLO.return_value = mock_model

    def side_effect(name, *args, **kwargs):
        if name == "torch":
            return mock_torch
        if name == "ultralytics":
            return mock_ultralytics
        return _real_import(name, *args, **kwargs)

    mock_import.side_effect = side_effect

    import sys
    if "app.core.detector" in sys.modules:
        del sys.modules["app.core.detector"]
    from app.core.detector import ObjectDetector

    det = ObjectDetector(model_path="fake.pt")
    assert det.class_names == {"0": "person"}
    mock_ultralytics.YOLO.assert_called_once_with("fake.pt")


@patch("builtins.__import__")
def test_detector_detect_calls_track(mock_import):
    mock_torch = MagicMock()
    mock_torch.cuda.is_available.return_value = False
    mock_ultralytics = MagicMock()
    mock_model = MagicMock()
    mock_model.names = {"0": "person"}
    mock_result = MagicMock()
    mock_model.track.return_value = [mock_result]
    mock_ultralytics.YOLO.return_value = mock_model

    def side_effect(name, *args, **kwargs):
        if name == "torch":
            return mock_torch
        if name == "ultralytics":
            return mock_ultralytics
        return _real_import(name, *args, **kwargs)

    mock_import.side_effect = side_effect

    import sys
    if "app.core.detector" in sys.modules:
        del sys.modules["app.core.detector"]
    from app.core.detector import ObjectDetector

    det = ObjectDetector(model_path="fake.pt")
    import numpy as np
    frame = np.zeros((640, 640, 3), dtype=np.uint8)
    result = det.detect(frame)

    assert result is mock_result
    mock_model.track.assert_called_once()
    _, kwargs = mock_model.track.call_args
    assert kwargs.get("persist") is True
    assert kwargs.get("verbose") is False

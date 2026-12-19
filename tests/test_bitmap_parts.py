from __future__ import annotations

import copy
import json
import os
import time

import cv2
import numpy as np
import pytest

from laser_aligner.project.image_edit import (
    default_edit,
    process_image,
    region_mask,
    subtract_pixel_mask,
    validate_edit,
)
from laser_aligner.project.path_geometry import native_path_bounds
from laser_aligner.project.raster_asset import read_raster_asset_payload

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def test_exclusions_preserve_holes_islands_and_exact_pixel_eligibility():
    gray = np.full((65, 101), 73, np.uint8)
    settings = default_edit("a" * 64, [101, 65])
    settings["regions"] = [
        {"operation": "subtract", "kind": "ellipse", "points": [[-.3, .3], [.3, -.3]], "radius": 0},
        {"operation": "restore", "kind": "brush", "points": [[0, 0]], "radius": .08},
    ]
    before = copy.deepcopy(settings)
    allowed = np.ones_like(gray, bool)
    for region in settings["regions"]:
        allowed[region_mask(region, gray.shape)] = region["operation"] != "subtract"
    mask = np.zeros_like(allowed)
    mask[1:-1, 1:-1] = True
    mask[2:-2, 2:-2] = False
    mask[31:34, 49:53] = True
    mask[0, 100] = True
    np.fill_diagonal(mask, True)
    edited = json.loads(json.dumps(subtract_pixel_mask(settings, mask)))
    validate_edit(edited)
    assert settings == before
    assert edited["regions"][:2] == before["regions"]
    assert all(region["operation"] == "subtract" for region in edited["regions"][2:])
    out, after = process_image(gray, {"image_edit": edited})
    assert np.array_equal(after, allowed & ~mask)
    assert np.array_equal(out, np.where(after, gray, 255))


def test_exclusions_reject_wrong_frame_and_over_budget_edits(monkeypatch):
    from laser_aligner.project import image_edit

    settings = default_edit("a" * 64, [7, 6])
    mask = np.zeros((6, 7), dtype=bool)
    mask[0, 1] = mask[5, 6] = True
    with pytest.raises(ValueError, match="match"):
        subtract_pixel_mask(settings, mask.T)
    monkeypatch.setattr(image_edit, "MAX_REGIONS", 1)
    with pytest.raises(ValueError, match="many|limit"):
        subtract_pixel_mask(settings, mask)
    assert not settings["regions"]


@pytest.fixture(scope="module")
def app():
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


@pytest.fixture
def artwork(tmp_path):
    gray = np.full((96, 128), 255, np.uint8)
    gray[10:85, 5:70] = 0
    gray[17:78, 12:63] = 255
    gray[25:45, 20:45] = 0
    gray[30:80, 90:120] = 0
    return gray, _payload(tmp_path, gray)


def _payload(tmp_path, pixels):
    path = tmp_path / "parts.png"
    path.write_bytes(cv2.imencode(".png", pixels)[1].tobytes())
    return read_raster_asset_payload(path)


def _apply(app, dialog):
    assert dialog.apply_button.isEnabled(), dialog.status.text()
    dialog.apply_button.click()
    deadline = time.monotonic() + 10
    while dialog._worker is not None and time.monotonic() < deadline:
        app.processEvents()
        time.sleep(.005)
    assert dialog.result() == dialog.DialogCode.Accepted, dialog.status.text()
    assert dialog.vector_outline is not None


def test_click_toggle_and_trace_ring_in_source_frame_preserving_inner_raster(app, artwork):
    from PySide6 import QtCore, QtTest

    from laser_aligner.desktop.bitmap_parts import BitmapPartsDialog

    gray, payload = artwork
    dialog = BitmapPartsDialog(payload, {}, 64, 48)
    dialog.resize(760, 480)
    dialog.show()
    app.processEvents()
    view = dialog.view
    start = view.transform().m11()
    view.zoom(1.25)
    assert view.transform().m11() > start
    view.fit()

    def toggle():
        QtTest.QTest.mouseClick(view.viewport(), QtCore.Qt.MouseButton.LeftButton,
                                pos=view.mapFromScene(7.5, 37.5))

    def color():
        return view.image.pixmap().toImage().pixelColor(7, 37).name()

    assert color() == "#0877bc"
    toggle()
    assert color() == "#079669"
    toggle()
    assert not dialog.selected.any()
    toggle()
    dialog.vector_button.click()
    assert color() == "#d45b0c"
    assert not dialog.selected.any()
    assert not dialog.vector[35, 30]
    dialog.toggle_connected(100, 35)
    assert not dialog.apply_button.isEnabled()
    dialog.accept()
    assert dialog._worker is None and dialog.vector_outline is None
    dialog.raster_button.click()
    _apply(app, dialog)
    assert not dialog.hide_source
    assert len(dialog.vector_outline.subpaths) == 2
    x0, y0, x1, y1 = native_path_bounds(dialog.vector_outline)
    assert (x0, y0, x1, y1) == pytest.approx((5 / 128 - .5, .5 - 85 / 96, 70 / 128 - .5, .5 - 10 / 96), abs=.01)
    out, allowed = process_image(gray, {"image_edit": dialog.settings})
    assert np.array_equal(~allowed, dialog.vector)
    assert out[35, 30] == out[35, 100] == 0
    assert out[37, 7] == 255


@pytest.mark.parametrize("tool", ["Rectangle", "Lasso"])
def test_drag_only_marks_inside_area_then_restore_reset_and_assign_all(app, artwork, tool):
    from PySide6 import QtCore, QtTest

    from laser_aligner.desktop.bitmap_parts import BitmapPartsDialog

    gray, payload = artwork
    dialog = BitmapPartsDialog(payload, {}, 64, 48)
    dialog.show()
    app.processEvents()
    next(button for button in dialog.tool_group.buttons() if button.text() == tool).click()
    view = dialog.view
    left = QtCore.Qt.MouseButton.LeftButton
    QtTest.QTest.mousePress(view.viewport(), left, pos=view.mapFromScene(84, 20))
    for point in [(108, 20), (108, 87)]:
        QtTest.QTest.mouseMove(view.viewport(), view.mapFromScene(*point))
    last = (84, 87) if tool == "Lasso" else (108, 87)
    QtTest.QTest.mouseRelease(view.viewport(), left, pos=view.mapFromScene(*last))
    assert dialog.selected[45, 100]
    assert not dialog.selected[45, 116] and not dialog.selected[45, 86]
    dialog.vector_button.click()
    assert dialog.vector[45, 100]
    dialog.select_all()
    dialog.raster_button.click()
    assert not dialog.vector.any()
    dialog.select_all()
    dialog.vector_button.click()
    dialog.reset_button.click()
    assert not dialog.selected.any() and not dialog.vector.any()
    dialog.select_all()
    dialog.vector_button.click()
    assert "hidden" in dialog.status.text()
    _apply(app, dialog)
    assert dialog.hide_source
    assert np.array_equal(process_image(gray, {"image_edit": dialog.settings})[1], gray == 255)


def test_changing_tolerance_never_hides_pale_unassigned_raster(app, artwork, tmp_path):
    from laser_aligner.desktop.bitmap_parts import BitmapPartsDialog

    gray, _ = artwork
    gray[gray == 0] = 240
    gray[30:80, 90:120] = 0
    dialog = BitmapPartsDialog(_payload(tmp_path, gray), {}, 64, 48)
    dialog.tolerance.setValue(0)
    dialog.toggle_connected(7, 37)
    dialog.raster_button.click()
    dialog.toggle_connected(100, 35)
    dialog.vector_button.click()
    dialog.tolerance.setValue(100)
    assert dialog.view.image.pixmap().toImage().pixelColor(7, 37).name() == "#f0f0f0"
    assert "hidden" not in dialog.status.text()
    _apply(app, dialog)
    assert not dialog.hide_source
    out, allowed = process_image(gray, {"image_edit": dialog.settings})
    assert allowed[37, 7] and out[37, 7] == 240


def test_uses_cleaned_inverted_pixels_alpha_and_existing_exclusions(app, tmp_path):
    from laser_aligner.desktop.bitmap_parts import BitmapPartsDialog

    rgba = np.full((48, 64, 4), 255, np.uint8)
    rgba[:, :, :3] = 240
    rgba[6:28, 5:35, :3] = 100
    rgba[12:16, 10:14, 3] = 0
    rgba[32:40, 42:53, :3] = 0
    payload = _payload(tmp_path, rgba)
    settings = default_edit(payload.identity.sha256, [64, 48])
    settings["invert"] = True
    settings["regions"].append(
        {"operation": "subtract", "kind": "rectangle", "points": [[-.16, .4], [.1, -.1]], "radius": 0}
    )
    geometry = {"image_edit": settings, "background_cleanup": {"enabled": True, "tolerance": 20}}
    original = copy.deepcopy(geometry)
    dialog = BitmapPartsDialog(payload, geometry, 32, 24)
    dialog.select_all()
    assert dialog.selected[8, 7]
    assert not dialog.selected[0, 0] and not dialog.selected[13, 11]
    assert not dialog.selected[10, 25] and not dialog.selected[36, 47]
    dialog.vector_button.click()
    _apply(app, dialog)
    assert geometry == original
    assert dialog.settings["invert"] and dialog.settings["regions"][0] == settings["regions"][0]
    assert dialog.hide_source


def test_cancel_worker_or_trace_error_leaves_original_unchanged(app, artwork, monkeypatch):
    from PySide6 import QtCore

    from laser_aligner.desktop.bitmap_parts import BitmapPartsDialog

    workers = []
    monkeypatch.setattr(QtCore.QThreadPool.globalInstance(), "start", workers.append)
    _, payload = artwork
    dialog = BitmapPartsDialog(payload, {}, 64, 48)
    dialog.select_all()
    dialog.vector_button.click()
    dialog.accept()
    workers[-1].signals.finished.emit(0, None, "Cannot trace")
    assert "Cannot trace" in dialog.status.text()
    assert dialog.controls.isEnabled() and dialog.apply_button.isEnabled()
    dialog.accept()
    dialog.reject()
    assert workers[-1].cancelled.is_set()
    workers[-1].signals.finished.emit(0, object(), None)
    assert dialog.vector_outline is None and not dialog.settings["regions"]
    assert dialog.result() == dialog.DialogCode.Rejected


def test_preview_matches_actual_outside_edges_including_nested_marks(app, artwork):
    from laser_aligner.desktop.bitmap_parts import BitmapPartsDialog

    _gray, payload = artwork
    dialog = BitmapPartsDialog(payload, {}, 64, 48)
    dialog.show()
    dialog.select_all()
    dialog.vector_button.click()
    dialog.outside_only.setChecked(True)
    dialog.preview_button.click()
    deadline = time.monotonic() + 15
    while dialog._worker is not None and time.monotonic() < deadline:
        app.processEvents()
        time.sleep(.005)
    assert dialog.view.outline.isVisible(), dialog.status.text()
    previous = dialog._preview
    assert len(previous.subpaths) == 3
    assert dialog.vector_outline is None
    dialog.outside_only.setChecked(False)
    assert dialog._preview is None and not dialog.view.outline.isVisible()
    dialog.outside_only.setChecked(True)
    _apply(app, dialog)
    assert dialog.vector_outline == previous

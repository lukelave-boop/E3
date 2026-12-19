# Desktop UI guide

## Choose and change options

Dropdowns have a separate arrow button. Number fields have visible up/down
steppers. Hover highlights an available control; a brighter outline identifies
keyboard focus. Selected tools and tabs have a filled highlight and border.
Disabled controls retain a quieter appearance. The **Panels** menu lists every
inspector, including tabs hidden by a narrow sidebar. Tab and Shift+Tab still navigate
controls, and keyboard operation retains the native Qt behavior.

The drawing rail shows names beside its icons. Capture, Generate and Preview
also show names. Existing menu commands and shortcuts remain available.

The Cuts panel labels its **Layer** and **Operation** selectors. **Add**, **Remove**,
**Up** and **Down** describe layer management. **Include in job** controls generated
output; **Show on canvas** controls workspace visibility. These settings retain
their existing behavior and do not start a job.

## Import artwork

Choose **File → Import…**, click **Import** on the File toolbar, or press
**Ctrl+I**. **Ctrl+Shift+I** opens the same file picker. It shows only files
with supported extensions. E3 picks the importer from the file extension.

| Artwork | Extensions |
| --- | --- |
| Raster image | `.png`, `.jpg`, `.jpeg`, `.bmp` |
| SVG | `.svg` |
| [LightBurn project](LIGHTBURN_IMPORT.md) | `.lbrn`, `.lbrn2` |
| [2-D laser G-code](GCODE_IMPORT.md) | `.gc`, `.gcode`, `.nc`, `.tap` |

Select a file, review the contents and warnings, then choose **Import** to
add it to the current project. Unsupported content blocks import. **Cancel**
leaves the project unchanged. To open an E3 project (`.e3laser`), choose
**File → Open project…**.

## Assign Raster and Vector parts

Select the imported artwork. In **Objects** or **Edit**, choose **Raster / Vector
parts…** or press **Ctrl+Shift+R**. Zoom with the wheel and drag with the middle
mouse button to pan. Green marks the selection, blue shows Raster and orange
shows Vector.

**PNG, JPEG and BMP** start as Raster. Choose one image at a time.

1. Click a connected mark, such as an ornament border. Click again to remove
   it from the selection. Use **Rectangle** or **Lasso** to pick several marks
   or part of a connected drawing. Lower **White tolerance** to pick pale marks.
2. Choose **Vector** to trace the edges of the selected marks. The traced pixels
   are excluded from raster engraving. To change your mind before applying,
   select those marks and choose **Raster**.
3. A thick border has an inside and an outside edge. Select **Outside edges
   only** for one outline around each mark. Select separate hanging-hole marks
   as well if you want to trace them. **Preview edges** shows the fitted paths.
   The box or lasso itself creates no path.
4. Choose **Apply**. The source file stays unchanged. The original image and
   vector move together. E3 hides the source if no nonwhite marks remain.

**SVG, LightBurn and 2-D laser G-code** expose individual contours in the
selected objects. Click a contour, Shift-click to toggle more, or drag a box
around whole contours. To keep the hole in a letter like O, assign its outer
and inner contours to Raster together. Open strokes require Vector. Use
**Closed only** to filter a selection before choosing Raster. Gray contours
stay on their existing layers. **Keep original** removes a pending assignment.

Use **Reset** to clear draft choices or **Cancel** to leave the project alone.
After **Apply**, review each new layer in **Cuts**. New layers start with
output off and power at 0%. Existing layers keep their settings. Check the
generated preview, including holes and separate operations. **Ctrl+Z** undoes
the whole assignment.

## Image editing

Open the engraving editor from the selected image's controls. Its workflow groups
image cleanup, outline editing and optional vector output. Named tools show the
available editing choices, with instructions for the selected tool. Preview and
accepted outline states remain separate; use the explicit preview acceptance
action before committing. **Apply to project** commits the draft as one project
edit; **Cancel** discards the draft. Original image bytes remain unchanged.

## Design references

- [Microsoft: combo boxes and list boxes](https://learn.microsoft.com/en-us/windows/apps/develop/ui/controls/combo-box): use visible alternatives for important choices and small sets; use labelled dropdowns for compact secondary choices.
- [Nielsen Norman Group: recognition rather than recall](https://www.nngroup.com/articles/recognition-and-recall/): keep useful options and context visible so users do not have to remember hidden tools.
- [Qt: stylesheet examples](https://doc.qt.io/qt-6/stylesheet-examples.html): custom combo boxes and spin boxes explicitly style their subcontrols and indicators.

These references informed E3's existing native Qt interface; no external
application assets, branding or controller behavior were copied. Offscreen
screenshots are UI evidence, not physical hardware qualification. Verification
and operator-test status are recorded in [CURRENT_STATE](../CURRENT_STATE.md).

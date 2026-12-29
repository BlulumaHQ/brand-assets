# Which Warm: calculation spec (written before app.html)

## Input
- Files ending .xmp, read in the browser only; never uploaded or changed. .lrtemplate, .dng and .cube are refused by name as not supported; any other extension is refused.
- Max 2,000,000 bytes per file; max 500 loaded presets (extra ones refused, listed).
- UTF-8, or UTF-16 with BOM; other bytes refused. Text containing "<!DOCTYPE" or "<!ENTITY" (any case) is refused before parsing. XML parser errors are refused.
- Settings are the properties of every rdf:Description directly under rdf:RDF. A property may be an attribute or a child element; both give the same result. The same property twice with different values is refused.
- A preset has crs:PresetType. Without it: tiff/exif/photoshop/xmpMM data present = "photo sidecar"; otherwise "not a preset". Both refused.

## Value canonical form
- Text is trimmed of space, tab, CR, LF.
- Plain decimal (optional + or -, digits with optional point, no exponent): drop +, leading zeros, trailing fraction zeros, and the point if nothing follows; -0 = 0. So "+10" = "10", "0.50" = "0.5". Exact string maths, no floats.
- true/false in any case = True/False.
- "a, b" (two decimals, one comma) = canonical a + ", " + canonical b (curve points).
- rdf:Seq and rdf:Bag: list, order matters. rdf:Alt: language -> text map (order does not matter). Structure (nested rdf:Description, parseType="Resource", or attributes): field map, order does not matter. Element with nothing inside = empty text. Nesting deeper than 30 refused.

## Ignored for grouping and differences (top level only)
crs:Name, ShortName, SortName, Group, UUID, Cluster, Description, Copyright, ContactInfo; xmp:CreateDate, ModifyDate, MetadataDate; photoshop:DateCreated. The same names nested inside Look or masks are compared. File name is ignored.
Everything else is compared, including Version, ProcessVersion, PresetType, Supports* and unrecognised fields.

## Groups and near pairs
- Same group: same set of compared fields, all canonical values equal.
- A missing field is never equal to 0 or empty.
- Difference count = number of top-level fields whose value differs or that only one side has. A curve or a whole mask list counts as 1.
- Near pair: two groups (first file of each) with 1, 2 or 3 differences. Exactly 3 is in, 4 is out, 0 is the same group.
- Order: groups by first loaded file; pairs by difference count, then load order.

- Group numbers are computed once, only for sets of two or more files; a single file is "single" in CSV and text.
- The text export lists the closest 200 near pairs and says how many are not listed; the screen lists 100.
- Display names: two different crs names never show the same name. Old-process names carry "(old process)"; an unknown name that would look like a named one carries its raw name.

## Side by side
Value shown is the file's own text (trimmed); lists and structures are written out. Difference = B - A only when both are plain decimals (exact, "+" on positive). Absent: "not written in this file", plus ": <reason>" when a mode in the same file may change it. Present with a reason: "value (<reason>)". The page never claims the photo's own value is left alone: nothing was checked inside Lightroom.

## Mode links (first matching rule wins; same text in rows, "Every setting", cards, CSV, text)
"On" means the value is True.
1. AutoTone: Exposure, Contrast, Highlights, Shadows, Whites, Blacks, Vibrance, Saturation (and 2012 forms), Brightness, HighlightRecovery, FillLight: "may be recalculated by Auto Tone". Same wording for AutoExposure (Exposure), AutoContrast, AutoBrightness, AutoShadows (Shadows, Blacks2012), AutoGrayscaleMix (GrayMixer*), AutoWhiteBalance (white balance fields). Applies whether or not the number is written.
2. WhiteBalance written: absent Temperature/Tint/offsets: "set by the white balance mode (As Shot|Auto)", "may be set by ..." for any other mode. Written number with a mode other than Custom: "the file also sets white balance mode X, which may override this number".
3. Absent WhiteBalance with a temperature or tint written: "may be changed by the temperature or tint written in this file". Temperature/offset and Tint/offset likewise.
4. Old/new pairs (Exposure, Contrast, Shadows, Clarity, ToneCurve and channels, ToneCurveName): the absent one is "may be set by <other> written in this file". An old one written alone: "old-process setting, may work differently on a newer photo".
5. ProcessVersion below 6.7: absent Exposure/Contrast/Highlights/Shadows/Whites/Blacks/Clarity 2012: "may be affected by the old process version in this file".
6. ConvertToGrayscale on (top level or in Look Parameters): Vibrance, Saturation, Hue/Saturation/Luminance adjustments, GrayMixer get "may ..." notes.
7. "May" notes also for: absent curve with ToneCurveName; absent curve name with a curve; absent LensProfile*/VignetteAmount with LensProfileEnable or LensProfileSetup; absent crop fields with HasCrop, CropEnable or crop values; written crop values with HasCrop False; absent CameraProfile/ConvertToGrayscale with Look; absent Look with CameraProfile.
Links without a source are worded "may". Sources (read 2026-12-29): As Shot "uses the camera's white balance settings" and Auto "calculates the white balance based on the image data", https://helpx.adobe.com/au/lightroom-classic/desktop/process-and-develop-photos/image-tone-color.html ; Auto settings edit Exposure, Contrast, Highlights, Shadows, Whites, Blacks, Saturation, Vibrance, https://helpx.adobe.com/uk/lightroom/mobile/adjust-light-and-color/apply-auto-settings.html ; process versions, https://helpx.adobe.com/lightroom/help/develop-module-options.html . No source was found for how a preset behaves across process versions.

## What each file writes
Every compared field present goes into one category by its name, even if its value is 0. Unlisted names go to "Not recognised" with the raw name.

## Cards and summary
- Exposure / white balance state is yes, may or no. yes: "File writes exposure" / "File writes white balance". may: "Exposure <reason>" (reason of the Exposure2012 row) or "White balance may be recalculated by Auto White Balance". no: nothing written; both no: "No exposure or white balance written in file".
- Summary counts yes; may is counted separately ("N more may change exposure").
- PresetType "Look" is a profile: labelled on its card, CSV and text; not counted in preset, set or exposure/white balance numbers; no near pair between a profile and a preset.

## Ignore list inside mask lists
CorrectionSyncID, CorrectionID, MaskSyncID, MaskID (nested only) do not count for groups or differences; they are still shown. Mask names, digests and the Look UUID are compared.

## Files, saving, export
- If Keep is ticked on a sample, loading files or clearing the samples asks first; Undo brings samples and ticks back.
- Same file name and identical full contents (labels included) = skipped as already loaded. Same name, different contents = kept, shown as "name (2)".
- Samples are never mixed with real files: the first real load or restore removes them.
- Confirm box: Cancel and Yes work from 350 ms after it opens. A pointer click on Yes within 40 px of the click that opened it is ignored for 1200 ms.
- If a save failed and another tab saved meanwhile, the next save applies only this tab's additions, removals and ticks on top of the newer list and says so. Over 500 combined: kept on screen, not written.
- Parsed settings (not the original file) are saved in localStorage. If saving fails they stay on screen and a warning says so.
- A broken save is not overwritten until the user discards it; it can be downloaded.
- CSV: every cell quoted; a cell starting (after spaces) with = + - @ or tab/CR gets a leading '. Keep ticks are the user's; nothing is deleted from disk.
- No calculation depends on dates; only export file names use today's local date, read at the moment of download.

## Sources for the file structure (read 2026-12-29)
- Namespace http://ns.adobe.com/camera-raw-settings/1.0/ ; ToneCurvePV2012 is a "Seq of points (Integer Integer)": https://exiv2.org/tags-xmp-crs.html
- Prefix crs: https://developer.adobe.com/xmp/docs/xmp-namespaces/crs/
- Simple properties may be written as attributes of rdf:Description instead of child elements: XMP Specification Part 1, https://www.thedigitalwalters.org/Data/DigitalGalen/Documents/External/XMP/XMPSpecificationPart1.pdf
- Name and Group are language alternatives, Look a struct, MaskGroupBasedCorrections a list of structs (seen in the crd section of https://exiftool.org/TagNames/XMP.html; the crs section itself was not reached).
- Point lists "0, 13" etc. in a posted file: https://community.adobe.com/questions-675/i-need-assistance-reading-metadata-from-file-related-to-tone-curve-958847
- Not verified against a real exported preset file: no complete file could be quoted from the pages read. crs:PresetType as the preset marker, and Cluster, come from the builder's prior knowledge; a posted preset summary at https://community.adobe.com/t5/lightroom-classic/unable-to-import-new-xmp-preset-into-lightroom-7-3/td-p/9880065 did not show PresetType. Test with real exports before launch.

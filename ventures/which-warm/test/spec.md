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

## Side by side
Value shown is the file's own text (trimmed); lists and structures are written out. Difference = B - A only when both are plain decimals (exact, "+" on positive). Absent: "not in this preset (your photo's own value is left alone)".

## What applying would touch
Every compared field present goes into one category by its name, even if its value is 0. Unlisted names go to "Not recognised" with the raw name.
- Replaces exposure: Exposure2012 or Exposure present, or AutoTone / AutoExposure = True.
- Replaces white balance: WhiteBalance, Temperature, Tint, IncrementalTemperature, IncrementalTint present, or AutoWhiteBalance = True.
- This reports file contents only, not what Lightroom will render.

## Files, saving, export
- Same file name and identical full contents (labels included) = skipped as already loaded. Same name, different contents = kept, shown as "name (2)".
- Samples are never mixed with real files: the first real load or restore removes them.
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

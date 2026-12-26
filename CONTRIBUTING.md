# Working on the stand

Please include the revision and part numbers in fit reports. English and Russian are both welcome. For a tight or loose joint, include the measured gap and where on the model you measured it. A photo of the contact surfaces and a note on print orientation help distinguish a CAD issue from a print defect.

For CAD changes, start from [B11](B11/README.md). Update the source as well as affected exports. Keep old part numbers stable so the bill of materials, CAD files and assembly steps stay in sync.

1. [Rebuild the affected files](docs/BUILD.md) and run `python3 tools/check.py`.
2. Document any change to assembly order, tolerances or compatibility with a printed revision.
3. Identify which checks ran in CAD and which were performed on printed parts. Use a secured dummy for load testing.

Keep printer credentials, support correspondence, raw machine commands and personal photos out of commits.

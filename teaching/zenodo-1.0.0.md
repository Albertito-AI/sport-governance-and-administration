# Cite and verify the teaching archive

[Teaching companion](../README.md) · [Zenodo record](https://zenodo.org/records/25232712) · [Reading guide](https://zenodo.org/records/25232712/files/A_Reading_Guide.pdf?download=1) · [Complete ZIP](https://zenodo.org/records/25232712/files/Sport_Governance_Teaching_Archive_1.0.0.zip?download=1)

**Teaching with this edition?** See the [corrections to the scoring rota and event readiness sheet](corrections-1.0.0.md). For the 2023 host selection exercise, the [World Rugby announcement](https://www.rugbyworldcup.com/en/news/294487/world-rugby-awards-rwc-2023-to-france) reports both rounds of voting.

## Which work should I cite?

**For an exercise** give Albert Tan Sin Hon, *Sport Governance and Administration: Cases, Simulations and Practitioner Tools* (Tan Sin Hon Albert, version 1.0.0, 15 December 2026), [10.5281/zenodo.25232712](https://doi.org/10.5281/zenodo.25232712), followed by the case code and the path inside the ZIP. For the hall booking, add W01, `companion/club/01-handover.md`. The version DOI fixes the files used in your class.

**For the textbook** give Albert Tan Sin Hon, *Sport Governance and Administration* (Tan Sin Hon Albert, corrected digital edition 1.1, 25 November 2026), [10.5281/zenodo.24531222](https://doi.org/10.5281/zenodo.24531222). PDF ISBN 9789819487318. The [book citation file](../CITATION.cff) continues to refer to this edition.

## What is in the deposit?

The ZIP contains 150 files from the [teaching collection](https://github.com/Albertito-AI/sport-governance-and-administration/tree/6996af3cbb3450e23eb2ca633a349e5e2e123dfb) and the [ten-minute extension to case 09](https://github.com/Albertito-AI/sport-governance-and-administration/blob/1f0752ef9332331ac28d1536f73728ae1e1c25ee/LEARNING.md) from a separate revision. The directory counts 35 cases across five booklets and 22 original cases. Case 09 counts once. Three hearings and 16 editable instruments are listed separately. The five booklets total 95 pages. Zenodo also offers them and the two-page guide individually. Each PDF is identical to its counterpart in the ZIP.

These are working materials for review. Albert Tan Sin Hon directed the project. OpenAI Codex assisted with research, drafting, design, programming and checks. The deposit records a version of the materials. Independent academic review and evidence of classroom outcomes remain open.

## Check the files before editing

1. Compare the SHA-256 value of your download with the matching line below. On Windows, use `Get-FileHash .\Sport_Governance_Teaching_Archive_1.0.0.zip -Algorithm SHA256`. On macOS use `shasum -a 256 Sport_Governance_Teaching_Archive_1.0.0.zip`. On Linux use `sha256sum Sport_Governance_Teaching_Archive_1.0.0.zip`.
2. Extract the ZIP into an empty folder. In that folder, run `python3 -I -B verify.py` or `py -3 -I -B verify.py` on Windows. The expected result is 155 matching SHA-256 checks and 151 matching Git file identifiers. The checksum list omits itself. The program flags extra or modified files, including your own saved answers.
3. To trace a source, open `MANIFEST.csv` and follow the link for its path. The manifest identifies the original commit and Git file object. The checks compare file contents. They cannot determine priority, evaluate the teaching or guarantee that external websites still say the same thing.

### SHA-256 values for the seven files published on 15 December 2026

```text
437b3d69fe007923c631454f9688a8d13f8b4a3a80f1c990658fa56039d093b2  A_Reading_Guide.pdf
cf92be5926cdc2176c319b0886a3f1fc689d08fbe3a5310123cdbf5a74bc18ec  Club_Committee_Workbook.pdf
d6abbe1e712cceb630153485d32b71938403d8ac4e789f9ca7684ea5eb4dc7c4  International_Sports_Governance.pdf
9f54ba4d6c75ea76243e9eb67b2d5314e5e2699e4649216de710bfaeaced76c3  Meridian_Games_Seminars.pdf
03fa0b496b493bdfed022c19a12c8027bd0969d36c4b69392e14d250cb2d7e16  Sport_Governance_Decision_Room.pdf
e101053deee6bf2cd3d4a8b27ef5c80389aac18c4662de416ac707eb98e34cb8  Sport_Governance_Teaching_Archive_1.0.0.zip
6389a54b069c7cbe1dbf87c0955f9c8f886480c378f51612d2d1869f417c2d9e  Sports_Ethics_Academy.pdf
```

## Permissions

© 2026 Albert Tan. All rights reserved. The materials are free to read. You may download a reading copy and fill in the practitioner instruments for your own use. Statutory exceptions and third-party rights are unaffected. See the [rights notice](../RIGHTS.md) for other uses.

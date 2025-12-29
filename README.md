# NY QSO Party County Line Detector

A Python tool to detect and analyze county line operation in New York QSO Party Cabrillo logs.

## Overview

County line operation is a special operating technique in the NY QSO Party where stations operate from the boundary between two counties, alternating the transmitted county with each QSO (e.g., Suffolk-Nassau-Suffolk-Nassau...). This tool automatically detects these periods by analyzing the alternating pattern in the TX QTH field of Cabrillo logs.

## Features

- Detects multiple county line periods within a single log
- Handles real-world logging variations (occasional repeated counties)
- Provides detailed analysis with timestamps and QSO counts
- Supports both detailed and brief output formats
- Command-line interface with configurable detection parameters
- No external dependencies - pure Python 3.6+

## Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/nyqp-county-line-detector.git
cd nyqp-county-line-detector

# Make executable (optional)
chmod +x county_line_cli.py
```

## Usage

### Basic Usage

```bash
# Analyze a log and display results
python county_line_cli.py your_log.log

# Save analysis to file
python county_line_cli.py your_log.log --output analysis.txt

# Brief summary format
python county_line_cli.py your_log.log --brief
```

### Advanced Options

```bash
# Adjust detection sensitivity
# - min-alt: minimum alternations required (default: 3)
# - tolerance: max consecutive same-county QSOs allowed (default: 2)
python county_line_cli.py your_log.log --min-alt 5 --tolerance 3

# Show TX QTH sequences in output
python county_line_cli.py your_log.log --show-sequences

# Quiet mode (suppress progress messages)
python county_line_cli.py your_log.log --quiet
```

### Command-Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `logfile` | Path to Cabrillo log file | Required |
| `-o, --output` | Output file path | stdout |
| `--min-alt` | Minimum alternations to confirm county line | 3 |
| `--tolerance` | Max consecutive same-county QSOs allowed | 2 |
| `--brief` | Brief summary format | False |
| `--show-sequences` | Show TX QTH sequences | False |
| `--quiet` | Suppress progress messages | False |

## Example Output

### Brief Format
```
County Line Analysis: N2CU
Total QSOs: 1596
County Line Periods: 6

  1. 14:00-14:59: CHA/CAT (200 QSOs)
  2. 15:57-17:10: WYO/ERI (278 QSOs)
  3. 18:06-19:35: ALL/LIV (336 QSOs)
  4. 20:33-21:50: ONT/STE (324 QSOs)
  5. 23:00-00:07: GEN/MON (296 QSOs)
  6. 01:08-01:58: ORL/NIA (162 QSOs)
```

### Detailed Format
```
================================================================================
COUNTY LINE OPERATION ANALYSIS - N2CU
================================================================================

Total QSOs in log: 1596
County line periods detected: 6

--------------------------------------------------------------------------------
Period   Start Time         End Time           Counties   QSOs   Alt  
--------------------------------------------------------------------------------
1        2025-10-18 14:00   2025-10-18 14:59   CHA/CAT    200    198  
2        2025-10-18 15:57   2025-10-18 17:10   WYO/ERI    278    276  
...
```

## How It Works

The detector uses the following algorithm:

1. **Pattern Recognition**: Scans through QSO records looking for A-B-A alternating patterns in the TX QTH field
2. **Pattern Tracing**: Once found, traces the extent of the alternation forward through the log
3. **Tolerance Handling**: Allows for short-term deviations (e.g., A-B-B-A) up to the configured tolerance
4. **Period Detection**: Identifies the start and end of each county line period
5. **Multiple Periods**: Continues scanning to find all county line periods in the log

### Detection Parameters

- **min_alternations**: Minimum number of A→B transitions required to confirm county line operation (default: 3, which requires at least A-B-A-B pattern)
- **max_consecutive_same**: Maximum number of consecutive same-county QSOs allowed before considering the pattern broken (default: 2, allows for A-B-B-A type variations)

## Cabrillo Log Format

The tool expects standard Cabrillo format QSO lines:
```
QSO: freq mode date time call rst tx_qth other_call rst rx_qth
```

Example:
```
QSO: 14037 CW 2023-10-21 1400 N2CU 599 CHA W1ABC 599 MA
```

The TX QTH field (county being transmitted) is extracted and analyzed for alternating patterns.

## Requirements

- Python 3.6 or higher
- No external dependencies

## Use Cases

### Contest Log Analysis
- Verify county line operation claims
- Generate statistics for log checking
- Identify periods of county line vs. single county operation

### Animation & Visualization
- The detection output can be used to drive real-time contest animations
- Time-based lookups for "was the station on a county line at time T?"
- County pair information for map overlays

### Research & Statistics
- Analyze county line operation effectiveness
- Study QSO rates during county line operation
- Compare different county line locations

## Development

### Project Structure
```
nyqp-county-line-detector/
├── county_line_cli.py    # Main CLI application
├── README.md             # This file
├── LICENSE               # License file
└── examples/             # Example logs (if included)
```

### Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

[Choose your license - MIT, GPL, etc.]

## Author

Mike Gilmer (N2MG)

## Acknowledgments

- NY QSO Party (https://nyqp.org)
- Cabrillo log format specification

## Version History

- **1.0.0** (2025-12-29)
  - Initial release
  - Support for detecting multiple county line periods
  - Command-line interface
  - Brief and detailed output formats
  - Configurable detection parameters

# Quick Start Guide

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/nyqp-county-line-detector.git
cd nyqp-county-line-detector
```

## Basic Usage

```bash
# Analyze a log
python county_line_cli.py your_log.log

# Brief output
python county_line_cli.py your_log.log --brief

# Save to file
python county_line_cli.py your_log.log -o analysis.txt
```

## Examples

### Example 1: Basic Analysis
```bash
$ python county_line_cli.py n2cu.log --brief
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

### Example 2: Mobile Operation (No County Line)
```bash
$ python county_line_cli.py n2mg.log --brief
County Line Analysis: N2MG
Total QSOs: 1156
County Line Periods: 0
```

### Example 3: Detailed Analysis
```bash
python county_line_cli.py n2cu.log --output detailed_analysis.txt
```

## Getting Help

```bash
python county_line_cli.py --help
```

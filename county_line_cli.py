#!/usr/bin/env python3
"""
County Line Detector for NY QSO Party Cabrillo Logs

Usage:
    python county_line_cli.py <logfile> [options]

Examples:
    python county_line_cli.py n2cu.log
    python county_line_cli.py n2cu.log --output analysis.txt
    python county_line_cli.py n2cu.log --min-alt 5 --tolerance 3
"""

from typing import List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
import sys
import argparse


@dataclass
class QSORecord:
    """Represents a single QSO from a Cabrillo log"""
    timestamp: datetime
    freq: str
    mode: str
    call: str
    tx_qth: str  # The county being transmitted (3-letter abbrev, uppercase)
    rx_qth: str  # The county received from other station
    line_number: int  # Original line number in log


@dataclass
class CountyLinePeriod:
    """Represents a period of county line operation"""
    start_time: datetime
    end_time: datetime
    county_a: str
    county_b: str
    start_idx: int
    end_idx: int
    qso_count: int
    alternations: int


class CabrilloParser:
    """Parse Cabrillo format QSO lines"""
    
    @staticmethod
    def parse_qso_line(line: str, line_number: int) -> Optional[QSORecord]:
        """
        Parse a Cabrillo QSO line
        Format: QSO: freq mode date time call rst tx_qth other_call rst rx_qth
        """
        if not line.startswith('QSO:'):
            return None
        
        parts = line.split()
        if len(parts) < 11:
            return None
        
        try:
            freq = parts[1]
            mode = parts[2]
            date_str = parts[3]  # YYYY-MM-DD
            time_str = parts[4]  # HHMM
            call = parts[5]
            # parts[6] is RST (599)
            tx_qth = parts[7]
            # parts[8] is other call
            # parts[9] is other RST
            rx_qth = parts[10]
            
            # Parse datetime
            timestamp = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H%M")
            
            return QSORecord(
                timestamp=timestamp,
                freq=freq,
                mode=mode,
                call=call,
                tx_qth=tx_qth,
                rx_qth=rx_qth,
                line_number=line_number
            )
        except (ValueError, IndexError) as e:
            print(f"Warning: Could not parse line {line_number}: {e}", file=sys.stderr)
            return None
    
    @staticmethod
    def parse_log_file(filepath: str) -> List[QSORecord]:
        """Parse entire Cabrillo log file and return list of QSO records"""
        qsos = []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    qso = CabrilloParser.parse_qso_line(line.strip(), line_num)
                    if qso:
                        qsos.append(qso)
        except FileNotFoundError:
            print(f"Error: File '{filepath}' not found", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            print(f"Error reading file: {e}", file=sys.stderr)
            sys.exit(1)
        
        return qsos
    
    @staticmethod
    def get_callsign(filepath: str) -> str:
        """Extract callsign from Cabrillo header"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.startswith('CALLSIGN:'):
                        return line.split(':')[1].strip()
        except:
            pass
        return "UNKNOWN"


class CountyLineDetector:
    """
    Detects county line operation periods from QSO records based on 
    alternating TX QTH pattern (A-B-A-B...)
    """
    
    def __init__(self, 
                 min_alternations: int = 3,
                 max_consecutive_same: int = 2):
        """
        Args:
            min_alternations: Minimum A-B transitions to confirm county line
            max_consecutive_same: Max allowed consecutive same-county QSOs 
                                 before pattern is considered broken
        """
        self.min_alternations = min_alternations
        self.max_consecutive_same = max_consecutive_same
    
    def find_county_line_periods(self, qsos: List[QSORecord]) -> List[CountyLinePeriod]:
        """
        Finds all county line operation periods in the log
        """
        if len(qsos) < self.min_alternations + 1:
            return []
        
        periods = []
        i = 0
        
        while i < len(qsos) - self.min_alternations:
            period = self._detect_period_from(qsos, i)
            
            if period:
                periods.append(period)
                i = period.end_idx + 1
            else:
                i += 1
        
        return periods
    
    def _detect_period_from(self, qsos: List[QSORecord], 
                           start_idx: int) -> Optional[CountyLinePeriod]:
        """
        Attempts to detect a county line period starting at start_idx
        """
        if start_idx + self.min_alternations >= len(qsos):
            return None
        
        scan_window = min(start_idx + 10, len(qsos))
        county_pair = self._find_alternating_pair(qsos[start_idx:scan_window])
        
        if not county_pair:
            return None
        
        county_a, county_b = county_pair
        
        end_idx, alternations = self._trace_pattern(
            qsos, start_idx, county_a, county_b
        )
        
        if alternations >= self.min_alternations:
            return CountyLinePeriod(
                start_time=qsos[start_idx].timestamp,
                end_time=qsos[end_idx].timestamp,
                county_a=county_a,
                county_b=county_b,
                start_idx=start_idx,
                end_idx=end_idx,
                qso_count=end_idx - start_idx + 1,
                alternations=alternations
            )
        
        return None
    
    def _find_alternating_pair(self, qsos: List[QSORecord]) -> Optional[Tuple[str, str]]:
        """Scans for two counties that alternate"""
        for i in range(len(qsos) - 2):
            a = qsos[i].tx_qth
            b = qsos[i + 1].tx_qth
            
            if a == b:
                continue
            
            if i + 2 < len(qsos) and qsos[i + 2].tx_qth == a:
                return (a, b)
        
        return None
    
    def _trace_pattern(self, qsos: List[QSORecord], 
                      start_idx: int,
                      county_a: str, 
                      county_b: str) -> Tuple[int, int]:
        """Traces the extent of alternating pattern"""
        expected = qsos[start_idx].tx_qth
        if expected not in (county_a, county_b):
            return (start_idx, 0)
        
        alternations = 0
        consecutive_same = 0
        last_valid_idx = start_idx
        
        for i in range(start_idx, len(qsos)):
            current = qsos[i].tx_qth
            
            if current not in (county_a, county_b):
                break
            
            if current == expected:
                consecutive_same = 0
                last_valid_idx = i
                expected = county_b if expected == county_a else county_a
                alternations += 1
            else:
                consecutive_same += 1
                last_valid_idx = i
                
                if consecutive_same > self.max_consecutive_same:
                    last_valid_idx = i - consecutive_same
                    break
        
        return (last_valid_idx, alternations)


class ReportFormatter:
    """Formats output reports in various formats"""
    
    @staticmethod
    def format_text_report(qsos: List[QSORecord], 
                          periods: List[CountyLinePeriod],
                          callsign: str = "",
                          show_sequences: bool = False) -> str:
        """
        Formats a text report of county line periods
        """
        lines = []
        lines.append("=" * 80)
        lines.append(f"COUNTY LINE OPERATION ANALYSIS - {callsign}")
        lines.append("=" * 80)
        lines.append("")
        lines.append(f"Total QSOs in log: {len(qsos)}")
        lines.append(f"County line periods detected: {len(periods)}")
        lines.append("")
        
        if not periods:
            lines.append("No county line operation detected in this log.")
            return "\n".join(lines)
        
        lines.append("-" * 80)
        lines.append(f"{'Period':<8} {'Start Time':<18} {'End Time':<18} {'Counties':<10} {'QSOs':<6} {'Alt':<5}")
        lines.append("-" * 80)
        
        for idx, period in enumerate(periods, 1):
            start_str = period.start_time.strftime("%Y-%m-%d %H:%M")
            end_str = period.end_time.strftime("%Y-%m-%d %H:%M")
            counties = f"{period.county_a}/{period.county_b}"
            
            lines.append(f"{idx:<8} {start_str:<18} {end_str:<18} {counties:<10} "
                        f"{period.qso_count:<6} {period.alternations:<5}")
        
        lines.append("-" * 80)
        lines.append("")
        
        # Detailed breakdown
        lines.append("DETAILED BREAKDOWN:")
        lines.append("")
        
        for idx, period in enumerate(periods, 1):
            lines.append(f"Period {idx}: {period.county_a}/{period.county_b}")
            lines.append(f"  Start: {period.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
            lines.append(f"  End:   {period.end_time.strftime('%Y-%m-%d %H:%M:%S')}")
            duration_min = (period.end_time - period.start_time).total_seconds() / 60
            lines.append(f"  Duration: {duration_min:.1f} minutes")
            lines.append(f"  QSOs: {period.qso_count}")
            lines.append(f"  Alternations: {period.alternations}")
            lines.append(f"  QSO indices: {period.start_idx} to {period.end_idx}")
            
            if show_sequences:
                # Show TX QTH sequence for this period
                tx_sequence = [qsos[i].tx_qth for i in range(period.start_idx, 
                                                              min(period.end_idx + 1, len(qsos)))]
                # Truncate very long sequences
                if len(tx_sequence) > 50:
                    display_seq = tx_sequence[:25] + ['...'] + tx_sequence[-25:]
                    lines.append(f"  TX Sequence (truncated): {'-'.join(display_seq)}")
                else:
                    lines.append(f"  TX Sequence: {'-'.join(tx_sequence)}")
            lines.append("")
        
        lines.append("=" * 80)
        
        return "\n".join(lines)
    
    @staticmethod
    def format_summary_report(qsos: List[QSORecord],
                            periods: List[CountyLinePeriod],
                            callsign: str = "") -> str:
        """Brief summary format"""
        lines = []
        lines.append(f"County Line Analysis: {callsign}")
        lines.append(f"Total QSOs: {len(qsos)}")
        lines.append(f"County Line Periods: {len(periods)}")
        
        if periods:
            lines.append("")
            for idx, period in enumerate(periods, 1):
                start = period.start_time.strftime("%H:%M")
                end = period.end_time.strftime("%H:%M")
                lines.append(f"  {idx}. {start}-{end}: {period.county_a}/{period.county_b} "
                           f"({period.qso_count} QSOs)")
        
        return "\n".join(lines)


def main():
    """Main CLI interface"""
    parser = argparse.ArgumentParser(
        description='Detect county line operation in NY QSO Party Cabrillo logs',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s n2cu.log
  %(prog)s n2cu.log --output analysis.txt
  %(prog)s n2cu.log --min-alt 5 --tolerance 3
  %(prog)s n2cu.log --brief
  %(prog)s n2cu.log --show-sequences
        """
    )
    
    parser.add_argument('logfile', 
                       help='Path to Cabrillo log file')
    parser.add_argument('-o', '--output',
                       help='Output file (default: stdout)')
    parser.add_argument('--min-alt', type=int, default=3,
                       help='Minimum alternations to confirm county line (default: 3)')
    parser.add_argument('--tolerance', type=int, default=2,
                       help='Max consecutive same-county QSOs allowed (default: 2)')
    parser.add_argument('--brief', action='store_true',
                       help='Brief summary format instead of detailed report')
    parser.add_argument('--show-sequences', action='store_true',
                       help='Show TX QTH sequences in detailed report')
    parser.add_argument('--quiet', action='store_true',
                       help='Suppress progress messages')
    
    args = parser.parse_args()
    
    # Parse the log
    if not args.quiet:
        print(f"Reading Cabrillo log: {args.logfile}", file=sys.stderr)
    
    qsos = CabrilloParser.parse_log_file(args.logfile)
    callsign = CabrilloParser.get_callsign(args.logfile)
    
    if not args.quiet:
        print(f"Parsed {len(qsos)} QSOs from {callsign}", file=sys.stderr)
    
    if not qsos:
        print("Error: No QSOs found in log file!", file=sys.stderr)
        sys.exit(1)
    
    # Analyze for county line operation
    if not args.quiet:
        print("Analyzing for county line operation...", file=sys.stderr)
    
    detector = CountyLineDetector(
        min_alternations=args.min_alt,
        max_consecutive_same=args.tolerance
    )
    periods = detector.find_county_line_periods(qsos)
    
    if not args.quiet:
        print(f"Found {len(periods)} county line period(s)", file=sys.stderr)
        print("", file=sys.stderr)
    
    # Generate report
    if args.brief:
        report = ReportFormatter.format_summary_report(qsos, periods, callsign)
    else:
        report = ReportFormatter.format_text_report(
            qsos, periods, callsign, show_sequences=args.show_sequences
        )
    
    # Output report
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(report)
        if not args.quiet:
            print(f"Report written to: {args.output}", file=sys.stderr)
    else:
        print(report)


if __name__ == "__main__":
    main()

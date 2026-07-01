from __future__ import annotations

from .processor import OrderProcessor

def main() -> None:
    processor = OrderProcessor()
    processor.process_data_file("tests/sample_data.txt")
    processor.generate_report()
    return

if __name__ == "__main__":
    main()

"""동봉 자료 목록. 누락 점검에 쓴다."""

FILES = [
    'books/C010.csv',
    'books/C011.csv',
    'books/C013.csv',
    'books/C014.csv',
    'books/C018.csv',
    'books/C019_equity.csv',
    'books/C020.csv',
    'books/C021.csv',
    'books/C022.csv',
    'btc_difficulty.csv',
    'cash_DTB3.csv',
    'r0131_daily.csv',
    'sleeve_positions_1y.csv',
    'spot_btcusd_coinbase_1d.csv',
    'spot_btcusdt_binance_1d.csv',
    'spot_ethusdt_binance_1d.csv',
    'um/fr/BTCUSDT.csv',
    'um/kl/BTCUSDT.csv',
]


def missing(root):
    """root 아래에서 없는 파일의 상대경로 목록. 순서는 FILES 순서."""
    from pathlib import Path
    root = Path(root)
    return [rel for rel in FILES if not (root / Path(rel)).is_file()]

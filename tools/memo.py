import sys
from collections import deque
from datetime import date
from html import escape
from os import SEEK_END
from pathlib import Path


def update_recent_memos(path):
    page = path.with_name("index.html")
    if page.is_symlink() or not page.is_file():
        return

    html = page.read_text(encoding="utf-8")
    before, start, rest = html.partition('<ol id="recent-memos">')
    _, end, after = rest.partition("</ol>")
    if not start or not end:
        return

    with path.open(encoding="utf-8") as memo:
        lines = deque((line.rstrip("\n") for line in memo if line.strip()), maxlen=3)
    items = "\n".join(f"        <li>{escape(line.removeprefix('- '))}</li>" for line in lines)
    page.write_text(f"{before}{start}\n{items}\n      {end}{after}", encoding="utf-8")


def main():
    text = " ".join(sys.argv[1:])
    if not text.strip() or text.splitlines() != [text]:
        sys.exit("メモを一行で指定してください。例：python3 tools/memo.py \"今日のメモ\"")

    path = Path(__file__).resolve().parent.parent / "memo.md"
    line = f"- {date.today().isoformat()} {text}\n"
    with path.open("a+b") as memo:
        # 末尾に改行がない場合も、前の行とつながらないようにする。
        if memo.seek(0, SEEK_END):
            memo.seek(-1, SEEK_END)
            if memo.read(1) != b"\n":
                line = "\n" + line
        memo.write(line.encode("utf-8"))

    try:
        update_recent_memos(path)
    except (OSError, UnicodeError) as error:
        print(f"メモは保存しましたが、頁を更新できませんでした。{error}", file=sys.stderr)


if __name__ == "__main__":
    main()

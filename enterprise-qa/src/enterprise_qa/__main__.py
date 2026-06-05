from __future__ import annotations

import argparse
import sys

from enterprise_qa.engine import answer
from enterprise_qa.session import reset_session


def main() -> int:
    parser = argparse.ArgumentParser(description="企业智能问答助手")
    parser.add_argument("question", nargs="?", help="自然语言问题")
    parser.add_argument("--verbose", "-v", action="store_true", help="输出 audit log")
    parser.add_argument("--reset-session", action="store_true", help="重置多轮对话上下文")
    args = parser.parse_args()

    if args.reset_session:
        reset_session()

    if not args.question:
        parser.print_help()
        return 1

    result = answer(args.question, verbose=args.verbose)
    print(result.full_text)
    return 1 if result.blocked else 0


if __name__ == "__main__":
    sys.exit(main())

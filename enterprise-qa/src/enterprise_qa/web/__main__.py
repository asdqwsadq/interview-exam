from __future__ import annotations

import argparse

import uvicorn

from enterprise_qa.web.app import create_app


def main() -> None:
    parser = argparse.ArgumentParser(description="企业智能问答 Web 界面")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--reload", action="store_true")
    args = parser.parse_args()

    uvicorn.run(
        "enterprise_qa.web.app:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        factory=False,
    )


if __name__ == "__main__":
    main()

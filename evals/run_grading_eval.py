"""Eval đơn giản cho prompt chấm điểm (Bước 8).

Chạy mỗi câu trả lời mẫu N lần với LLM THẬT, so điểm với `expected_score` và đo độ dao động.
Lệnh: LLM_PROVIDER=anthropic uv run python -m evals.run_grading_eval
Lưu ý: script này gọi API thật nên tốn tiền. Bắt đầu với N nhỏ.

TODO(Bước 8):
1. Đọc evals/golden_answers.jsonl.
2. Với mỗi dòng, gọi `grade_answer` N=3 lần (chạy song song bằng asyncio.gather).
3. In ra: điểm trung bình, độ lệch so với expected_score, max - min giữa các lần chấm.
4. Tổng kết: % câu lệch không quá 1 điểm, % câu chấm ổn định (max - min <= 1).
"""

import asyncio


async def main() -> None:
    raise NotImplementedError("Bước 8: viết eval chấm điểm")


if __name__ == "__main__":
    asyncio.run(main())

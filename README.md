# AI Interview Coach (MVP)

Web ôn luyện phỏng vấn kỹ thuật bằng LLM: tạo buổi phỏng vấn, LLM hỏi từng câu, chấm điểm theo rubric và trả báo cáo cuối buổi.

Đây là **repo khung để học**. Phần hạ tầng (FastAPI, DB, JWT, lớp gọi LLM, test, Docker, CI) đã chạy được. Phần cốt lõi (prompt, sinh câu hỏi, chấm điểm, báo cáo, eval) để trống kèm `TODO(Bước N)` cho bạn tự code theo lộ trình bên dưới.

## Stack

| Phần | Công nghệ |
|---|---|
| API | FastAPI (async), Pydantic v2 |
| DB | PostgreSQL, SQLAlchemy 2.0 async, Alembic |
| Auth | JWT (PyJWT), mật khẩu băm Argon2 (pwdlib) |
| LLM | Claude qua Anthropic SDK, structured output bằng Pydantic |
| Chất lượng | pytest (LLM được mock), mypy `--strict`, ruff |
| Deploy | Docker, Docker Compose, GitHub Actions, Render hoặc Fly.io |

## Cấu trúc thư mục

```
app/
  main.py              # tạo FastAPI app, gắn router
  core/config.py       # đọc biến môi trường (.env)
  core/security.py     # băm mật khẩu, tạo/giải mã JWT        [xong, đọc để học]
  db/models.py         # bảng users, interview_sessions, questions, answers
  db/session.py        # engine + session async
  api/deps.py          # dependency: DB, user hiện tại, LLM
  api/auth.py          # /auth/register, /auth/login, /auth/me  [xong, dùng làm mẫu]
  api/sessions.py      # /sessions, /sessions/{id}/answers, /sessions/{id}/report [đã nối sẵn]
  schemas/             # Pydantic: request/response và output của LLM
  llm/base.py          # interface LLMClient (Protocol)
  llm/anthropic_client.py  # gọi Claude thật                  [xong phần cơ bản]
  llm/fake.py          # LLM giả cho test và dev offline
  llm/prompts.py       # prompt người hỏi + người chấm         [TODO Bước 3, 4]
  services/interview.py    # logic cốt lõi                     [TODO Bước 3, 4, 5]
alembic/               # migration
evals/                 # golden answers + script eval          [TODO Bước 8]
tests/                 # test; test có @skip là đặc tả cho phần bạn sẽ code
```

Luồng một request: `api/` nhận HTTP, kiểm tra JWT, gọi `services/`. `services/` gọi `LLMClient` và trả dữ liệu, không biết gì về HTTP. Nhờ tách như vậy, test service chỉ cần `FakeLLM`.

## Bước 0: Chạy được trên máy

Cần cài [uv](https://docs.astral.sh/uv/) và Docker.

```bash
cp .env.example .env
uv sync                                 # cài thư viện vào .venv
docker compose up -d db                 # chỉ bật Postgres
uv run alembic upgrade head             # tạo bảng
uv run uvicorn app.main:app --reload    # chạy API
```

Mở http://localhost:8000/docs, thử `POST /auth/register`, rồi bấm **Authorize** để đăng nhập. `POST /sessions` sẽ trả **501 "Chưa làm: Bước 3"**. Đó là điểm bắt đầu của bạn.

Kiểm tra chất lượng (CI cũng chạy đúng 3 lệnh này):

```bash
uv run ruff check . && uv run ruff format --check .
uv run mypy app tests evals
uv run pytest
```

Hoặc chạy cả app trong Docker: `docker compose up --build`.

## Lộ trình

Mỗi bước nhỏ, có test làm đích. Làm xong bước nào thì xoá `@pytest.mark.skip` của bước đó và cho test xanh rồi mới sang bước tiếp.

### MVP

**Bước 1: Đọc hiểu code (nửa ngày).** Đọc `core/security.py`, `api/auth.py`, `api/deps.py`, `db/models.py`. Trả lời được các câu: JWT chứa gì? `Depends` hoạt động thế nào? Vì sao `Mapped[...]` giúp mypy? Vì sao test không cần Postgres?

**Bước 2: Gọi Claude lần đầu (nửa ngày).** Đăng nhập bằng `ant auth login` (SDK tự nhận) hoặc tạo API key ở https://platform.claude.com rồi đặt `ANTHROPIC_API_KEY` trong `.env`. Đọc `llm/anthropic_client.py` để hiểu `messages.parse(output_format=...)`. Viết một script nhỏ trong `scripts/` gọi `AnthropicLLM.generate_structured` với `GradeResult` và in kết quả.

**Bước 3: Sinh câu hỏi (1-2 ngày).** Viết `LEVEL_GUIDE` và `build_question_prompt` trong `llm/prompts.py`, rồi `generate_questions` trong `services/interview.py`. Đích: `test_generate_questions_uses_llm` xanh (và xoá `test_todo_returns_501`). Sau đó đặt `LLM_PROVIDER=anthropic` và thử trên `/docs`.

**Bước 4: Chấm điểm (2-3 ngày).** Viết `RUBRIC`, `build_grading_prompt` (bọc câu trả lời trong `<answer>` để chống prompt injection) và `grade_answer`. Thêm retry khi output sai schema trong `anthropic_client.py`. Đích: `test_grade_answer_wraps_user_input` xanh.

**Bước 5: Báo cáo cuối buổi (1 ngày).** Viết `build_report` bằng Python thuần (`collections.Counter`, nhóm theo topic). Đích: `test_full_flow_report` xanh. Tự viết thêm test cho trường hợp chưa trả lời câu nào.

**Bước 6: Giới hạn chi phí (1 ngày).** Trong `create_session`, đếm số buổi hôm nay của user và trả 429 khi vượt `MAX_SESSIONS_PER_DAY`. Viết test cho nó.

**Bước 7: Theo dõi token (1 ngày).** Thêm bảng `llm_calls(model, input_tokens, output_tokens, created_at)`, tạo migration bằng `uv run alembic revision --autogenerate -m "llm calls"`, rồi ghi usage mỗi lần gọi LLM.

**Bước 8: Eval chấm điểm (1-2 ngày).** Viết `evals/run_grading_eval.py` (chạy song song bằng `asyncio.gather`), thêm vào `golden_answers.jsonl` ít nhất 10 câu. Sửa rubric cho tới khi điểm ổn định. Đây là kỹ năng AI engineer đáng giá nhất của dự án.

> Ghi chú: phân tích ban đầu có nhắc "temperature thấp". Các model Claude hiện tại không còn nhận `temperature`, nên độ nhất quán phải đến từ rubric chi tiết, ví dụ mẫu (few-shot) và eval. Có thể thử `effort` (`low` hoặc `medium`) trong `anthropic_client.py`.

**Bước 9: Giao diện đơn giản (2 ngày).** Dùng Jinja2 + HTMX: trang đăng nhập, form tạo buổi, trang trả lời từng câu, trang báo cáo. Giữ thật đơn giản.

**Bước 10: Deploy (1 ngày).** Trên Render: tạo PostgreSQL managed, tạo Web Service từ repo (Docker), đặt biến `DATABASE_URL` (đổi tiền tố thành `postgresql+asyncpg://`), `JWT_SECRET` (chuỗi ngẫu nhiên dài), `LLM_PROVIDER=anthropic`, `ANTHROPIC_API_KEY`. Dockerfile đã tự chạy `alembic upgrade head` khi khởi động.

### Sau MVP

- **V2:** hỏi đào sâu (tối đa 2 lượt mỗi câu), stream câu hỏi qua SSE, hàng đợi ôn lại theo spaced repetition (`review_queue`), chat với coach bằng tool calling (`get_weak_topics`, `get_history`...).
- **V3:** cá nhân hoá theo JD/CV, trả lời bằng giọng nói, dashboard tiến bộ.

## Về LLM

- Mặc định `LLM_PROVIDER=fake`: không gọi mạng, không tốn tiền. Test luôn dùng `FakeLLM`.
- `LLM_MODEL` mặc định là `claude-opus-5-5`. Muốn rẻ hơn khi dev, bạn có thể đổi sang `claude-haiku-5-5` rồi so chất lượng chấm bằng eval ở Bước 8.
- `anthropic_client.py` bật sẵn fallback phía server (`fallbacks="default"`): nếu bộ lọc an toàn từ chối nhầm, API tự chạy lại trên model dự phòng. Muốn tắt thì xoá hai dòng `betas`/`fallbacks`.
- Muốn đổi nhà cung cấp khác: viết class mới có hàm `generate_structured` giống `LLMClient` và thêm vào `llm/factory.py`.

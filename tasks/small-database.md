# taskdb: 할 일 저장소

Python 표준 라이브러리만 쓴다. 파일 네 개: `store.py`, `query.py`, `server.py`, `cli.py`. 시각은 모두 ms 정수다.

## store.py
`Store(path)`. 바뀐 일을 한 줄에 하나씩 JSON 으로 path 파일 끝에 덧붙인다(줄을 고치거나 지우지 않는다).
- `add(title, tags=(), due_ms=None, deps=()) -> int` 번호는 1부터, 지운 번호를 다시 쓰지 않는다. 빈 제목은 ValueError, 없는 deps 는 KeyError.
- `get(id) -> dict` 칸은 id, title, tags(list), due_ms, deps(list), done(bool). `all() -> list` 번호 순. 돌려준 dict 를 고쳐도 저장소는 안 바뀐다.
- `update(id, **fields)` title, tags, due_ms, deps 만. 다른 칸은 ValueError. deps 가 돌고 돌면(자기 자신 포함) ValueError.
- `done(id)` deps 가 모두 끝나야 한다. 아니면 ValueError.
- `delete(id)` 다른 일이 이것을 deps 로 쓰면 ValueError.
- `undo() -> bool`, `redo() -> bool` 마지막 바꿈을 되돌리고 다시 한다. 할 것이 없으면 False. 새로 바꾸면 redo 는 비워진다.
- 없는 번호는 KeyError. 실패한 일은 아무것도 바꾸지 않고 파일에도 안 남는다.
- 파일을 다시 열어도 모든 것이 그대로다. undo 와 redo 도 이어진다. 전원이 꺼져 마지막 줄이 잘렸으면 그 줄만 버리고 열리며, 그 뒤에 쓴 것도 다시 열었을 때 살아 있다.

## query.py
`search(tasks, text) -> list` 순서를 지킨다. 빈 글은 전부.
- 낱말: 제목에 들어 있음(대소문자 무시). `"두 낱말"`: 그대로 들어 있음. `tag:x`: 그 태그가 있음. `is:done`, `is:open`.
- `due<N`, `due<=N`, `due>N`, `due>=N`, `due=N`. due_ms 가 None 이면 맞지 않는다.
- 앞에 `-` 는 아님. 띄어쓰기는 그리고, `OR` 는 또는(그리고가 먼저 묶인다), 괄호로 묶는다. `-(a OR b)` 도 된다.
- 잘못된 글(짝 없는 괄호나 따옴표, `due<abc`, `is:x`, 혼자 남은 OR)은 ValueError.

## server.py
`make_server(store, port=0)` 는 아직 돌리지 않은 HTTP 서버(127.0.0.1)를 돌려준다. 여러 요청이 동시에 와도 번호가 겹치지 않는다. 주고받는 것은 JSON.
- `POST /tasks` 201 과 그 일. `GET /tasks?q=` 200 과 목록. `GET /tasks/<id>` 200. `PATCH /tasks/<id>` 200 과 그 일. `POST /tasks/<id>/done` 200 과 그 일. `DELETE /tasks/<id>` 204. `POST /undo` 200 과 `{"undone": true|false}`.
- 오류는 `{"error": "까닭"}`. 없는 번호나 길은 404, 잘못된 JSON·칸·검색글은 400, deps 때문에 못 하는 done 과 delete 는 409.

## cli.py
`python cli.py --db FILE <명령>`: `add 제목 [--tag T ...] [--due MS] [--dep ID ...]` 는 번호를 찍는다. `list [--q 글] [--json]`, `done ID`, `delete ID`, `undo`. `--json` 은 목록을 한 줄 JSON 으로. 오류는 stderr 에 한 줄, 종료 코드 1. Traceback 이 보이면 안 된다.

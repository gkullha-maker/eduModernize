import itertools

_counter = itertools.count()


def next_seq():
    """테스트마다 0에서 시작하는 일련번호 (겹침 방지용 slug, 제목에 쓴다)."""
    return next(_counter)


def reset():
    global _counter
    _counter = itertools.count()

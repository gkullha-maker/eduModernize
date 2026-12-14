from django.contrib.auth import get_user_model

from tests.factories._common import UNSET, model
from tests.factories.sequence import next_seq


def make_user(*, groups=UNSET, **overrides):
    """일반 사용자 1명. groups는 L1 그룹 이름 목록 (생략/None/빈 목록=그룹 없음). 로그인은 client.force_login(user)로 한다."""
    n = next_seq()
    values = {"username": f"user{n}", "email": f"user{n}@example.com"}
    values.update(overrides)
    user = get_user_model().objects.create_user(password="unused-password", **values)
    for name in [] if groups is UNSET else (groups or []):
        user.groups.add(model("auth.Group").objects.get(name=name))
    return user

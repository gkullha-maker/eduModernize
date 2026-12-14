from tests.factories._common import model
from tests.factories.sequence import next_seq


def make_collection(*, name=None):
    """이미지가 없는 빈 컬렉션 (루트 컬렉션 아래)."""
    collection_model = model("wagtailcore.Collection")
    return collection_model.get_first_root_node().add_child(name=name or f"Collection {next_seq()}")

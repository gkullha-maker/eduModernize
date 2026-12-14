from tests.factories._common import model
from tests.factories.sequence import next_seq


def make_collection(*, name=None):
    """이미지가 없는 빈 컬렉션 (루트 컬렉션 아래)."""
    collection_model = model("wagtailcore.Collection")
    return collection_model.get_first_root_node().add_child(name=name or f"Collection {next_seq()}")


def make_document(*, title=None):
    """문서 1건 (작은 텍스트 파일, 임시 미디어 폴더에 저장된다)."""
    from django.core.files.base import ContentFile

    n = next_seq()
    return model("wagtaildocs.Document").objects.create(
        title=title or f"Document {n}", file=ContentFile(b"document body", name=f"document-{n}.txt"))

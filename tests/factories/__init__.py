from tests.factories.accounts import make_user
from tests.factories.base import make_footer_text, make_redirect, make_standard_page, make_view_restriction
from tests.factories.blog import make_blog_page
from tests.factories.bread import make_bread_page
from tests.factories.location import make_location_page
from tests.factories.media import make_collection, make_document

__all__ = ["make_blog_page", "make_bread_page", "make_collection", "make_document", "make_footer_text",
           "make_location_page", "make_redirect", "make_standard_page", "make_user", "make_view_restriction"]

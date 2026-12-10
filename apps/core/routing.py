from django.urls import re_path


def ums_crud_urls(prefix: str, viewset_cls, basename: str) -> list:
    """Register UMS-style /view, /view/<encrypted_id>, /create, /update/<encrypted_id>, /delete/<encrypted_id> routes."""
    return [
        re_path(
            rf"^{prefix}/view/?$",
            viewset_cls.as_view({"get": "list"}),
            name=f"{basename}-list",
        ),
        re_path(
            rf"^{prefix}/view/(?P<pk>[^/]+)/?$",
            viewset_cls.as_view({"get": "retrieve"}),
            name=f"{basename}-detail",
        ),
        re_path(
            rf"^{prefix}/create/?$",
            viewset_cls.as_view({"post": "create"}),
            name=f"{basename}-create",
        ),
        re_path(
            rf"^{prefix}/update/(?P<pk>[^/]+)/?$",
            viewset_cls.as_view({"put": "update", "patch": "partial_update"}),
            name=f"{basename}-update",
        ),
        re_path(
            rf"^{prefix}/delete/(?P<pk>[^/]+)/?$",
            viewset_cls.as_view({"delete": "destroy"}),
            name=f"{basename}-delete",
        ),
    ]

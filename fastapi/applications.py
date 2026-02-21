"""
FastAPI applications.
"""
from typing import Any, Dict, List, Optional, Sequence, Tuple, Type, Union

from fastapi import routing
from fastapi.middleware import Middleware
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.openapi.docs import get_redoc_html, get_swagger_ui_html
from fastapi.openapi.utils import get_openapi
from fastapi.types import ASGIApp


class FastAPI:
    """
    The main FastAPI class.
    """

    def __init__(
        self,
        *,
        debug: bool = False,
        routes: Optional[List[routing.BaseRoute]] = None,
        title: str = "FastAPI",
        description: str = "",
        version: str = "0.1.0",
        openapi_url: Optional[str] = "/openapi.json",
        openapi_tags: Optional[List[Dict[str, Any]]] = None,
        servers: Optional[List[Dict[str, Union[str, Any]]]] = None,
        docs_url: Optional[str] = "/docs",
        redoc_url: Optional[str] = "/redoc",
        swagger_ui_oauth2_redirect_url: Optional[str] = "/docs/oauth2-redirect",
        swagger_ui_init_oauth: Optional[Dict[str, Any]] = None,
        middleware: Optional[Sequence[Middleware]] = None,
        exception_handlers: Optional[
            Dict[Union[int, Type[Exception]], Any]
        ] = None,
        on_startup: Optional[Sequence[Callable[[], Any]]] = None,
        on_shutdown: Optional[Sequence[Callable[[], Any]]] = None,
        default_response_class: Type[Response] = Default(JSONResponse),
    ) -> None:
        self.debug: bool = debug
        self.state: Dict[str, Any] = {}
        self.router: routing.APIRouter = routing.APIRouter(
            routes=routes,
            dependency_overrides_provider=self,
            on_startup=on_startup,
            on_shutdown=on_shutdown,
        )
        self.title: str = title
        self.description: str = description
        self.version: str = version
        self.openapi_url: Optional[str] = openapi_url
        self.openapi_tags: Optional[List[Dict[str, Any]]] = openapi_tags
        self.servers: Optional[List[Dict[str, Union[str, Any]]]] = servers
        self.docs_url: Optional[str] = docs_url
        self.redoc_url: Optional[str] = redoc_url
        self.swagger_ui_oauth2_redirect_url: Optional[
            str
        ] = swagger_ui_oauth2_redirect_url
        self.swagger_ui_init_oauth: Optional[Dict[str, Any]] = swagger_ui_init_oauth
        self.middleware: Sequence[Middleware] = middleware or []
        self.exception_handlers: Dict[
            Union[int, Type[Exception]], Any
        ] = exception_handlers or {}
        self.default_response_class: Type[Response] = default_response_class
        self._setup()

    def _setup(self) -> None:
        if self.docs_url is not None:
            self.add_route(
                self.docs_url,
                lambda: get_swagger_ui_html(
                    openapi_url=self.openapi_url,
                    title=self.title + " - Swagger UI",
                    oauth2_redirect_url=self.swagger_ui_oauth2_redirect_url,
                    init_oauth=self.swagger_ui_init_oauth,
                ),
                include_in_schema=False,
            )
        if self.redoc_url is not None:
            self.add_route(
                self.redoc_url,
                lambda: get_redoc_html(
                    openapi_url=self.openapi_url, title=self.title + " - ReDoc"
                ),
                include_in_schema=False,
            )
        if self.openapi_url:
            self.add_route(self.openapi_url, lambda: self.openapi(), include_in_schema=False)

    def add_middleware(
        self,
        middleware_class: Type[ASGIApp],
        **options: Any,
    ) -> None:
        self.middleware = list(self.middleware) + [
            Middleware(middleware_class, **options)
        ]

    def add_route(
        self,
        path: str,
        route: routing.BaseRoute,
        *,
        include_in_schema: bool = True,
    ) -> None:
        self.router.routes.append(route)

    def add_event_handler(self, event_type: str, func: Callable[[], Any]) -> None:
        if event_type == "startup":
            self.router.on_startup.append(func)
        elif event_type == "shutdown":
            self.router.on_shutdown.append(func)

    def include_router(
        self,
        router: routing.APIRouter,
        *,
        prefix: str = "",
        tags: Optional[List[str]] = None,
        dependencies: Optional[Sequence[Depends]] = None,
        responses: Optional[Dict[Union[int, str], Dict[str, Any]]] = None,
        default_response_class: Optional[Type[Response]] = None,
        callbacks: Optional[List[BaseRoute]] = None,
        include_in_schema: bool = True,
    ) -> None:
        self.router.include_router(
            router,
            prefix=prefix,
            tags=tags,
            dependencies=dependencies,
            responses=responses,
            default_response_class=default_response_class,
            callbacks=callbacks,
            include_in_schema=include_in_schema,
        )

    def openapi(self) -> Dict[str, Any]:
        if not self.openapi_schema:
            self.openapi_schema = get_openapi(
                title=self.title,
                version=self.version,
                description=self.description,
                routes=self.routes,
                tags=self.openapi_tags,
                servers=self.servers,
            )
        return self.openapi_schema

    @property
    def routes(self) -> List[routing.BaseRoute]:
        return self.router.routes

    def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        # ... implementation ...
        pass

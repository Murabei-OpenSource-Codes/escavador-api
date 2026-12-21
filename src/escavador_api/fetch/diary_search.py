"""Official-diary search calls for the Escavador v1 API."""


class FetchDiarySearchMixin:
    """Search official diaries and read one diary page."""

    def search_official_diaries(self, query: str, page: int = 1,
                                limit: int = 50, sort: str = "d",
                                use_logical_operators: bool = False
                                ) -> dict:
        """Search official-diary publications for one term.

        Returns one page. The caller requests the next page. This
        method does not follow ``links.next``.

        Args:
            query (str):
                Value sent as ``q``. The term search quotes ``main_term``.
            page (int):
                Page number. Defaults to 1.
            limit (int):
                Items per page. Defaults to 50.
            sort (str):
                ``d`` for newest first, ``a`` for oldest first.
                Defaults to ``d``.
            use_logical_operators (bool):
                When true, sends ``utilizar_operadores_logicos=1``.
                Defaults to false.

        Returns:
            dict:
                One ``busca`` page: ``items``, ``links``, and
                ``paginator``.

        Raises:
            EscavadorAPIAuthenticationError:
                HTTP 401.
            EscavadorAPIInsufficientCreditsException:
                HTTP 402.
            EscavadorAPINotFoundException:
                HTTP 404 or code ``NOT_FOUND``.
            EscavadorAPIInvalidParametersException:
                HTTP 422 or code ``UNPROCESSABLE_ENTITY``.
            EscavadorAPIRateLimitException:
                HTTP 429.
            EscavadorAPIUnmappedErrorException:
                When no class lists the status or ``code``.
        """
        params = {
            "q": query,
            "qo": "d",
            "qs": sort,
            "limit": limit,
            "page": page,
            "utilizar_operadores_logicos": (
                1 if use_logical_operators else 0)}
        return self.get(url="v1/busca", params=params)

    def get_official_diary_page(self, diary_id: int, page: int = 1
                                ) -> dict:
        """Return one official-diary page.

        ``movimentacoes`` holds the process list. ``paginas`` is
        gazette HTML and is left for the caller to ignore.

        Args:
            diary_id (int):
                Escavador diary id.
            page (int):
                Page number inside that diary. Defaults to 1.

        Returns:
            dict:
                Diary payload for that page.

        Raises:
            EscavadorAPIAuthenticationError:
                HTTP 401.
            EscavadorAPIInsufficientCreditsException:
                HTTP 402.
            EscavadorAPINotFoundException:
                HTTP 404 or code ``NOT_FOUND``.
            EscavadorAPIInvalidParametersException:
                HTTP 422 or code ``UNPROCESSABLE_ENTITY``.
            EscavadorAPIRateLimitException:
                HTTP 429.
            EscavadorAPIUnmappedErrorException:
                When no class lists the status or ``code``.
        """
        url = "v1/diarios/{diary_id}".format(diary_id=diary_id)
        return self.get(url=url, params={"page": page})

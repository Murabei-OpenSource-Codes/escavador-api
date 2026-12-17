"""Auxiliary module.

Implements the functionalities as mixins added to main module."""
from .base import FetchBaseMixin
from .general import FetchGeneralMixin
from .process import FetchProcessMixin
from .related_process import FetchRelatedProcessMixin
from .updates import FetchUpdatesAndDocumentsMixin
from .on_demand import FetchOnDemandMixin
from .diary_search import FetchDiarySearchMixin


__all__ = [
    "FetchBaseMixin", "FetchGeneralMixin", "FetchProcessMixin",
    "FetchRelatedProcessMixin", "FetchUpdatesAndDocumentsMixin",
    "FetchOnDemandMixin", "FetchDiarySearchMixin"]
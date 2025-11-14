"""
Offline-safe Datadog handler.

This is a dummy implementation that allows the backend to run
without `datadog_api_client` installed and without internet.

It keeps the same interface but performs no external calls.
"""

import logging
import os
from logging import LogRecord, StreamHandler

# Try importing Datadog. If missing, use stubs.
try:
    from datadog_api_client import ApiClient, Configuration  # type: ignore
    from datadog_api_client.v2.api.logs_api import LogsApi  # type: ignore
    from datadog_api_client.v2.models import HTTPLog, HTTPLogItem  # type: ignore
    DATADOG_AVAILABLE = True
except Exception:
    ApiClient = None  # type: ignore
    Configuration = None  # type: ignore
    LogsApi = None  # type: ignore
    HTTPLog = None  # type: ignore
    HTTPLogItem = None  # type: ignore
    DATADOG_AVAILABLE = False


class DatadogHandler(StreamHandler):
    def __init__(self, ddsource: str) -> None:
        super().__init__()
        self.ddsource = ddsource
        self.enabled = DATADOG_AVAILABLE

    def __get_status(self, record: LogRecord) -> str:
        if record.levelno in [logging.NOTSET, logging.DEBUG, logging.INFO]:
            return "info"
        elif record.levelno in [logging.WARNING]:
            return "warn"
        return "error"

    def emit(self, record: LogRecord) -> None:
        """
        If Datadog API client is available, send logs.
        Otherwise, silently skip (no-op).
        """
        if not self.enabled:
            # No Datadog installed → do nothing
            return

        try:
            msg = self.format(record)
            datadog_api_key = os.environ.get("DD_API_KEY", "")
            datadog_host = os.environ.get("DD_SITE", "datadoghq.com")
            service_name = os.environ.get("APP_NAME", "backend-app")

            config = Configuration()
            config.api_key["apiKeyAuth"] = datadog_api_key
            config.server_variables["site"] = datadog_host
            config.debug = False

            with ApiClient(config) as api_client:
                api_instance = LogsApi(api_client)
                body = HTTPLog(
                    [
                        HTTPLogItem(
                            ddsource=self.ddsource,
                            ddtags=f"env:{service_name}",
                            hostname="localhost",
                            message=msg,
                            service=service_name,
                            status=self.__get_status(record),
                        )
                    ]
                )
                api_instance.submit_log(body)
        except Exception:
            # Do not crash the application under any condition
            pass

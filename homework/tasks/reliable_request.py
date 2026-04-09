import abc

import httpx


class ResultsObserver(abc.ABC):
    @abc.abstractmethod
    def observe(self, data: bytes) -> None: ...


async def do_reliable_request(url: str, observer: ResultsObserver) -> None:
    """
    Одна из главных проблем распределённых систем - это ненадёжность связи.

    Ваша задача заключается в том, чтобы таким образом исправить этот код, чтобы он
    умел переживать возвраты ошибок и таймауты со стороны сервера, гарантируя
    успешный запрос (в реальной жизни такая гарантия невозможна, но мы чуть упростим себе задачу).

    Все успешно полученные результаты должны регистрироваться с помощью обсёрвера.
    """
    max_retries = 10
    async with httpx.AsyncClient(timeout=httpx.Timeout(15.0)) as client:
        for _ in range(max_retries):
            try:
                response = await client.get(url)
                response.raise_for_status()
            except (httpx.HTTPStatusError, httpx.TimeoutException):
                continue

            observer.observe(response.read())
            return

        raise RuntimeError(f"Request to {url} failed after {max_retries} retries")

import asyncio

WAITS = [5, 15, 30]  # seconds to wait before each retry


async def with_retry(call, log=print):
    """Run an async call, retrying if the model service is busy or rate limited."""
    for wait in WAITS:
        try:
            return await call()
        except Exception as error:
            if not any(code in str(error) for code in ("503", "429")):
                raise  # a real bug: show it immediately
            log(f"Model is busy. Retrying in {wait} seconds...")
            await asyncio.sleep(wait)
    return await call()  # last try

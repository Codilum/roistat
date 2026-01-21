if __name__ == "__main__":
    import uvicorn
    from config import settings

    uvicorn.run("src.app:app", host=settings.host, port=settings.port, reload=True)